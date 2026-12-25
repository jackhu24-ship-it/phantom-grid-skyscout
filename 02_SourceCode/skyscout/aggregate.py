"""Merge per-series fragments into one compact, redistributable aggregate bundle.

The bundle contains aggregate counts only (grid-cell histograms, round ledgers,
per-player Operator counters and composition win/loss records).  It never holds
raw GRID events, player timestamps or frame-level data.
"""
from __future__ import annotations

import hashlib
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any, Iterable

from . import config as C


def _new_acc(n: int) -> list[int]:
    return [0] * n


def merge_fragments(
    fragments: list[dict[str, Any]],
    *,
    scope: dict[str, Any],
    excluded_series: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    maps: dict[str, dict[str, Any]] = {}
    events: dict[str, dict[str, Any]] = {}
    teams: dict[str, dict[str, Any]] = {}

    util: dict[tuple[str, int, str, str, int, int], list[int]] = defaultdict(lambda: _new_acc(6))
    ability: dict[tuple[str, int, str, str], list[int]] = defaultdict(lambda: _new_acc(6))
    op_players: dict[str, dict[str, Any]] = {}
    op_cells: dict[tuple[str, str, str, int, str], int] = defaultdict(int)
    comps: dict[tuple[str, str, int, str], list[int]] = defaultdict(lambda: _new_acc(2))
    team_rounds: dict[tuple[str, str, int], list[int]] = defaultdict(lambda: _new_acc(2))
    players: dict[str, dict[str, Any]] = {}
    ability_casts: dict[str, int] = defaultdict(int)

    totals = {"series": 0, "games": 0, "rounds": 0, "atlas_series": 0, "atlas_casts": 0,
              "operator_kills": 0, "operator_deaths": 0}
    audit_series: list[dict[str, Any]] = []

    for frag in fragments:
        s = frag["series"]
        totals["series"] += 1
        totals["games"] += int(s.get("games", 0))
        totals["rounds"] += int(s.get("rounds", 0))
        if s.get("atlas_included"):
            totals["atlas_series"] += 1

        ev = events.setdefault(s["event"], {"event": s["event"], "series": 0, "games": 0,
                                             "rounds": 0, "atlas_series": 0})
        ev["series"] += 1
        ev["games"] += int(s.get("games", 0))
        ev["rounds"] += int(s.get("rounds", 0))
        if s.get("atlas_included"):
            ev["atlas_series"] += 1

        for gid, gm in frag["game_maps"].items():
            name = gm["name"]
            if name not in maps:
                maps[name] = {"bounds": gm["bounds"]}
            # bounds consistency check across games
            if maps[name]["bounds"] != gm["bounds"]:
                maps[name]["bounds_mismatch"] = True

        for row in frag["atlas"]:
            mp, side, ab, team, cell, sector, casts, rnds, conv, dmg, deaths, wins = row
            acc = util[(mp, side, ab, team, cell, sector)]
            for i, v in enumerate((casts, rnds, conv, dmg, deaths, wins)):
                acc[i] += int(v)
        for row in frag["ability"]:
            mp, side, ab, team, casts, rnds, conv, dmg, deaths, wins = row
            acc = ability[(mp, side, ab, team)]
            for i, v in enumerate((casts, rnds, conv, dmg, deaths, wins)):
                acc[i] += int(v)
            ability_casts[ab] += int(casts)

        for row in frag["op_rows"]:
            key = f"{row['pid']}|{row['team']}"
            dst = op_players.get(key)
            if dst is None:
                dst = {
                    "pid": row["pid"], "name": row["name"], "team": row["team"],
                    "op_rounds": 0, "op_kills": 0, "op_deaths": 0,
                    "dist_hist": [0] * 10,
                    "side": {"attacker": [0, 0, 0], "defender": [0, 0, 0]},
                    "maps": {}, "agents": {}, "rounds_played": 0,
                }
                op_players[key] = dst
            dst["op_rounds"] += int(row.get("op_rounds", 0))
            dst["op_kills"] += int(row.get("op_kills", 0))
            dst["op_deaths"] += int(row.get("op_deaths", 0))
            dst["rounds_played"] += int(row.get("rounds_played", 0))
            for i, v in enumerate(row.get("dist_hist") or []):
                if i < 10:
                    dst["dist_hist"][i] += int(v)
            for side in ("attacker", "defender"):
                src = (row.get("side") or {}).get(side) or [0, 0, 0]
                for i in range(3):
                    dst["side"][side][i] += int(src[i]) if i < len(src) else 0
            for mp, vals in (row.get("maps") or {}).items():
                m = dst["maps"].setdefault(mp, [0, 0, 0])
                for i in range(3):
                    m[i] += int(vals[i]) if i < len(vals) else 0
            for ag, n in (row.get("agents") or {}).items():
                dst["agents"][ag] = dst["agents"].get(ag, 0) + int(n)
        for pid, team, mp, cell, kind, n in frag["op_cells"]:
            op_cells[(pid, team, mp, int(cell), kind)] += int(n)

        for team, mp, side, comp, rnds, wins in frag["comps"]:
            acc = comps[(team, mp, int(side), comp)]
            acc[0] += int(rnds)
            acc[1] += int(wins)
        for team, mp, side, rnds, wins in frag["team_rounds"]:
            acc = team_rounds[(team, mp, int(side))]
            acc[0] += int(rnds)
            acc[1] += int(wins)
            t = teams.setdefault(team, {"name": team, "rounds": 0, "wins": 0})
            t["rounds"] += int(rnds)
            t["wins"] += int(wins)

        for pr in frag.get("player_rounds") or []:
            dst = players.setdefault(pr["pid"], {"pid": pr["pid"], "name": pr["name"],
                                                  "team": pr["team"], "rounds_played": 0})
            dst["rounds_played"] += int(pr["rounds_played"])

        audit_series.append({
            "series_id": s["series_id"], "event": s["event"], "teams": s.get("teams", ""),
            "maps": s.get("maps", []), "games": s.get("games", 0), "rounds": s.get("rounds", 0),
            "rounds_resolved": s.get("rounds_resolved", 0),
            "low_rate": bool(s.get("low_rate")), "atlas_included": bool(s.get("atlas_included")),
            "supplement_ok": int((s.get("supplement") or {}).get("ok", 0)),
            "dropped_abandoned_rounds": int((s.get("counters") or {}).get("dropped_abandoned_rounds", 0)),
        })

    # -------- operator kill/death totals --------
    op_kills_total = sum(p["op_kills"] for p in op_players.values())
    op_deaths_total = sum(p["op_deaths"] for p in op_players.values())
    totals["operator_kills"] = op_kills_total
    totals["operator_deaths"] = op_deaths_total

    # -------- build arrays --------
    utility_rows = [
        [mp, side, ab, team, cell, sector, *acc]
        for (mp, side, ab, team, cell, sector), acc in sorted(util.items())
    ]
    ability_rows = [
        [mp, side, ab, team, *acc]
        for (mp, side, ab, team), acc in sorted(ability.items())
    ]
    comps_rows = [
        [team, mp, side, comp, acc[0], acc[1]]
        for (team, mp, side, comp), acc in sorted(comps.items())
    ]
    team_rounds_rows = [
        [team, mp, side, acc[0], acc[1]]
        for (team, mp, side), acc in sorted(team_rounds.items())
    ]
    op_cells_rows = [
        [pid, team, mp, cell, kind, n]
        for (pid, team, mp, cell, kind), n in sorted(op_cells.items())
    ]
    op_players_rows = sorted(
        op_players.values(), key=lambda p: (-p["op_kills"], -p["op_rounds"], p["name"])
    )
    totals["atlas_casts"] = sum(r[4] for r in ability_rows)
    totals["operator_kill_cells"] = sum(n for (_, _, _, _, kind), n in op_cells.items() if kind == "kill")
    totals["operator_death_cells"] = sum(n for (_, _, _, _, kind), n in op_cells.items() if kind == "death")

    # abilities metadata for present abilities only
    abilities_meta: dict[str, dict[str, Any]] = {}
    for ab, casts in sorted(ability_casts.items(), key=lambda kv: (-kv[1], kv[0])):
        meta = C.ABILITY_META.get(ab)
        if meta:
            agent, label, klass = meta
        else:
            agent, label, klass = "unknown", ab.replace("-", " ").title(), "utility"
        abilities_meta[ab] = {"agent": agent, "label": label, "class": klass, "casts": casts}
    # make sure every ability referenced by a cell row has metadata
    known = set(abilities_meta)
    for row in utility_rows:
        ab = row[2]
        if ab not in known:
            meta = C.ABILITY_META.get(ab)
            if meta:
                agent, label, klass = meta
            else:
                agent, label, klass = "unknown", ab.replace("-", " ").title(), "utility"
            abilities_meta[ab] = {"agent": agent, "label": label, "class": klass, "casts": 0}
            known.add(ab)

    # -------- QA invariants (structural, no raw data access) --------
    qa: dict[str, Any] = {}
    # 1) cell-level casts roll up to ability-level casts
    util_roll: dict[tuple[str, int, str, str], list[int]] = defaultdict(lambda: _new_acc(6))
    for (mp, side, ab, team, cell, sector), acc in util.items():
        r = util_roll[(mp, side, ab, team)]
        for i in range(6):
            r[i] += acc[i]
    # NOTE: "rounds" (index 1) counts distinct rounds per bucket and is not additive
    # across cells; casts, conversion, damage, deaths and wins must roll up exactly.
    def _additive(acc: list[int]) -> list[int]:
        return [acc[0], *acc[2:]]
    mismatch = [k for k, r in util_roll.items() if _additive(r) != _additive(ability.get(k, [0] * 6))]
    qa["utility_rollup_matches_ability"] = (not mismatch, len(mismatch))
    # 2) ability classes known
    unknown = sorted(a for a in abilities_meta if abilities_meta[a]["agent"] == "unknown")
    qa["unknown_abilities"] = (not unknown, unknown)
    # 3) comps rounds roll up to team_rounds
    comp_roll: dict[tuple[str, str, int], int] = defaultdict(int)
    for (team, mp, side, comp), acc in comps.items():
        comp_roll[(team, mp, side)] += acc[0]
    comp_mismatch = [k for k, v in comp_roll.items() if v != team_rounds.get(k, [0, 0])[0]]
    qa["comps_rounds_match_team_rounds"] = (not comp_mismatch, len(comp_mismatch))
    # 4) operator cells do not exceed operator totals
    qa["operator_kill_cells_le_total"] = (
        totals["operator_kill_cells"] <= totals["operator_kills"],
        [totals["operator_kill_cells"], totals["operator_kills"]],
    )
    qa["operator_death_cells_le_total"] = (
        totals["operator_death_cells"] <= totals["operator_deaths"],
        [totals["operator_death_cells"], totals["operator_deaths"]],
    )
    # 5) map bounds consistent
    qa["map_bounds_consistent"] = (not any(m.get("bounds_mismatch") for m in maps.values()), sorted(maps))
    # 6) every atlas series has casts
    qa["atlas_series_have_casts"] = (
        totals["atlas_casts"] > 0 if totals["atlas_series"] else False,
        [totals["atlas_series"], totals["atlas_casts"]],
    )

    meta = {
        "project": C.PROJECT_NAME,
        "version": C.PROJECT_VERSION,
        "schema_version": C.SCHEMA_VERSION,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "scope": scope,
        "grid": {"n": C.GRID_N, "sectors": C.SECTOR_LABELS, "sector_degrees": C.SECTOR_DEGREES},
        "windows": {"kill_s": C.KILL_WINDOW_S, "death_s": C.DEATH_WINDOW_S, "damage_s": C.DAMAGE_WINDOW_S},
        "thresholds": {"min_setup_n": C.MIN_SETUP_N, "min_operator_rounds": C.MIN_OPERATOR_ROUNDS},
        "excluded_low_rate_events": sorted(C.LOW_RATE_EVENTS),
        "counts": totals,
        "events": sorted(events.values(), key=lambda e: e["event"]),
        "maps": {mp: {"bounds": v["bounds"]} for mp, v in sorted(maps.items())},
        "abilities": abilities_meta,
        "qa": {k: {"ok": bool(v[0]), "detail": v[1]} for k, v in qa.items()},
        "qa_all_ok": all(bool(v[0]) for v in qa.values()),
        "license_note": (
            "Aggregate statistics derived from the GRID Cloud9 x JetBrains hackathon dataset. "
            "No raw GRID events, frames or per-event positions are redistributed. "
            "GRID data is licensed solely for use in this hackathon project and may not be used "
            "for commercial purposes, model training or re-identification."
        ),
    }

    return {
        "meta": meta,
        "teams": sorted(teams.values(), key=lambda t: (-t["rounds"], t["name"])),
        "utility": utility_rows,
        "ability": ability_rows,
        "operator_players": op_players_rows,
        "operator_cells": op_cells_rows,
        "comps": comps_rows,
        "team_rounds": team_rounds_rows,
        "players": sorted(players.values(), key=lambda p: (p["team"], p["name"])),
        "_audit_series": audit_series,
        "_excluded_series": excluded_series or [],
    }


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()
