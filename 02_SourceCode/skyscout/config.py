"""PHANToM SkyScout - shared configuration and VALORANT domain knowledge.

All data reads come from a local clone of the official GRID starter repository
(the path is supplied via STL_DATA_DIR or --data-dir).  Nothing in this project
redistributes raw GRID data.
"""
from __future__ import annotations

import os
from pathlib import Path

SCHEMA_VERSION = "1.0.0"
PROJECT_VERSION = "0.1.0"
PROJECT_NAME = "PHANToM SkyScout"

# Spatial aggregation contract -------------------------------------------------
GRID_N = 12            # N x N cells over each map's GRID bounds
NUM_SECTORS = 8        # 45-degree aim sectors, 0 = +x (East), counter-clockwise
SECTOR_LABELS = ["E", "NE", "N", "NW", "W", "SW", "S", "SE"]
SECTOR_DEGREES = [0, 45, 90, 135, 180, 225, 270, 315]

# Outcome observation windows (seconds after an ability cast) -----------------
KILL_WINDOW_S = 6.0    # team kill conversion window
DEATH_WINDOW_S = 6.0   # caster punished window
DAMAGE_WINDOW_S = 3.0  # caster ability damage window

# Minimum sample thresholds used by the UI / briefs ----------------------------
MIN_SETUP_N = 5        # casts required before showing a rate for a setup
MIN_OPERATOR_ROUNDS = 5  # rounds with an Operator required for an operator card

# Events whose movement samples are 1 Hz (supplement README).  They are kept in
# the Operator profiler (no movement dependency) but excluded from the spatial
# Utility Atlas so that precise placement claims stay 5 Hz-clean.
LOW_RATE_EVENTS = {
    "VCT Americas - Kickoff 2025",
    "VCT Americas - Stage 1 2025",
    "VCT Americas - Stage 2 2025",
}

# Agent roles (public VALORANT role taxonomy; used for grouping in the UI) ------
AGENT_ROLES = {
    "astra": "Controller", "brimstone": "Controller", "clove": "Controller",
    "harbor": "Controller", "omen": "Controller", "viper": "Controller",
    "fade": "Initiator", "gekko": "Initiator", "kayo": "Initiator",
    "sova": "Initiator", "skye": "Initiator", "breach": "Initiator",
    "tejo": "Initiator", "waylay": "Duelist",
    "iso": "Duelist", "jett": "Duelist", "neon": "Duelist",
    "kay/o": "Initiator",
    "phoenix": "Duelist", "raze": "Duelist", "reyna": "Duelist",
    "yoru": "Duelist", "vyse": "Sentinel", "chamber": "Sentinel",
    "cypher": "Sentinel", "deadlock": "Sentinel", "killjoy": "Sentinel",
    "sage": "Sentinel", "tejo_initiator": "Initiator",
}
AGENT_ROLES.update({"waylay": "Duelist", "miks": "Controller", "veto": "Sentinel"})

AGENT_LABELS = {
    "kayo": "KAY/O", "kay/o": "KAY/O", "neon": "Neon", "miks": "Miks", "veto": "Veto", "omen": "Omen", "viper": "Viper",
    "sova": "Sova", "jett": "Jett", "raze": "Raze", "breach": "Breach",
    "skye": "Skye", "yoru": "Yoru", "astra": "Astra", "chamber": "Chamber",
    "killjoy": "Killjoy", "cypher": "Cypher", "sage": "Sage",
    "phoenix": "Phoenix", "reyna": "Reyna", "fade": "Fade", "harbor": "Harbor",
    "gekko": "Gekko", "deadlock": "Deadlock", "iso": "Iso", "clove": "Clove",
    "vyse": "Vyse", "tejo": "Tejo", "waylay": "Waylay", "brimstone": "Brimstone",
}

# Ability -> (agent, display label, class).  Classes drive counter-tip rules and
# UI colouring: info, smoke, flash, molly, wall, trap, mobility, heal, buff,
# ultimate, utility.  Unknown ids fall back to (empirical agent, title-cased id,
# "utility") at aggregation time, so the pipeline never drops a real ability.
ABILITY_META = {
    # Brimstone
    "incindiary": ("brimstone", "Incendiary", "molly"),
    "incendiary": ("brimstone", "Incendiary", "molly"),
    "stim-beacon": ("brimstone", "Stim Beacon", "buff"),
    "sky-smoke": ("brimstone", "Sky Smoke", "smoke"),
    "orbital-strike": ("brimstone", "Orbital Strike", "ultimate"),
    # Viper
    "snake-bite": ("viper", "Snake Bite", "molly"),
    "poison-cloud": ("viper", "Poison Cloud", "smoke"),
    "toxic-screen": ("viper", "Toxic Screen", "wall"),
    "viper's-pit": ("viper", "Viper's Pit", "ultimate"),
    # Omen
    "shrouded-step": ("omen", "Shrouded Step", "mobility"),
    "paranoia": ("omen", "Paranoia", "flash"),
    "dark-cover": ("omen", "Dark Cover", "smoke"),
    "from-the-shadows": ("omen", "From the Shadows", "ultimate"),
    # Killjoy
    "nanoswarm": ("killjoy", "Nanoswarm", "molly"),
    "alarmbot": ("killjoy", "Alarmbot", "trap"),
    "turret": ("killjoy", "Turret", "trap"),
    "lockdown": ("killjoy", "Lockdown", "ultimate"),
    # Cypher
    "trapwire": ("cypher", "Trapwire", "trap"),
    "cyber-cage": ("cypher", "Cyber Cage", "smoke"),
    "spycam": ("cypher", "Spycam", "info"),
    "neural-theft": ("cypher", "Neural Theft", "ultimate"),
    # Sova
    "owl-drone": ("sova", "Owl Drone", "info"),
    "shock-bolt": ("sova", "Shock Bolt", "molly"),
    "recon-bolt": ("sova", "Recon Bolt", "info"),
    "hunter's-fury": ("sova", "Hunter's Fury", "ultimate"),
    # Sage
    "barrier-orb": ("sage", "Barrier Orb", "wall"),
    "slow-orb": ("sage", "Slow Orb", "trap"),
    "healing-orb": ("sage", "Healing Orb", "heal"),
    "resurrection": ("sage", "Resurrection", "ultimate"),
    # Phoenix
    "blaze": ("phoenix", "Blaze", "wall"),
    "curveball": ("phoenix", "Curveball", "flash"),
    "hot-hands": ("phoenix", "Hot Hands", "molly"),
    "run-it-back": ("phoenix", "Run It Back", "ultimate"),
    # Jett
    "cloudburst": ("jett", "Cloudburst", "smoke"),
    "updraft": ("jett", "Updraft", "mobility"),
    "tailwind": ("jett", "Tailwind", "mobility"),
    "blade-storm": ("jett", "Blade Storm", "ultimate"),
    # Reyna
    "leer": ("reyna", "Leer", "flash"),
    "devour": ("reyna", "Devour", "heal"),
    "dismiss": ("reyna", "Dismiss", "mobility"),
    "empress": ("reyna", "Empress", "ultimate"),
    # Raze
    "boom-bot": ("raze", "Boom Bot", "trap"),
    "blast-pack": ("raze", "Blast Pack", "mobility"),
    "paint-shells": ("raze", "Paint Shells", "molly"),
    "showstopper": ("raze", "Showstopper", "ultimate"),
    # Breach
    "aftershock": ("breach", "Aftershock", "molly"),
    "flashpoint": ("breach", "Flashpoint", "flash"),
    "fault-line": ("breach", "Fault Line", "trap"),
    "rolling-thunder": ("breach", "Rolling Thunder", "ultimate"),
    # Skye
    "regrowth": ("skye", "Regrowth", "heal"),
    "trailblazer": ("skye", "Trailblazer", "info"),
    "guiding-light": ("skye", "Guiding Light", "flash"),
    "seekers": ("skye", "Seekers", "ultimate"),
    # Yoru
    "fakeout": ("yoru", "Fakeout", "info"),
    "blindside": ("yoru", "Blindside", "flash"),
    "gatecrash": ("yoru", "Gatecrash", "mobility"),
    "dimensional-drift": ("yoru", "Dimensional Drift", "ultimate"),
    # Astra
    "gravity-well": ("astra", "Gravity Well", "trap"),
    "nova-pulse": ("astra", "Nova Pulse", "flash"),
    "nebula": ("astra", "Nebula", "smoke"),
    "cosmic-divide": ("astra", "Cosmic Divide", "ultimate"),
    "stars": ("astra", "Astral Star", "trap"),
    # Miks (Controller, 2026)
    "waveform": ("miks", "Waveform", "smoke"),
    "harmonize": ("miks", "Harmonize", "buff"),
    "m-pulse": ("miks", "M-Pulse", "heal"),
    "bassquake": ("miks", "Bassquake", "ultimate"),
    # Veto (Sentinel, 2025)
    "chokehold": ("veto", "Chokehold", "trap"),
    "crosscut": ("veto", "Crosscut", "mobility"),
    "interceptor": ("veto", "Interceptor", "antiu"),
    "evolution": ("veto", "Evolution", "ultimate"),
    "nebula-dissipate": ("astra", "Nebula (Dissipate)", "smoke"),
    # KAY/O
    "fragment": ("kayo", "FRAG/ment", "molly"),
    "frag-ment": ("kayo", "FRAG/ment", "molly"),
    "flash-drive": ("kayo", "FLASH/drive", "flash"),
    "zero-point": ("kayo", "ZERO/point", "info"),
    "null-command": ("kayo", "NULL/cmd", "ultimate"),
    "null-cmd": ("kayo", "NULL/cmd", "ultimate"),
    # Chamber
    "trademark": ("chamber", "Trademark", "trap"),
    "headhunter": ("chamber", "Headhunter", "buff"),
    "rendezvous": ("chamber", "Rendezvous", "mobility"),
    "tour-de-force": ("chamber", "Tour De Force", "ultimate"),
    # Neon
    "high-gear": ("neon", "High Gear", "mobility"),
    "relay-bolt": ("neon", "Relay Bolt", "trap"),
    "fast-lane": ("neon", "Fast Lane", "wall"),
    "overdrive": ("neon", "Overdrive", "ultimate"),
    # Fade
    "prowler": ("fade", "Prowler", "info"),
    "seize": ("fade", "Seize", "trap"),
    "haunt": ("fade", "Haunt", "info"),
    "nightfall": ("fade", "Nightfall", "ultimate"),
    # Harbor
    "cascade": ("harbor", "Cascade", "wall"),
    "cove": ("harbor", "Cove", "smoke"),
    "high-tide": ("harbor", "High Tide", "trap"),
    "reckoning": ("harbor", "Reckoning", "ultimate"),
    "storm-surge": ("harbor", "Storm Surge", "trap"),
    # Gekko
    "mosh-pit": ("gekko", "Mosh Pit", "molly"),
    "wingman": ("gekko", "Wingman", "trap"),
    "dizzy": ("gekko", "Dizzy", "flash"),
    "thrash": ("gekko", "Thrash", "ultimate"),
    # Deadlock
    "gravnet": ("deadlock", "GravNet", "trap"),
    "sonic-sensor": ("deadlock", "Sonic Sensor", "info"),
    "barrier-mesh": ("deadlock", "Barrier Mesh", "wall"),
    "annihilation": ("deadlock", "Annihilation", "ultimate"),
    # Iso
    "undercut": ("iso", "Undercut", "trap"),
    "double-tap": ("iso", "Double Tap", "buff"),
    "contingency": ("iso", "Contingency", "wall"),
    "kill-contract": ("iso", "Kill Contract", "ultimate"),
    # Clove
    "pick-me-up": ("clove", "Pick-Me-Up", "heal"),
    "meddle": ("clove", "Meddle", "trap"),
    "ruse": ("clove", "Ruse", "smoke"),
    "not-dead-yet": ("clove", "Not Dead Yet", "ultimate"),
    # Vyse
    "razorvine": ("vyse", "Razorvine", "trap"),
    "shear": ("vyse", "Shear", "wall"),
    "arc-rose": ("vyse", "Arc Rose", "flash"),
    "steel-garden": ("vyse", "Steel Garden", "ultimate"),
    # Tejo
    "special-delivery": ("tejo", "Special Delivery", "trap"),
    "stealth-drone": ("tejo", "Stealth Drone", "info"),
    "guided-salvo": ("tejo", "Guided Salvo", "molly"),
    "armageddon": ("tejo", "Armageddon", "ultimate"),
    # Waylay
    "light-speed": ("waylay", "Light Speed", "mobility"),
    "refract": ("waylay", "Refract", "flash"),
    "convergence": ("waylay", "Convergence", "molly"),
    "convergent-paths": ("waylay", "Convergence", "molly"),
    "saturate": ("waylay", "Saturate", "ultimate"),
}

# Ability classes and short counter-drill hints used by the deterministic brief
# generator (scouting_notes) when a team leans on a setup.
COUNTER_HINTS = {
    "info": "Break line of sight before crossing the marked lane; pre-place a smoke or stroll wide of the common recon spot. Re-clear with a teammate instead of solo-holding.",
    "smoke": "Do not burn a Sentinel trap on the smoke edge; hold an off-angle inside the smoke or contest the cast origin (marked cell) before the wall settles.",
    "flash": "Turn from the marked aim line (the cast cell shows where it is thrown from); play around hard cover rather than long corridors, and pre-fire the flash-pop peek.",
    "molly": "Clear the marked landing lane after the first tick; have a teammate ready to trade the caster while the molly is on cooldown.",
    "wall": "Play for the opposite site or take a short mid-round repost; the wall cast cells tell you which choke they are trying to close.",
    "trap": "Destroy or bait the trap before committing; the cast cells mark where utility is anchored, so clear those cells first.",
    "mobility": "Track the cast cells as an entry tell; delay your first contact and hold an interior angle rather than a long sightline.",
    "heal": "Push the marked corridor immediately; sustain abilities reward long fights, so force the trade early and deny the re-peek.",
    "buff": "Fine. Treat the marked lane as a fast-tempo tell and play for a quick trade rather than a long hold.",
    "antiu": "Clear the Interceptor device first (it destroys thrown utility in line of sight) before committing a full utility execute; bait it with a cheap flash or shoot it.",
    "ultimate": "Track ultimate timing: when the cast origin lights up on this lane, collapse site and trade space for time until it ends.",
    "utility": "Contest the marked cast cell and re-clear the lane after the utility expires; avoid overddedicated holds on this corridor.",
}

DEFAULT_DATA_DIR = os.environ.get(
    "STL_DATA_DIR", str(Path.home() / "stl-grid-data")
)
