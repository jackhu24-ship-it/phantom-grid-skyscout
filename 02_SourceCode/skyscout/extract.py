"""Streaming GRID feed + ability-supplement extraction for one VALORANT series.

The extractor never persists raw GRID events.  It reduces one series into small
aggregate rows (cast-origin grid cell x aim sector, ability-level totals,
operator profile counters, team/comp round records) which
:mod:`skyscout.aggregate` merges across series.

Design notes (see docs/METHODOLOGY.md):
* Only ``game-started-round`` full-state snapshots register rounds.  The
  ``round-started-freezetime`` event duplicates the same timestamp and is
  intentionally ignored.
* ``state.games`` accumulates every game of the series, so snapshots always
  resolve the *active* game (last unfinished game) instead of ``games[0]``.
* Round winners come from ``team-won-round`` events (actor.id = winning team).
* Rounds belonging to an abandoned/restarted game (a game not present in the
  final full series state) are dropped before any aggregation.
"""
from __future__ import annotations

import bisect
import csv
import math
from collections import defaultdict
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Iterator

import orjson
import zstandard as zstd

from . import config as C

# ---------------------------------------------------------------------------
# Pure helpers (unit-tested without GRID data)
# ---------------------------------------------------------------------------


def parse_ts(value: str) -> float:
    """Parse an ISO-8601 UTC timestamp (``...Z``) to epoch seconds."""
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    return datetime.fromisoformat(value).timestamp()


def cell_index(x: float, y: float, bounds: dict[str, float], n: int = C.GRID_N) -> int | None:
    """Map game coordinates (cm) to a row-major cell in an ``n x n`` grid.

    Cell rows run from ``min_y`` upward (row-major ``y * n + x``); the web
    canvas flips the y-axis only for drawing.  Coordinates outside the bounds
    envelope are clamped into the border cell so no real cast is dropped.
    """
    w = bounds["max_x"] - bounds["min_x"]
    h = bounds["max_y"] - bounds["min_y"]
    if w <= 0 or h <= 0:
        return None
    if not (math.isfinite(x) and math.isfinite(y)):
        return None
    cx = int((x - bounds["min_x"]) / w * n)
    cy = int((y - bounds["min_y"]) / h * n)
    cx = min(n - 1, max(0, cx))
    cy = min(n - 1, max(0, cy))
    return cy * n + cx


def aim_sector(vx: float, vy: float) -> int | None:
    """Return the 45-degree aim sector (0 = East, counter-clockwise)."""
    if not (math.isfinite(vx) and math.isfinite(vy)):
        return None
    if vx * vx + vy * vy < 1e-8:
        return None
    ang = math.degrees(math.atan2(vy, vx)) % 360.0
    return int(((ang + 22.5) % 360.0) // 45.0)


def slump_tier(distance_m: float) -> int:
    """Histogram bucket for Operator kill distance (10 bins, 10 m wide)."""
    return min(9, max(0, int(distance_m // 10.0)))


def _inventory_names(player: dict[str, Any]) -> list[str]:
    inv = (player.get("inventory") or {}).get("items") or []
    return [it.get("name") or "" for it in inv if isinstance(it, dict)]


def _pos(player: dict[str, Any]) -> tuple[float, float] | None:
    p = player.get("position") or {}
    x, y = p.get("x"), p.get("y")
    if x is None or y is None:
        return None
    return float(x), float(y)


def _event_pos(state: dict[str, Any]) -> tuple[float, float] | None:
    """Player position inside an event's ``state`` (nested under ``game``)."""
    if not isinstance(state, dict):
        return None
    p = _pos(state)
    if p is not None:
        return p
    return _pos(state.get("game") or {})


def _bounds_of(game: dict[str, Any]) -> dict[str, float] | None:
    mp = game.get("map") or {}
    b = mp.get("bounds") or {}
    mn, mx = b.get("min") or {}, b.get("max") or {}
    try:
        return {
            "min_x": float(mn["x"]), "min_y": float(mn["y"]),
            "max_x": float(mx["x"]), "max_y": float(mx["y"]),
        }
    except (KeyError, TypeError, ValueError):
        return None


def _active_game(state: dict[str, Any]) -> dict[str, Any] | None:
    """Resolve the currently played game from an accumulated series state."""
    games = [g for g in (state.get("games") or []) if isinstance(g, dict)]
    if not games:
        return None
    for g in reversed(games):
        if not g.get("finished"):
            return g
    return games[-1]


def load_series_rows(data_dir: Path) -> list[dict[str, str]]:
    with (data_dir / "val" / "series.csv").open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


# ---------------------------------------------------------------------------
# Feed pass
# ---------------------------------------------------------------------------


def _process_feed(feed_path: Path) -> dict[str, Any]:
    """Stream one GRID event feed and return round/kill/damage/operator state."""
    counters: dict[str, int] = defaultdict(int)
    game_maps: dict[str, dict[str, Any]] = {}
    rounds: dict[str, dict[int, dict[str, Any]]] = defaultdict(dict)
    round_starts: dict[str, list[tuple[float, int]]] = defaultdict(list)
    winners: dict[tuple[str, int], str] = {}
    team_names: dict[str, str] = {}

    current_game: str | None = None
    current_round: int | None = None

    kills: list[dict[str, Any]] = []
    damage: list[dict[str, Any]] = []
    op_carriers: dict[tuple[str, int], dict[str, dict[str, Any]]] = defaultdict(dict)

    best_state: dict[str, Any] | None = None
    best_segments = -1

    def _register_maps(state: dict[str, Any]) -> None:
        for g in state.get("games") or []:
            gid = str(g.get("id") or "")
            mp = g.get("map") or {}
            b = _bounds_of(g)
            if gid and mp.get("name") and b and gid not in game_maps:
                game_maps[gid] = {"name": str(mp["name"]), "bounds": b}

    with zstd.open(feed_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            env = orjson.loads(line)
            ts = parse_ts(env["occurredAt"]) if env.get("occurredAt") else 0.0
            for e in env.get("events") or []:
                et = str(e.get("type") or "")
                counters[et] += 1
                state = e.get("seriesState")
                full = bool(e.get("includesFullState")) and isinstance(state, dict)

                # ---- full-state bookkeeping: maps + most complete final state ----
                if full:
                    _register_maps(state)
                    seg_total = 0
                    for g in state.get("games") or []:
                        seg_total += sum(
                            1 for s in (g.get("segments") or []) if s.get("type") == "round"
                        )
                    if seg_total >= best_segments and seg_total > 0:
                        best_segments = seg_total
                        best_state = state

                # ---- round start: register round + roster + agents + sides ----
                if et == "game-started-round" and full:
                    gid = str((e.get("actor") or {}).get("id") or "")
                    label = str((e.get("target") or {}).get("id") or "")
                    try:
                        rnum = int(label.split("-")[-1])
                    except ValueError:
                        counters["rounds_bad_label"] += 1
                        continue
                    if not gid:
                        continue
                    gstate = None
                    for cand in state.get("games") or []:
                        if str(cand.get("id")) == gid:
                            gstate = cand
                            break
                    if gstate is None:
                        counters["rounds_missing_game"] += 1
                        continue
                    gmap = gstate.get("map") or {}
                    b = _bounds_of(gstate)
                    if gmap.get("name") and b and gid not in game_maps:
                        game_maps[gid] = {"name": str(gmap["name"]), "bounds": b}
                    current_game, current_round = gid, rnum
                    rinfo = rounds[gid].get(rnum)
                    if rinfo is None:
                        rinfo = {"start": ts, "teams": {}, "players": {}}
                        rounds[gid][rnum] = rinfo
                        round_starts[gid].append((ts, rnum))
                    else:
                        rinfo["start"] = min(rinfo["start"], ts)
                    for tm in gstate.get("teams") or []:
                        tid = str(tm.get("id"))
                        tname = str(tm.get("name") or team_names.get(tid, tid))
                        team_names[tid] = tname
                        side = str(tm.get("side") or "none")
                        rinfo["teams"][tid] = side
                        for pl in tm.get("players") or []:
                            pid = str(pl.get("id"))
                            pos = _pos(pl) or (0.0, 0.0)
                            rinfo["players"][pid] = {
                                "name": str(pl.get("name") or pid),
                                "team_id": tid, "team": tname, "side": side,
                                "agent": str((pl.get("character") or {}).get("name") or "unknown"),
                                "id": pid,
                            }
                    continue

                # ---- buy-phase end: Operator carriers + positions ----
                if et == "round-ended-freezetime" and full:
                    actor = e.get("actor") or {}
                    if actor.get("type") != "round":
                        continue
                    try:
                        rnum = int(str(actor.get("id")).split("-")[-1])
                    except ValueError:
                        continue
                    g = _active_game(state)
                    if g is None:
                        continue
                    gid = str(g.get("id"))
                    gmap = (g.get("map") or {}).get("name") or "unknown"
                    carriers = op_carriers[(gid, rnum)]
                    for tm in g.get("teams") or []:
                        tid = str(tm.get("id"))
                        tname = str(tm.get("name") or team_names.get(tid, tid))
                        team_names[tid] = tname
                        side = str(tm.get("side") or "none")
                        for pl in tm.get("players") or []:
                            if "Operator" not in _inventory_names(pl):
                                continue
                            pid = str(pl.get("id"))
                            pos = _pos(pl)
                            carriers[pid] = {
                                "pid": pid, "team": tname, "team_id": tid,
                                "side": side, "map": gmap,
                                "agent": str((pl.get("character") or {}).get("name") or "unknown"),
                                "name": str(pl.get("name") or pid),
                            }
                    counters["operator_snapshot_rounds"] += 1
                    continue

                # ---- round winner ----
                if et == "team-won-round":
                    if current_game is not None and current_round is not None:
                        winners[(current_game, current_round)] = str((e.get("actor") or {}).get("id") or "")
                        counters["winners_from_events"] += 1
                    continue

                # ---- kills ----
                if et == "player-killed-player":
                    if current_game is None or current_round is None:
                        counters["kills_without_round"] += 1
                        continue
                    actor = e.get("actor") or {}
                    target = e.get("target") or {}
                    a_state = actor.get("state") or {}
                    t_state = target.get("state") or {}
                    delta = (actor.get("stateDelta") or {}).get("game") or {}
                    kpos = _event_pos(a_state)
                    vpos = _event_pos(t_state)
                    if kpos is None:
                        counters["kills_missing_kpos"] += 1
                        kpos = (0.0, 0.0)
                    if vpos is None:
                        counters["kills_missing_vpos"] += 1
                        vpos = (0.0, 0.0)
                    weapons = delta.get("weaponKills") or {}
                    wkeys = [str(k).lower() for k, v in weapons.items() if isinstance(v, (int, float)) and v > 0]
                    kills.append({
                        "gid": current_game, "round": current_round, "ts": ts,
                        "killer": str(actor.get("id")), "victim": str(target.get("id")),
                        "weapons": wkeys,
                        "kx": float(kpos[0]), "ky": float(kpos[1]),
                        "vx": float(vpos[0]), "vy": float(vpos[1]),
                    })
                    continue

                # ---- damage ----
                if et == "player-damaged-player":
                    if current_game is None or current_round is None:
                        counters["damage_without_round"] += 1
                        continue
                    actor = e.get("actor") or {}
                    target = e.get("target") or {}
                    delta = (actor.get("stateDelta") or {}).get("game") or {}
                    aid = str(actor.get("id"))
                    for src in delta.get("damageDealtSources") or []:
                        nm = str(((src.get("source") or {}).get("name")) or "").lower()
                        amt = src.get("damageAmount") or 0
                        try:
                            amt_i = int(round(float(amt)))
                        except (TypeError, ValueError):
                            continue
                        if nm and amt_i > 0:
                            damage.append({
                                "gid": current_game, "round": current_round, "ts": ts,
                                "actor": aid, "target": str(target.get("id")),
                                "source": nm, "amount": amt_i,
                            })
                    continue

    # ---- restrict to games present in the most complete final state ----
    valid_gids: set[str]
    if best_state is not None:
        valid_gids = {str(g.get("id")) for g in (best_state.get("games") or [])}
        # fill missing winners from the final state segments
        for g in best_state.get("games") or []:
            gid = str(g.get("id"))
            for seg in g.get("segments") or []:
                if seg.get("type") != "round":
                    continue
                try:
                    rnum = int(str(seg.get("id")).split("-")[-1])
                except ValueError:
                    continue
                if (gid, rnum) in winners:
                    continue
                for tm in seg.get("teams") or []:
                    if tm.get("won"):
                        winners[(gid, rnum)] = str(tm.get("id"))
                        break
    else:
        valid_gids = set(rounds.keys())

    dropped_rounds = 0
    for gid in list(rounds.keys()):
        if gid not in valid_gids:
            dropped_rounds += sum(1 for _ in rounds[gid])
            del rounds[gid]
            round_starts.pop(gid, None)
    for (gid, rnum) in list(winners.keys()):
        if gid not in valid_gids:
            winners.pop((gid, rnum), None)
    kills = [k for k in kills if k["gid"] in valid_gids]
    damage = [d for d in damage if d["gid"] in valid_gids]
    rounds_resolved = sum(
        1 for gid, rd in rounds.items() for rnum in rd if (gid, rnum) in winners
    )

    for gid in round_starts:
        round_starts[gid].sort()

    # ---- comps / team round ledger / player round counts ----
    team_round_rows: dict[tuple[str, str, str], list[int]] = {}
    comp_rows: dict[tuple[str, str, str, str], list[int]] = {}
    player_rounds: dict[str, dict[str, Any]] = {}
    for gid, rdict in rounds.items():
        mp = game_maps.get(gid, {}).get("name", "unknown")
        for rnum, rinfo in rdict.items():
            winner = winners.get((gid, rnum))
            by_team: dict[str, list[str]] = defaultdict(list)
            for pid, pl in rinfo["players"].items():
                by_team[pl["team_id"]].append(pl["agent"])
                pr = player_rounds.setdefault(pid, {
                    "name": pl["name"], "team": pl["team"], "team_id": pl["team_id"], "rounds_played": 0,
                })
                pr["rounds_played"] += 1
            for tid, side in rinfo["teams"].items():
                tname = team_names.get(tid, tid)
                side_idx = 0 if side == "attacker" else 1
                tr = team_round_rows.setdefault((tname, mp, side_idx), [0, 0])
                tr[0] += 1
                if winner == tid:
                    tr[1] += 1
                comp = "|".join(sorted(by_team.get(tid, [])))
                if comp:
                    cr = comp_rows.setdefault((tname, mp, side_idx, comp), [0, 0])
                    cr[0] += 1
                    if winner == tid:
                        cr[1] += 1

    # ---- operator per-player profile ----
    op_rows: dict[str, dict[str, Any]] = {}
    seen_rounds: dict[str, set[str]] = defaultdict(set)

    def _row(pid: str, meta: dict[str, Any]) -> dict[str, Any] | None:
        key = f"{pid}|{meta['team']}"
        row = op_rows.get(key)
        if row is None:
            pr = player_rounds.get(pid) or {}
            row = {
                "pid": pid, "name": pr.get("name", meta.get("name", pid)),
                "team": meta["team"], "op_rounds": 0, "op_kills": 0, "op_deaths": 0,
                "dist_hist": [0] * 10,
                "side": {"attacker": [0, 0, 0], "defender": [0, 0, 0]},
                "maps": {}, "agents": {},
                "rounds_played": pr.get("rounds_played", 0),
            }
            op_rows[key] = row
        return row

    for (gid, rnum), carriers in op_carriers.items():
        if gid not in valid_gids:
            continue
        for pid, entry in carriers.items():
            row = _row(pid, entry)
            if row is None:
                continue
            row["op_rounds"] += 1
            row["side"].setdefault(entry["side"], [0, 0, 0])[0] += 1
            m = row["maps"].setdefault(entry["map"], [0, 0, 0])
            m[0] += 1
            row["agents"][entry["agent"]] = row["agents"].get(entry["agent"], 0) + 1
            seen_rounds[row["name"]].add(f"{gid}:{rnum}")

    op_cells: dict[tuple[str, str, str, int, str], int] = defaultdict(int)
    operator_kills = 0
    for k in kills:
        rinfo = rounds.get(k["gid"], {}).get(k["round"], {})
        if not rinfo:
            continue
        kpl = rinfo["players"].get(k["killer"])
        vpl = rinfo["players"].get(k["victim"])
        if kpl is None or vpl is None:
            continue
        kteam = kpl["team"]
        # operator kill?
        if "operator" in k["weapons"]:
            if k["killer"] in op_carriers.get((k["gid"], k["round"]), {}):
                operator_kills += 1
                meta = {"team": kteam, "name": kpl["name"]}
                row = _row(k["killer"], meta)
                m_side = op_carriers[(k["gid"], k["round"])][k["killer"]]["side"]
                row["op_kills"] += 1
                row["side"].setdefault(m_side, [0, 0, 0])[1] += 1
                mp = game_maps.get(k["gid"], {}).get("name", "unknown")
                mm = row["maps"].setdefault(mp, [0, 0, 0])
                mm[1] += 1
                dist_m = math.hypot(k["kx"] - k["vx"], k["ky"] - k["vy"]) / 100.0
                row["dist_hist"][slump_tier(dist_m)] += 1
                cinfo = game_maps.get(k["gid"])
                if cinfo:
                    cell = cell_index(k["vx"], k["vy"], cinfo["bounds"])
                    if cell is not None:
                        op_cells[(k["killer"], kteam, mp, cell, "kill")] += 1
        # operator death?
        carrier = op_carriers.get((k["gid"], k["round"]), {}).get(k["victim"])
        if carrier is not None:
            row = _row(k["victim"], {"team": carrier["team"], "name": carrier["name"]})
            row["op_deaths"] += 1
            row["side"].setdefault(carrier["side"], [0, 0, 0])[2] += 1
            mm = row["maps"].setdefault(carrier["map"], [0, 0, 0])
            mm[2] += 1
            cinfo = game_maps.get(k["gid"])
            if cinfo:
                cell = cell_index(k["vx"], k["vy"], cinfo["bounds"])
                if cell is not None:
                    op_cells[(k["victim"], carrier["team"], carrier["map"], cell, "death")] += 1

    # attach final player rounds_played and drop helper
    for row in op_rows.values():
        row["rounds_played"] = player_rounds.get(row["pid"], {}).get("rounds_played", row["rounds_played"])
    for row in op_rows.values():
        for side in ("attacker", "defender"):
            row["side"].setdefault(side, [0, 0, 0])

    counters["dropped_abandoned_rounds"] = dropped_rounds
    counters["valid_games"] = len(valid_gids)
    counters["valid_rounds"] = sum(len(r) for r in rounds.values())
    counters["rounds_resolved"] = rounds_resolved
    counters["operator_kills"] = operator_kills

    return {
        "game_maps": game_maps,
        "valid_gids": valid_gids,
        "rounds": rounds,
        "round_starts": round_starts,
        "winners": winners,
        "kills": kills,
        "damage": damage,
        "op_rows": op_rows,
        "op_cells": op_cells,
        "comp_rows": comp_rows,
        "team_round_rows": team_round_rows,
        "player_rounds": player_rounds,
        "team_names": team_names,
        "counters": dict(counters),
    }


# ---------------------------------------------------------------------------
# Supplement pass and fragment assembly
# ---------------------------------------------------------------------------


def _peek_supplement(supp_path: Path, declared_low: bool) -> tuple[bool, list[str], dict[str, int]]:
    """Peek at the first supplement rows to confirm the sampling rate."""
    buffered: list[str] = []
    gaps: list[float] = []
    stats = {"window_total": 0}
    if not supp_path.exists():
        return declared_low, buffered, stats
    with zstd.open(supp_path, "rt", encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            buffered.append(line)
            stats["window_total"] += 1
            try:
                rec = orjson.loads(line)
            except Exception:
                continue
            fb, fa = rec.get("frame_before"), rec.get("frame_after")
            if isinstance(fb, dict) and isinstance(fa, dict) and fb.get("offset_ms") is not None and fa.get("offset_ms") is not None:
                gaps.append(float(fa["offset_ms"]) - float(fb["offset_ms"]))
            if len(buffered) >= 80:
                break
    low = declared_low
    if not declared_low and len(gaps) >= 5:
        gaps.sort()
        if gaps[len(gaps) // 2] > 600.0:  # 1 Hz ~1000 ms vs 5 Hz ~200 ms
            low = True
    return low, buffered, stats


def _supp_lines(supp_path: Path, buffered: list[str]) -> Iterator[str]:
    yield from buffered
    seen = len(buffered)
    with zstd.open(supp_path, "rt", encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            if i < seen:
                continue
            yield line


def extract_series(
    data_dir: Path,
    series_row: dict[str, str],
    *,
    grid_n: int = C.GRID_N,
) -> dict[str, Any]:
    """Extract one VALORANT series into a compact aggregate fragment."""
    sid = str(series_row["series_id"])
    event = str(series_row.get("event", ""))
    feed_path = data_dir / "val" / f"events_{sid}_grid.jsonl.zst"
    supp_path = data_dir / "val-ability-supplements" / f"{sid}.jsonl.zst"
    has_supp = supp_path.exists()

    declared_low = event in C.LOW_RATE_EVENTS
    low_rate, buffered, _ = _peek_supplement(supp_path, declared_low) if has_supp else (declared_low, [], {})

    feed = _process_feed(feed_path)
    game_maps = feed["game_maps"]
    rounds = feed["rounds"]
    round_starts = feed["round_starts"]
    winners = feed["winners"]

    # ---- indexes for outcome windows ----
    starts_idx: dict[str, list[float]] = {}
    for gid, lst in round_starts.items():
        lst.sort()
        starts_idx[gid] = [ts for ts, _ in lst]

    kills_by_round: dict[tuple[str, int], list[tuple[float, str, str]]] = defaultdict(list)
    for k in feed["kills"]:
        rinfo = rounds.get(k["gid"], {}).get(k["round"], {})
        kpl = rinfo.get("players", {}).get(k["killer"])
        if kpl is None:
            continue
        kills_by_round[(k["gid"], k["round"])].append((k["ts"], k["victim"], kpl["team"]))
    for lst in kills_by_round.values():
        lst.sort()

    dmg_by_round: dict[tuple[str, int], list[tuple[float, str, str, int]]] = defaultdict(list)
    for d in feed["damage"]:
        dmg_by_round[(d["gid"], d["round"])].append((d["ts"], d["actor"], d["source"], d["amount"]))
    for lst in dmg_by_round.values():
        lst.sort()

    # ---- supplement pass: Utility Atlas rows (5 Hz series only) ----
    atlas_acc: dict[tuple[str, int, str, str, int, int], list[Any]] = {}
    ability_acc: dict[tuple[str, int, str, str], list[Any]] = {}
    supp_stats = {
        "rows": 0, "in_grid": 0, "ok": 0, "quality_other": 0, "no_position": 0,
        "no_sector": 0, "no_round": 0, "no_roster": 0, "unknown_ability": 0,
    }
    if has_supp and not low_rate:
        for line in _supp_lines(supp_path, buffered):
            if not line.strip():
                continue
            supp_stats["rows"] += 1
            try:
                rec = orjson.loads(line)
            except Exception:
                continue
            if not rec.get("in_grid"):
                continue
            supp_stats["in_grid"] += 1
            if rec.get("quality") != "ok":
                supp_stats["quality_other"] += 1
                continue
            interp = rec.get("interpolated") or {}
            pos = interp.get("position") or {}
            view = interp.get("view") or {}
            x, y = pos.get("x"), pos.get("y")
            if x is None or y is None:
                supp_stats["no_position"] += 1
                continue
            sector = aim_sector(float(view.get("x") or 0.0), float(view.get("y") or 0.0))
            if sector is None:
                supp_stats["no_sector"] += 1
                continue
            gid = str(rec.get("game_id"))
            cinfo = game_maps.get(gid)
            if not cinfo or gid not in rounds:
                supp_stats["no_round"] += 1
                continue
            starts = starts_idx.get(gid) or []
            if not starts:
                supp_stats["no_round"] += 1
                continue
            try:
                ts = parse_ts(rec["occurred_at"])
            except Exception:
                supp_stats["no_round"] += 1
                continue
            idx = bisect.bisect_right(starts, ts + 1e-6) - 1
            if idx < 0:
                supp_stats["no_round"] += 1
                continue
            rnum = round_starts[gid][idx][1]
            if ts > starts[idx] + 600.0:  # cast far past that round start -> bad join
                supp_stats["no_round"] += 1
                continue
            rinfo = rounds[gid].get(rnum)
            if not rinfo:
                supp_stats["no_round"] += 1
                continue
            pid = str(rec.get("player_id"))
            pl = rinfo["players"].get(pid)
            if pl is None:
                supp_stats["no_roster"] += 1
                continue
            ability = str(rec.get("ability") or "").lower()
            if not ability:
                continue
            if ability not in C.ABILITY_META:
                supp_stats["unknown_ability"] += 1
            cell = cell_index(float(x), float(y), cinfo["bounds"], grid_n)
            if cell is None:
                supp_stats["no_position"] += 1
                continue
            supp_stats["ok"] += 1
            team, side = pl["team"], pl["side"]
            side_idx = 0 if side == "attacker" else 1
            map_name = cinfo["name"]

            # outcome joins
            klist = kills_by_round.get((gid, rnum), [])
            lo = bisect.bisect_right(klist, (ts, "\uffff", "\uffff"))
            team_kills = 0
            died = False
            for kts, victim, kteam in klist[lo:]:
                if kts > ts + max(C.KILL_WINDOW_S, C.DEATH_WINDOW_S):
                    break
                if kts <= ts + C.KILL_WINDOW_S and kteam == team:
                    team_kills += 1
                if not died and kts <= ts + C.DEATH_WINDOW_S and victim == pid:
                    died = True
            dlist = dmg_by_round.get((gid, rnum), [])
            dlo = bisect.bisect_right(dlist, (ts, "\uffff", "\uffff", 10**9))
            dmg_total = 0
            for dts, dactor, dsource, damount in dlist[dlo:]:
                if dts > ts + C.DAMAGE_WINDOW_S:
                    break
                if dactor == pid and dsource == ability:
                    dmg_total += damount
            winner = winners.get((gid, rnum))
            won = 1 if (winner is not None and winner == pl["team_id"]) else 0
            conv = 1 if team_kills > 0 else 0
            dead = 1 if died else 0

            akey = (map_name, side_idx, ability, team)
            acc = ability_acc.get(akey)
            if acc is None:
                acc = [0, set(), 0, 0, 0, 0]
                ability_acc[akey] = acc
            acc[0] += 1
            acc[1].add(rnum)
            acc[2] += conv
            acc[3] += dmg_total
            acc[4] += dead
            acc[5] += won

            ukey = (map_name, side_idx, ability, team, cell, sector)
            uacc = atlas_acc.get(ukey)
            if uacc is None:
                uacc = [0, set(), 0, 0, 0, 0]
                atlas_acc[ukey] = uacc
            uacc[0] += 1
            uacc[1].add(rnum)
            uacc[2] += conv
            uacc[3] += dmg_total
            uacc[4] += dead
            uacc[5] += won

    atlas_rows = [
        [mp, side, ab, team, cell, sector, a[0], len(a[1]), a[2], a[3], a[4], a[5]]
        for (mp, side, ab, team, cell, sector), a in atlas_acc.items()
    ]
    ability_rows = [
        [mp, side, ab, team, a[0], len(a[1]), a[2], a[3], a[4], a[5]]
        for (mp, side, ab, team), a in ability_acc.items()
    ]

    op_rows = list(feed["op_rows"].values())
    op_cells = [
        [pid, team, mp, cell, kind, n]
        for (pid, team, mp, cell, kind), n in feed["op_cells"].items()
    ]
    comps = [[t, m, s, comp, v[0], v[1]] for (t, m, s, comp), v in feed["comp_rows"].items()]
    team_rounds = [[t, m, s, v[0], v[1]] for (t, m, s), v in feed["team_round_rows"].items()]

    maps_in_series = sorted({v["name"] for gid, v in game_maps.items() if gid in feed["valid_gids"]})
    series_meta = {
        "series_id": sid,
        "event": event,
        "stage": str(series_row.get("stage", "")),
        "scheduled_start": str(series_row.get("scheduled_start", "")),
        "teams": str(series_row.get("teams", "")),
        "maps": maps_in_series,
        "games": len([g for g in feed["valid_gids"] if g in game_maps]),
        "rounds": sum(len(r) for r in rounds.values()),
        "rounds_resolved": sum(1 for gid, rd in rounds.items() for rn in rd if (gid, rn) in winners),
        "low_rate": bool(low_rate),
        "has_supplement": bool(has_supp),
        "atlas_included": bool(has_supp and not low_rate),
        "supplement": supp_stats,
        "counters": feed["counters"],
        "team_names": feed["team_names"],
    }

    return {
        "series": series_meta,
        "game_maps": {gid: game_maps[gid] for gid in feed["valid_gids"] if gid in game_maps},
        "atlas": atlas_rows,
        "ability": ability_rows,
        "op_rows": op_rows,
        "op_cells": op_cells,
        "comps": comps,
        "team_rounds": team_rounds,
        "player_rounds": [
            {"pid": pid, "name": v["name"], "team": v["team"], "rounds_played": v["rounds_played"]}
            for pid, v in feed["player_rounds"].items()
        ],
    }
