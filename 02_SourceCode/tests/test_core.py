"""Unit tests for SkyScout core logic (no GRID data required).

Run from 02_SourceCode:
    python -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import math
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import zstandard as zstd

from skyscout import config as C
from skyscout.aggregate import merge_fragments
from skyscout.extract import (
    _peek_supplement,
    _process_feed,
    aim_sector,
    cell_index,
    extract_series,
    parse_ts,
    slump_tier,
)

BOUNDS = {"min_x": 0.0, "min_y": 0.0, "max_x": 1200.0, "max_y": 1200.0}


def _iso(seconds: float) -> str:
    t = datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)
    return t.strftime("%Y-%m-%dT%H:%M:%S.") + f"{t.microsecond // 1000:03d}Z"


class HelperTests(unittest.TestCase):
    def test_parse_ts_epoch(self):
        self.assertAlmostEqual(parse_ts("1970-01-01T00:00:00.000Z"), 0.0, places=6)
        ts = parse_ts("2026-08-03T22:53:03.779Z")
        self.assertAlmostEqual(ts, datetime(2026, 8, 3, 22, 53, 3, 779000, tzinfo=timezone.utc).timestamp(), places=3)

    def test_cell_index_corners_and_clamp(self):
        n = 12
        self.assertEqual(cell_index(0.0, 0.0, BOUNDS, n), 0)
        self.assertEqual(cell_index(1199.0, 1199.0, BOUNDS, n), n * n - 1)
        self.assertEqual(cell_index(100.0, 100.0, BOUNDS, n), 13)  # col 1, row 1
        self.assertEqual(cell_index(700.0, 900.0, BOUNDS, n), 9 * 12 + 7)
        # out-of-bounds clamped to border cells, never dropped
        self.assertEqual(cell_index(-999.0, -999.0, BOUNDS, n), 0)
        self.assertEqual(cell_index(9999.0, 9999.0, BOUNDS, n), n * n - 1)
        self.assertEqual(cell_index(100.0, 9999.0, BOUNDS, n), 11 * 12 + 1)

    def test_cell_index_invalid(self):
        bad = {"min_x": 0.0, "min_y": 0.0, "max_x": 0.0, "max_y": 10.0}
        self.assertIsNone(cell_index(1.0, 1.0, bad))
        self.assertIsNone(cell_index(float("nan"), 1.0, BOUNDS))
        self.assertIsNone(cell_index(1.0, float("inf"), BOUNDS))

    def test_aim_sector_cardinal_and_bins(self):
        self.assertEqual(aim_sector(1.0, 0.0), 0)     # E
        self.assertEqual(aim_sector(1.0, 1.0), 1)     # NE
        self.assertEqual(aim_sector(0.0, 1.0), 2)     # N
        self.assertEqual(aim_sector(-1.0, 1.0), 3)    # NW
        self.assertEqual(aim_sector(-1.0, 0.0), 4)    # W
        self.assertEqual(aim_sector(-1.0, -1.0), 5)   # SW
        self.assertEqual(aim_sector(0.0, -1.0), 6)    # S
        self.assertEqual(aim_sector(1.0, -1.0), 7)    # SE
        # boundary rows at +-22.5 degrees
        self.assertEqual(aim_sector(1.0, math.tan(math.radians(22.4))), 0)
        self.assertEqual(aim_sector(1.0, math.tan(math.radians(22.6))), 1)
        self.assertEqual(aim_sector(1.0, math.tan(math.radians(-22.4))), 0)   # still East bin (boundary -22.5)
        self.assertEqual(aim_sector(1.0, math.tan(math.radians(-22.6))), 7)   # SE
        self.assertIsNone(aim_sector(0.0, 0.0))
        self.assertIsNone(aim_sector(float("nan"), 1.0))

    def test_slump_tier(self):
        self.assertEqual(slump_tier(0.0), 0)
        self.assertEqual(slump_tier(9.99), 0)
        self.assertEqual(slump_tier(10.0), 1)
        self.assertEqual(slump_tier(55.0), 5)
        self.assertEqual(slump_tier(99.9), 9)
        self.assertEqual(slump_tier(250.0), 9)

    def test_ability_meta_and_hints_cover_classes(self):
        for ab, (agent, label, klass) in C.ABILITY_META.items():
            self.assertIn(klass, C.COUNTER_HINTS, f"missing counter hint for class {klass} ({ab})")
            self.assertTrue(agent and label)
        for slot in ("chokehold", "crosscut", "interceptor", "waveform", "harmonize", "m-pulse", "bassquake"):
            self.assertIn(slot, C.ABILITY_META)


def _players(op: bool = False) -> list[dict]:
    items = [{"name": "Classic"}]
    if op:
        items.append({"name": "Operator"})
    return [
        {"id": "P1", "name": "Ace", "position": {"x": 100.0, "y": 100.0},
         "character": {"name": "jett"}, "inventory": {"items": items}},
        {"id": "P3", "name": "Tri", "position": {"x": 400.0, "y": 200.0},
         "character": {"name": "raze"}, "inventory": {"items": [{"name": "Vandal"}]}},
    ]


def _opp_players() -> list[dict]:
    return [
        {"id": "P2", "name": "Bee", "position": {"x": 700.0, "y": 900.0},
         "character": {"name": "sova"}, "inventory": {"items": [{"name": "Vandal"}]}},
        {"id": "P4", "name": "Dee", "position": {"x": 800.0, "y": 300.0},
         "character": {"name": "sage"}, "inventory": {"items": [{"name": "Classic"}]}},
    ]


def _game(gid: str, segs: list[str], *, finished: bool = False, op: bool = False) -> dict:
    return {
        "id": gid, "finished": finished,
        "map": {"name": "testmap", "bounds": {
            "min": {"x": 0.0, "y": 0.0}, "max": {"x": 1200.0, "y": 1200.0}}},
        "segments": [{"id": s, "type": "round"} for s in segs],
        "teams": [
            {"id": "T1", "name": "Alpha", "side": "attacker", "players": _players(op)},
            {"id": "T2", "name": "Beta", "side": "defender", "players": _opp_players()},
        ],
    }


def _kill(killer: str, victim: str, weapon: str, kpos: tuple[float, float], vpos: tuple[float, float]) -> dict:
    return {
        "type": "player-killed-player", "includesFullState": False,
        "actor": {"type": "player", "id": killer, "state": {"game": {"position": {"x": kpos[0], "y": kpos[1]}}},
                  "stateDelta": {"game": {"weaponKills": {weapon: 1}}}},
        "target": {"type": "player", "id": victim, "state": {"game": {"position": {"x": vpos[0], "y": vpos[1]}}}},
    }


def _won(team_id: str, round_id: str) -> dict:
    return {"type": "team-won-round", "includesFullState": False,
            "actor": {"type": "team", "id": team_id}, "target": {"type": "round", "id": round_id}}


def _build_synthetic_feed() -> list[dict]:
    """Two completed games (G1 2 rounds, G3 3 rounds) + one abandoned game (G2 1 round)."""
    envs: list[dict] = []

    def add(sec: float, events: list[dict]) -> None:
        envs.append({"occurredAt": _iso(sec), "events": events})

    def start(sec: float, gid: str, rnum: int, games: list[dict]) -> None:
        add(sec, [{
            "type": "game-started-round", "includesFullState": True,
            "actor": {"type": "game", "id": gid},
            "target": {"type": "round", "id": f"round-{rnum}"},
            "seriesState": {"games": games},
        }])

    def freeze_end(sec: float, rnum: int, games: list[dict]) -> None:
        add(sec, [{
            "type": "round-ended-freezetime", "includesFullState": True,
            "actor": {"type": "round", "id": f"round-{rnum}"},
            "target": {"type": "freezetime", "id": f"freezetime-{rnum}"},
            "seriesState": {"games": games},
        }])

    g1_r1 = _game("G1", ["round-1"])
    g1_r2 = _game("G1", ["round-1", "round-2"])
    g1_done = _game("G1", ["round-1", "round-2"], finished=True)
    g2_r1 = _game("G2", ["round-1"])
    g3_r1 = _game("G3", ["round-1"])
    g3_r2 = _game("G3", ["round-1", "round-2"])
    g3_r3 = _game("G3", ["round-1", "round-2", "round-3"])

    start(0, "G1", 1, [g1_r1])
    freeze_end(2, 1, [g1_r1])
    add(30, [_kill("P3", "P4", "vandal", (400, 200), (800, 300)), _won("T1", "round-1")])
    start(40, "G1", 2, [g1_r2])
    add(70, [_won("T2", "round-2")])
    # G2 is started, wins a round, then is abandoned/restarted (absent from final state)
    start(90, "G2", 1, [g1_done, g2_r1])
    add(95, [_won("T1", "round-1")])
    # G3 replaces G2 in the series state
    start(110, "G3", 1, [g1_done, g3_r1])
    add(121, [_kill("P3", "P4", "vandal", (400, 200), (800, 300)), _won("T1", "round-1")])
    start(150, "G3", 2, [g1_done, g3_r2])
    freeze_end(152, 2, [g1_done, _game("G3", ["round-1", "round-2"], op=True)])
    add(170, [_kill("P1", "P2", "operator", (100, 100), (700, 900))])
    add(171.5, [_kill("P2", "P1", "vandal", (700, 900), (100, 100))])
    add(172, [_won("T1", "round-2")])
    start(180, "G3", 3, [g1_done, g3_r3])
    add(200, [_kill("P2", "P3", "vandal", (700, 900), (400, 200)), _won("T2", "round-3")])
    return envs


def _write_feed(path: Path, envs: list[dict]) -> None:
    with zstd.open(path, "wt", encoding="utf-8") as fh:
        for env in envs:
            fh.write(json.dumps(env) + "\n")


class SyntheticFeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.tmp.name)
        (cls.root / "val").mkdir()
        (cls.root / "val-ability-supplements").mkdir()
        feed = cls.root / "val" / "events_9000001_grid.jsonl.zst"
        _write_feed(feed, _build_synthetic_feed())
        cls.feed_path = feed
        supp = cls.root / "val-ability-supplements" / "9000001.jsonl.zst"
        rows = [
            {"series_id": "9000001", "game_id": "G3", "grid_event_id": "e1", "in_grid": True,
             "occurred_at": _iso(115), "player_id": "P1", "ability": "updraft", "slot": "ABILITY_1",
             "charges_consumed": 1, "frame_before": {"offset_ms": 0}, "frame_after": {"offset_ms": 200},
             "interpolated": {"weight": 0.5, "position": {"x": 100.0, "y": 100.0, "z": 0.0},
                              "view": {"x": 0.0, "y": 1.0, "z": 0.0}, "velocity": {"x": 0.0, "y": 0.0}},
             "quality": "ok"},
            {"series_id": "9000001", "game_id": "G3", "grid_event_id": "e2", "in_grid": True,
             "occurred_at": _iso(118), "player_id": "P3", "ability": "boom-bot", "slot": "ABILITY_1",
             "charges_consumed": 1, "single": True,
             "interpolated": {"position": {"x": 400.0, "y": 200.0}, "view": {"x": 1.0, "y": 0.0}},
             "quality": "gap_exceeded"},
        ]
        with zstd.open(supp, "wt", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r) + "\n")
        cls.supp_path = supp
        cls.frag = extract_series(cls.root, {
            "series_id": "9000001", "event": "Test Event", "stage": "Test",
            "scheduled_start": "2026-01-01T00:00:00Z", "teams": "Alpha vs Beta",
        })

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_feed_rounds_and_abandoned_game(self):
        feed = _process_feed(self.feed_path)
        self.assertEqual(feed["valid_gids"], {"G1", "G3"})
        self.assertEqual(sum(len(r) for r in feed["rounds"].values()), 5)
        self.assertEqual(len(feed["winners"]), 5)
        self.assertEqual(feed["counters"]["dropped_abandoned_rounds"], 1)

    def test_operator_snapshot_uses_active_game(self):
        feed = _process_feed(self.feed_path)
        row = feed["op_rows"]["P1|Alpha"]
        self.assertEqual(row["op_rounds"], 1)
        self.assertEqual(row["op_kills"], 1)
        self.assertEqual(row["op_deaths"], 1)
        self.assertEqual(row["dist_hist"][1], 1)  # 10.0 m -> bin 1
        self.assertEqual(row["maps"], {"testmap": [1, 1, 1]})
        self.assertEqual(row["side"]["attacker"], [1, 1, 1])
        self.assertEqual(row["rounds_played"], 5)
        self.assertEqual(feed["op_cells"][("P1", "Alpha", "testmap", 115, "kill")], 1)
        self.assertEqual(feed["op_cells"][("P1", "Alpha", "testmap", 13, "death")], 1)

    def test_series_fragment_supplement_join(self):
        s = self.frag["series"]
        self.assertEqual(s["games"], 2)
        self.assertEqual(s["rounds"], 5)
        self.assertEqual(s["rounds_resolved"], 5)
        self.assertFalse(s["low_rate"])
        self.assertTrue(s["atlas_included"])
        self.assertEqual(s["supplement"]["rows"], 2)
        self.assertEqual(s["supplement"]["ok"], 1)          # second row quality != ok
        self.assertEqual(s["supplement"]["quality_other"], 1)
        # cast row: P1 jett updraft from (100,100) facing N -> cell 13, sector 2
        row = [r for r in self.frag["atlas"] if r[2] == "updraft"][0]
        self.assertEqual(row, ["testmap", 0, "updraft", "Alpha", 13, 2, 1, 1, 1, 0, 0, 1])
        arow = [r for r in self.frag["ability"] if r[2] == "updraft"][0]
        self.assertEqual(arow, ["testmap", 0, "updraft", "Alpha", 1, 1, 1, 0, 0, 1])
        tr = {tuple(r[:3]): r[3:] for r in self.frag["team_rounds"]}
        self.assertEqual(tr[("Alpha", "testmap", 0)], [5, 3])
        self.assertEqual(tr[("Beta", "testmap", 1)], [5, 2])
        # one comp row per team per round -> 2 rows per round
        self.assertEqual(sum(r[4] for r in self.frag["comps"]), 10)
        # two rows: Alpha on attack and Beta on defense, each counting all 5 rounds
        self.assertEqual(len(self.frag["comps"]), 2)
        self.assertEqual(len(self.frag["op_rows"]), 1)
        self.assertEqual(len(self.frag["op_cells"]), 2)

    def test_merge_fragments_and_qa(self):
        bundle = merge_fragments([self.frag], scope={"id": "test", "label": "Synthetic test"})
        meta = bundle["meta"]
        self.assertEqual(meta["counts"]["series"], 1)
        self.assertEqual(meta["counts"]["rounds"], 5)
        self.assertEqual(meta["counts"]["atlas_casts"], 1)
        self.assertEqual(meta["counts"]["operator_kills"], 1)
        self.assertEqual(meta["counts"]["operator_deaths"], 1)
        self.assertEqual(meta["counts"]["operator_kill_cells"], 1)
        self.assertEqual(meta["counts"]["operator_death_cells"], 1)
        self.assertTrue(meta["qa_all_ok"], meta["qa"])
        self.assertEqual(len(bundle["_audit_series"]), 1)
        self.assertEqual(bundle["teams"], [{"name": "Alpha", "rounds": 5, "wins": 3},
                                           {"name": "Beta", "rounds": 5, "wins": 2}])
        self.assertIn("updraft", meta["abilities"])
        self.assertEqual(bundle["operator_players"][0]["name"], "Ace")

    def test_merge_accumulates_across_series(self):
        bundle = merge_fragments([self.frag, self.frag], scope={"id": "test2", "label": "double"})
        self.assertEqual(bundle["meta"]["counts"]["rounds"], 10)
        self.assertEqual(bundle["meta"]["counts"]["atlas_casts"], 2)
        self.assertEqual(bundle["operator_players"][0]["op_kills"], 2)
        self.assertTrue(bundle["meta"]["qa_all_ok"], bundle["meta"]["qa"])
        cell_rows = [r for r in bundle["utility"] if r[2] == "updraft"]
        self.assertEqual(cell_rows[0][6], 2)  # casts doubled


class SupplementRateTests(unittest.TestCase):
    def test_peek_detects_low_rate_from_gaps(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "s.jsonl.zst"
            with zstd.open(p, "wt", encoding="utf-8") as fh:
                for i in range(80):
                    fh.write(json.dumps({"frame_before": {"offset_ms": i * 1000},
                                         "frame_after": {"offset_ms": i * 1000 + 1000}}) + "\n")
            low, buffered, _ = _peek_supplement(p, declared_low=False)
            self.assertTrue(low)
            self.assertEqual(len(buffered), 80)

    def test_peek_keeps_5hz_high_quality(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "s.jsonl.zst"
            with zstd.open(p, "wt", encoding="utf-8") as fh:
                for i in range(80):
                    fh.write(json.dumps({"frame_before": {"offset_ms": i * 200},
                                         "frame_after": {"offset_ms": i * 200 + 200}}) + "\n")
            low, buffered, _ = _peek_supplement(p, declared_low=False)
            self.assertFalse(low)
            self.assertEqual(len(buffered), 80)


if __name__ == "__main__":
    unittest.main()
