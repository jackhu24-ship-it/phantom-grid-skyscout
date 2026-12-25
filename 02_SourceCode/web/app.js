/* SkyScout dashboard — vanilla JS, no external dependencies, offline-friendly. */
(function () {
  "use strict";

  const SECTOR_LABELS = ["E", "NE", "N", "NW", "W", "SW", "S", "SE"];
  const SECTOR_ARROWS = ["→", "↗", "↑", "↖", "←", "↙", "↓", "↘"];

  const AGENT_LABELS = {
    astra: "Astra", breach: "Breach", brimstone: "Brimstone", chamber: "Chamber", clove: "Clove",
    cypher: "Cypher", deadlock: "Deadlock", fade: "Fade", gekko: "Gekko", harbor: "Harbor",
    iso: "Iso", jett: "Jett", "kay/o": "KAY/O", kayo: "KAY/O", killjoy: "Killjoy", miks: "Miks",
    neon: "Neon", omen: "Omen", phoenix: "Phoenix", raze: "Raze", reyna: "Reyna", sage: "Sage",
    skye: "Skye", sova: "Sova", tejo: "Tejo", viper: "Viper", veto: "Veto", vyse: "Vyse",
    waylay: "Waylay", yoru: "Yoru"
  };

  const COUNTER_HINTS = {
    info: "Break line of sight before crossing the marked lane; pre-place a smoke or walk wide of the common recon spot. Re-clear with a teammate instead of solo-holding.",
    smoke: "Do not burn a Sentinel trap on the smoke edge; hold an off-angle inside the smoke or contest the cast origin (marked cell) before the wall settles.",
    flash: "Turn from the marked aim line (the cast cell shows where it is thrown from); play around hard cover instead of long corridors, and pre-fire the flash-pop peek.",
    molly: "Clear the marked landing lane after the first tick; have a teammate ready to trade the caster while the molly is on cooldown.",
    wall: "Play for the opposite site or take a short mid-round repost; the wall cast cells show which choke they are trying to close.",
    trap: "Destroy or bait the trap before committing; the cast cells mark where utility is anchored, so clear those cells first.",
    mobility: "Treat the cast cells as an entry tell; delay first contact and hold an interior angle rather than a long sightline.",
    heal: "Push the marked corridor immediately; sustain abilities reward long fights, so force the trade early and deny the re-peek.",
    buff: "Treat the marked lane as a fast-tempo tell and play for a quick trade rather than a long hold.",
    antiu: "Clear the Interceptor device first (it destroys thrown utility in line of sight) before committing a full utility execute; bait it with a cheap flash or shoot it.",
    ultimate: "Track ultimate timing: when the cast origin lights up on this lane, collapse site and trade space for time until it ends.",
    utility: "Contest the marked cast cell and re-clear the lane after the utility expires; avoid over-dedicated holds on this corridor."
  };

  const METRIC_LABELS = {
    volume: "Cast volume", conv: "Kill conversion", punish: "Caster punished",
    dmg: "Damage per cast", win: "Win share"
  };

  let DATA = null;
  let N = 12;
  let MIN_N = 5;
  let MIN_OP = 5;
  let IDX = {};

  const S = {
    team: null, map: null, side: 0, ability: "ALL", klass: "all", metric: "volume", selectedCell: null,
    opTeam: null, opPlayer: null, opMap: null,
    compTeam: null, compMap: "all",
    briefTeam: null, briefMap: null
  };
  let lastBriefMd = "";

  // ------------------------------------------------------------------ helpers
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmtInt = (n) => Number(n || 0).toLocaleString("en-US");
  const pctStr = (r, digits = 0) => (r == null || isNaN(r) ? "–" : (r * 100).toFixed(digits) + "%");
  const ratio = (a, b) => (b ? a / b : 0);
  const mapLabel = (m) => (m ? m.charAt(0).toUpperCase() + m.slice(1) : "–");
  const sideLabel = (s) => (Number(s) === 0 ? "Attack" : "Defense");
  const agentLabel = (a) => AGENT_LABELS[a] || (a ? a.split(/[-_/]/).map((w) => (w ? w[0].toUpperCase() + w.slice(1) : w)).join(" ") : "Unknown");
  const abilityMeta = (ab) => (DATA.meta.abilities && DATA.meta.abilities[ab]) || { agent: "unknown", label: ab, "class": "utility", casts: 0 };
  const teamRounds = (team, map, side) => IDX.teamRounds.get(team + "|" + map + "|" + side) || [0, 0];
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const pushTo = (map, key, val) => { let arr = map.get(key); if (!arr) { arr = []; map.set(key, arr); } arr.push(val); };

  function heatColor(t) {
    t = clamp(t, 0, 1);
    const stops = [[15, 23, 42], [14, 116, 144], [34, 211, 238], [250, 204, 21]];
    const pos = t * (stops.length - 1);
    const i = Math.min(stops.length - 2, Math.floor(pos));
    const f = pos - i;
    const a = stops[i], b = stops[i + 1];
    return "rgb(" + Math.round(a[0] + (b[0] - a[0]) * f) + "," + Math.round(a[1] + (b[1] - a[1]) * f) + "," + Math.round(a[2] + (b[2] - a[2]) * f) + ")";
  }
  function mixColor(from, to, t) {
    t = clamp(t, 0, 1);
    return "rgb(" + Math.round(from[0] + (to[0] - from[0]) * t) + "," + Math.round(from[1] + (to[1] - from[1]) * t) + "," + Math.round(from[2] + (to[2] - from[2]) * t) + ")";
  }
  const bgRgb = [13, 24, 42];

  function cellRef(c) {
    const col = c % N + 1, row = Math.floor(c / N) + 1;
    return "C" + col + "·R" + row;
  }

  // ------------------------------------------------------------------ data indexes
  function buildIndexes() {
    IDX = {
      util: new Map(), ability: new Map(), abilityKey: new Map(), teamRounds: new Map(),
      compsTeam: new Map(), opByTeam: new Map(), opCells: new Map(), mapsByTeam: new Map()
    };
    for (const r of DATA.utility) {
      const key = r[3] + "|" + r[0] + "|" + r[1] + "|" + r[2];
      pushTo(IDX.util, key, r);
    }
    for (const r of DATA.ability) {
      const tms = r[3] + "|" + r[0] + "|" + r[1];
      pushTo(IDX.ability, tms, r);
      IDX.abilityKey.set(tms + "|" + r[2], r);
    }
    for (const r of DATA.team_rounds) {
      IDX.teamRounds.set(r[0] + "|" + r[1] + "|" + r[2], [r[3], r[4]]);
      const mset = IDX.mapsByTeam.get(r[0]) || new Map();
      mset.set(r[1], (mset.get(r[1]) || 0) + r[3]);
      IDX.mapsByTeam.set(r[0], mset);
    }
    for (const r of DATA.comps) pushTo(IDX.compsTeam, r[0], r);
    for (const p of DATA.operator_players) pushTo(IDX.opByTeam, p.team, p);
    for (const arr of IDX.opByTeam.values()) arr.sort((a, b) => b.op_kills - a.op_kills || b.op_rounds - a.op_rounds || a.name.localeCompare(b.name));
    for (const r of DATA.operator_cells) pushTo(IDX.opCells, r[0] + "|" + r[1], r);
  }

  function mapsForTeam(team) {
    const mset = IDX.mapsByTeam.get(team);
    if (!mset) return DATA.meta.maps ? Object.keys(DATA.meta.maps) : [];
    return Array.from(mset.keys()).sort();
  }
  function topMapForTeam(team) {
    const mset = IDX.mapsByTeam.get(team);
    let best = null, bestN = -1;
    if (mset) for (const [m, n] of mset) if (n > bestN) { best = m; bestN = n; }
    return best || (Object.keys(DATA.meta.maps || {})[0] || null);
  }
  function teamsList() { return DATA.teams.map((t) => t.name); }

  function fillSelect(sel, options, value) {
    sel.innerHTML = options.map((o) => '<option value="' + esc(o.value) + '"' + (String(o.value) === String(value) ? " selected" : "") + ">" + esc(o.label) + "</option>").join("");
  }

  // ------------------------------------------------------------------ boot
  function boot() {
    if (!DATA) {
      if (window.SKYSCOUT_DATA) {
        DATA = window.SKYSCOUT_DATA;
      } else {
        fetch("data/aggregate.json").then((r) => r.json()).then((d) => { DATA = d; init(); }).catch((e) => showError(e));
        return;
      }
    }
    init();
  }
  function showError(e) {
    const b = $("loadError");
    b.hidden = false;
    b.textContent = "Could not load data/aggregate.js or data/aggregate.json. Run the pipeline (python -m skyscout --scope gc_na_2026 --out web/data) or serve this folder with a local web server. (" + e + ")";
  }

  function init() {
    N = (DATA.meta.grid && DATA.meta.grid.n) || 12;
    MIN_N = (DATA.meta.thresholds && DATA.meta.thresholds.min_setup_n) || 5;
    MIN_OP = (DATA.meta.thresholds && DATA.meta.thresholds.min_operator_rounds) || 5;
    buildIndexes();

    const c = DATA.meta.counts || {};
    $("statSeries").textContent = fmtInt(c.series);
    $("statGames").textContent = fmtInt(c.games);
    $("statRounds").textContent = fmtInt(c.rounds);
    $("statCasts").textContent = fmtInt(c.atlas_casts);
    $("statOpKills").textContent = fmtInt(c.operator_kills);
    $("footVersion").textContent = "v" + DATA.meta.version;
    $("footStamp").textContent = "Aggregate built " + DATA.meta.generated_at_utc + " · " + (DATA.meta.scope ? DATA.meta.scope.label : "");

    const teams = teamsList();
    const preferred = teams.includes("Cloud9 GC") ? "Cloud9 GC" : teams[0];
    S.team = preferred; S.map = topMapForTeam(preferred); S.side = 0; S.ability = "ALL"; S.klass = "all"; S.metric = "volume";
    S.opTeam = preferred;
    S.compTeam = preferred; S.compMap = "all";
    S.briefTeam = preferred; S.briefMap = topMapForTeam(preferred);

    const initialTab = applyQueryParams();
    const qMetric = new URLSearchParams(location.search).get("metric");
    if (qMetric && METRIC_LABELS[qMetric]) {
      document.querySelectorAll("#metricButtons button").forEach((b) => b.classList.toggle("is-active", b.dataset.metric === S.metric));
    }

    bindStaticEvents();
    initUtilityControls();
    initOperatorControls();
    initCompsControls();
    initBriefControls();
    renderMethod();
    renderUtility();
    renderOperator();
    renderComps();
    renderBrief();
    if (initialTab) switchTab(initialTab);
  }

  function applyQueryParams() {
    const q = new URLSearchParams(location.search);
    const teams = teamsList();
    const team = q.get("team");
    if (team && teams.includes(team)) S.team = team;
    const map = q.get("map");
    S.map = (map && mapsForTeam(S.team).includes(map)) ? map : topMapForTeam(S.team);
    if (q.get("side") === "0" || q.get("side") === "1") S.side = Number(q.get("side"));
    if (q.get("klass")) S.klass = q.get("klass");
    if (q.get("metric") && METRIC_LABELS[q.get("metric")]) S.metric = q.get("metric");
    S.ability = "ALL";
    const ability = q.get("ability");
    if (ability) S.ability = ability;
    const opTeam = q.get("opteam"); if (opTeam && teams.includes(opTeam)) S.opTeam = opTeam;
    const opPlayer = q.get("opplayer"); if (opPlayer) S.opPlayer = opPlayer;
    const opMap = q.get("opmap"); if (opMap) S.opMap = opMap;
    const compTeam = q.get("compteam"); if (compTeam && teams.includes(compTeam)) S.compTeam = compTeam;
    const compMap = q.get("compmap");
    if (compMap && (compMap === "all" || mapsForTeam(S.compTeam).includes(compMap))) S.compMap = compMap;
    const briefTeam = q.get("briefteam");
    if (briefTeam && teams.includes(briefTeam)) { S.briefTeam = briefTeam; S.briefMap = topMapForTeam(briefTeam); }
    const briefMap = q.get("briefmap");
    if (briefMap && mapsForTeam(S.briefTeam).includes(briefMap)) S.briefMap = briefMap;
    const tab = q.get("tab");
    if (tab === "atlas") return "utility";
    return ["utility", "operator", "comps", "brief", "method"].includes(tab) ? tab : null;
  }

  function bindStaticEvents() {
    document.querySelectorAll(".tab").forEach((btn) => {
      btn.addEventListener("click", () => switchTab(btn.dataset.tab));
    });
    $("teamSelect").addEventListener("change", (e) => {
      S.team = e.target.value;
      const maps = mapsForTeam(S.team);
      if (maps.indexOf(S.map) < 0) S.map = maps[0] || null;
      S.ability = "ALL"; S.klass = "all"; S.selectedCell = null;
      populateUtilityControls();
      renderUtility();
    });
    $("mapSelect").addEventListener("change", (e) => {
      S.map = e.target.value; S.ability = "ALL"; S.selectedCell = null;
      populateUtilityControls();
      renderUtility();
    });
    $("sideSelect").addEventListener("change", (e) => {
      S.side = Number(e.target.value); S.ability = "ALL"; S.selectedCell = null;
      populateUtilityControls();
      renderUtility();
    });
    $("abilitySelect").addEventListener("change", (e) => {
      S.ability = e.target.value; S.selectedCell = null;
      renderUtility();
    });
    $("classSelect").addEventListener("change", (e) => {
      S.klass = e.target.value; S.ability = "ALL"; S.selectedCell = null;
      populateUtilityControls();
      renderUtility();
    });
    $("metricButtons").addEventListener("click", (e) => {
      const b = e.target.closest("button[data-metric]");
      if (!b) return;
      S.metric = b.dataset.metric;
      document.querySelectorAll("#metricButtons button").forEach((x) => x.classList.toggle("is-active", x === b));
      renderUtility();
    });
    $("opTeamSelect").addEventListener("change", (e) => {
      S.opTeam = e.target.value; S.opPlayer = null; S.opMap = null;
      populateOpControls();
      renderOperator();
    });
    $("opPlayerSelect").addEventListener("change", (e) => {
      S.opPlayer = e.target.value; S.opMap = null;
      populateOpMapSelect();
      renderOperator();
    });
    $("opMapSelect").addEventListener("change", (e) => {
      S.opMap = e.target.value;
      renderOperatorDetail();
      renderOpHeat();
    });
    $("compTeamSelect").addEventListener("change", (e) => {
      S.compTeam = e.target.value; S.compMap = "all";
      populateCompsControls();
      renderComps();
    });
    $("compMapSelect").addEventListener("change", (e) => {
      S.compMap = e.target.value; renderComps();
    });
    $("briefTeamSelect").addEventListener("change", (e) => {
      S.briefTeam = e.target.value;
      const maps = mapsForTeam(S.briefTeam);
      if (maps.indexOf(S.briefMap) < 0) S.briefMap = topMapForTeam(S.briefTeam);
      populateBriefControls();
      renderBrief();
    });
    $("briefMapSelect").addEventListener("change", (e) => {
      S.briefMap = e.target.value; renderBrief();
    });
    $("copyBriefBtn").addEventListener("click", async () => {
      const ok = await copyText(lastBriefMd || "");
      const btn = $("copyBriefBtn");
      const old = btn.textContent;
      btn.textContent = ok ? "Copied ✓" : "Copy failed — select manually";
      setTimeout(() => { btn.textContent = old; }, 1600);
    });
  }

  function switchTab(name) {
    document.querySelectorAll(".tab").forEach((b) => {
      const active = b.dataset.tab === name;
      b.classList.toggle("is-active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    document.querySelectorAll(".tab-panel").forEach((p) => { p.classList.toggle("is-active", p.id === "tab-" + name); p.hidden = p.id !== "tab-" + name; });
  }

  // ================================================================== UTILITY ATLAS
  function abilityRowsFor(tms, klass) {
    const rows = IDX.ability.get(tms) || [];
    return rows.filter((r) => klass === "all" || abilityMeta(r[2])["class"] === klass);
  }

  function initUtilityControls() {
    const teamSel = $("teamSelect");
    teamSel.innerHTML = teamsList().map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>").join("");
    populateUtilityControls();
  }

  function populateUtilityControls() {
    const teamSel = $("teamSelect");
    if (!teamsList().includes(S.team)) S.team = teamsList()[0];
    teamSel.value = S.team;
    const maps = mapsForTeam(S.team);
    if (maps.indexOf(S.map) < 0) S.map = maps[0] || null;
    $("mapSelect").innerHTML = maps.map((m) => '<option value="' + esc(m) + '"' + (m === S.map ? " selected" : "") + ">" + esc(mapLabel(m)) + "</option>").join("");
    $("sideSelect").value = String(S.side);
    $("classSelect").value = S.klass;

    // ability list across both sides for team+map, filtered by class
    const totals = new Map();
    for (const side of [0, 1]) {
      for (const r of abilityRowsFor(S.team + "|" + S.map + "|" + side, S.klass)) {
        totals.set(r[2], (totals.get(r[2]) || 0) + r[4]);
      }
    }
    const opts = [{ value: "ALL", label: "All abilities" + (S.klass === "all" ? "" : " · " + S.klass) }];
    Array.from(totals.entries()).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).forEach(([ab, casts]) => {
      const m = abilityMeta(ab);
      opts.push({ value: ab, label: agentLabel(m.agent) + " — " + m.label + " (" + fmtInt(casts) + " casts)" });
    });
    if (S.ability !== "ALL" && !totals.has(S.ability)) S.ability = "ALL";
    $("abilitySelect").innerHTML = opts.map((o) => '<option value="' + esc(o.value) + '"' + (o.value === S.ability ? " selected" : "") + ">" + esc(o.label) + "</option>").join("");
  }

  function computeAtlas() {
    const tms = S.team + "|" + S.map + "|" + S.side;
    const abRows = abilityRowsFor(tms, S.klass).filter((r) => S.ability === "ALL" || r[2] === S.ability);
    const cells = new Map();
    const addRows = (rows) => {
      for (const r of rows) {
        const c = r[4];
        let acc = cells.get(c);
        if (!acc) { acc = { casts: 0, conv: 0, dmg: 0, deaths: 0, wins: 0, sectors: {} }; cells.set(c, acc); }
        acc.casts += r[6]; acc.conv += r[8]; acc.dmg += r[9]; acc.deaths += r[10]; acc.wins += r[11];
        acc.sectors[r[5]] = (acc.sectors[r[5]] || 0) + r[6];
      }
    };
    for (const r of abRows) addRows(IDX.util.get(tms + "|" + r[2]) || []);
    const stats = { casts: 0, rounds: 0, conv: 0, dmg: 0, deaths: 0, wins: 0 };
    for (const r of abRows) { stats.casts += r[4]; stats.rounds += r[5]; stats.conv += r[6]; stats.dmg += r[7]; stats.deaths += r[8]; stats.wins += r[9]; }
    return { cells, stats, abRows, tms, baseline: teamRounds(S.team, S.map, S.side) };
  }

  function metricScale(cells, metric) {
    const floors = { volume: 1, conv: 0.2, punish: 0.2, dmg: 50, win: 0.5 };
    let max = floors[metric] || 1;
    for (const cell of cells.values()) {
      const v = metricValue(metric, cell);
      if (v != null && v > max) max = v;
    }
    return max;
  }
  function metricValue(metric, cell) {
    if (!cell || !cell.casts) return null;
    if (metric === "volume") return cell.casts;
    if (cell.casts < MIN_N) return null;
    if (metric === "conv") return cell.conv / cell.casts;
    if (metric === "punish") return cell.deaths / cell.casts;
    if (metric === "dmg") return cell.dmg / cell.casts;
    if (metric === "win") return cell.wins / cell.casts;
    return null;
  }
  function metricText(metric, v) {
    if (v == null) return "–";
    if (metric === "volume") return fmtInt(v);
    if (metric === "dmg") return String(Math.round(v));
    return pctStr(v);
  }

  function renderUtility() {
    if (!S.map) return;
    const atlas = computeAtlas();
    const scaleMax = metricScale(atlas.cells, S.metric);
    const specific = S.ability !== "ALL";
    const meta = specific ? abilityMeta(S.ability) : null;
    const srcLabel = specific ? agentLabel(meta.agent) + " — " + meta.label : "All abilities" + (S.klass === "all" ? "" : " · " + S.klass);

    $("atlasTitle").textContent = "Utility Atlas — " + mapLabel(S.map);
    $("atlasSubtitle").textContent = S.team + " · " + sideLabel(S.side) + " · " + srcLabel + " · " + fmtInt(atlas.stats.casts) + " casts in " + fmtInt(atlas.stats.rounds) + " ability-rounds";
    $("legendLow").textContent = "0";
    $("legendHigh").textContent = metricText(S.metric, scaleMax) + (S.metric === "dmg" ? " dmg/cast" : S.metric === "volume" ? " casts" : "");
    $("atlasNote").innerHTML = "Heat metric: <b>" + esc(METRIC_LABELS[S.metric]) + "</b>. Grid = " + N + " × " + N + " cells over the map bounds; cell = " + esc(cellRef(0)) + " format (column·row). " +
      "Cells show where the ability was <b>cast from</b> (cast origin), and the corner arrow shows the dominant aim sector — the landing point is not observed directly. " +
      "Hatched cells have fewer than " + MIN_N + " casts so rates are hidden." + (specific ? "" : " When aggregating all abilities, rates are cast-weighted across abilities and rounds are not additive.");

    drawAtlasSvg(atlas, scaleMax, specific);
    renderSpotlight(atlas, specific, meta);
    renderSetupTable(atlas, specific);
  }

  function drawAtlasSvg(atlas, scaleMax, specific) {
    const svg = $("atlasMap");
    const cs = 46, ox = 34, oy = 30, total = N * N;
    const parts = [];
    parts.push('<defs><pattern id="lowHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="6" height="6" fill="#162238"/><line x1="0" y1="0" x2="0" y2="6" stroke="#33496b" stroke-width="1.6"/></pattern></defs>');
    parts.push('<text x="' + ox + '" y="14" class="grid-title">' + esc(mapLabel(S.map).toUpperCase() + " · " + sideLabel(S.side).toUpperCase() + " · " + METRIC_LABELS[S.metric].toUpperCase() + " · " + N + "×" + N + " GRID") + "</text>");
    for (let col = 0; col < N; col += 3) parts.push('<text x="' + (ox + col * cs + cs / 2) + '" y="' + (oy + 12) + '" class="axis-label" text-anchor="middle" opacity=".0">.</text>');
    for (let col = 0; col < N; col += 3) parts.push('<text x="' + (ox + col * cs + cs / 2) + '" y="' + (oy - 6) + '" class="axis-label" text-anchor="middle">C' + (col + 1) + "</text>");
    for (let row = 0; row < N; row += 3) parts.push('<text x="' + (ox - 7) + '" y="' + (oy + row * cs + cs / 2 + 4) + '" class="axis-label" text-anchor="end">R' + (row + 1) + "</text>");

    for (let c = 0; c < total; c++) {
      const col = c % N, row = Math.floor(c / N);
      const x = ox + col * cs, y = oy + row * cs;
      const cell = atlas.cells.get(c);
      const selected = S.selectedCell === c;
      let fill = "#0d1829", label = "", title = "Cell " + cellRef(c) + ": no casts in this scope", dim = true, low = false;
      let sectorArrow = "";
      if (cell && cell.casts > 0) {
        const raw = metricValue(S.metric, cell);
        let topSector = null, topN = 0;
        for (const k of Object.keys(cell.sectors)) if (cell.sectors[k] > topN) { topN = cell.sectors[k]; topSector = Number(k); }
        if (raw == null && S.metric !== "volume") {
          fill = "url(#lowHatch)"; dim = true; low = true;
          label = fmtInt(cell.casts);
        } else {
          const v = raw == null ? 0 : raw;
          fill = heatColor(scaleMax > 0 ? v / scaleMax : 0);
          dim = false;
          label = S.metric === "volume" ? (cell.casts >= 1000 ? (cell.casts / 1000).toFixed(1) + "k" : String(cell.casts)) : metricText(S.metric, v);
        }
        title = "Cell " + cellRef(c) + " — " + fmtInt(cell.casts) + " casts";
        if (cell.casts >= MIN_N) {
          title += " · conv " + pctStr(cell.conv / cell.casts) + " · punished " + pctStr(cell.deaths / cell.casts) +
            " · win share " + pctStr(cell.wins / cell.casts) + " · " + Math.round(cell.dmg / cell.casts) + " dmg/cast";
        } else {
          title += " · low sample (rates hidden below " + MIN_N + " casts)";
        }
        title += topSector != null ? " · top aim " + SECTOR_LABELS[topSector] : "";
        if (specific && cell.casts >= MIN_N && topSector != null) {
          sectorArrow = '<text class="sector-arrow" x="' + (x + cs - 8) + '" y="' + (y + 14) + '">' + SECTOR_ARROWS[topSector] + "</text>";
        }
      }
      parts.push('<g data-cell="' + c + '" role="button" tabindex="0" aria-label="' + esc(title) + '">' +
        '<rect class="cell' + (selected ? " is-selected" : "") + '" x="' + x + '" y="' + y + '" width="' + cs + '" height="' + cs + '" rx="3" fill="' + fill + '"/>' +
        "<title>" + esc(title) + "</title>" +
        (label ? '<text class="cell-label' + (dim ? " dim" : "") + '" x="' + (x + cs / 2) + '" y="' + (y + cs / 2 + 4) + '">' + esc(label) + "</text>" : "") +
        sectorArrow + "</g>");
    }
    svg.innerHTML = parts.join("");
    svg.querySelectorAll("[data-cell]").forEach((g) => {
      const activate = () => {
        const c = Number(g.dataset.cell);
        S.selectedCell = (S.selectedCell === c) ? null : c;
        renderUtility();
      };
      g.addEventListener("click", activate);
      g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); activate(); } });
    });
  }

  function renderSpotlight(atlas, specific, meta) {
    const st = atlas.stats;
    const baselineRate = atlas.baseline[0] ? atlas.baseline[1] / atlas.baseline[0] : null;
    if (specific) {
      $("spotTitle").textContent = (meta.label || S.ability) + " spotlight";
      $("spotSub").textContent = agentLabel(meta.agent) + " · " + S.team + " · " + mapLabel(S.map) + " · " + sideLabel(S.side);
      const badge = $("spotClass");
      badge.textContent = meta["class"] || "utility";
      badge.className = "badge class-" + (meta["class"] || "utility");
      const winShare = ratio(st.wins, st.casts);
      const delta = baselineRate == null ? null : winShare - baselineRate;
      $("spotStats").innerHTML = [
        statBox(fmtInt(st.casts), "Casts"),
        statBox(fmtInt(st.rounds), "Rounds cast in"),
        statBox(st.casts ? pctStr(ratio(st.conv, st.casts)) : "–", "Kill conv. 6s", st.casts >= MIN_N ? "team kill after cast" : "low sample"),
        statBox(st.casts ? pctStr(ratio(st.deaths, st.casts)) : "–", "Caster punished", st.casts >= MIN_N ? "died within 6s" : "low sample"),
        statBox(st.casts ? pctStr(winShare) : "–", "Win share", delta == null ? "" : (delta >= 0 ? "+" : "") + (delta * 100).toFixed(1) + " pts vs " + pctStr(baselineRate)),
        statBox(st.casts ? String(Math.round(st.dmg / st.casts)) : "–", "Dmg / cast", fmtInt(st.dmg) + " total in 3s")
      ].join("");
      $("spotHint").innerHTML = "<b>Counter-drill (" + esc(meta["class"] || "utility") + "):</b> " + esc(COUNTER_HINTS[meta["class"]] || COUNTER_HINTS.utility) +
        "<br><span style='opacity:.75'>Sample gate: rates are only treated as signal when an ability has at least " + MIN_N + " casts. This is an observed association, not a causal effect.</span>";
    } else {
      $("spotTitle").textContent = "Ability mix spotlight";
      $("spotSub").textContent = S.team + " · " + mapLabel(S.map) + " · " + sideLabel(S.side) + (S.klass === "all" ? "" : " · class " + S.klass);
      const badge = $("spotClass");
      badge.textContent = S.klass === "all" ? "all classes" : S.klass;
      badge.className = "badge";
      const winShare = ratio(st.wins, st.casts);
      const delta = baselineRate == null ? null : winShare - baselineRate;
      $("spotStats").innerHTML = [
        statBox(fmtInt(st.casts), "Qualified casts"),
        statBox(fmtInt(atlas.abRows.length), "Abilities seen"),
        statBox(fmtInt(st.dmg), "Ability damage", "within 3s of cast"),
        statBox(st.casts ? pctStr(ratio(st.conv, st.casts)) : "–", "Kill conv. 6s"),
        statBox(st.casts ? pctStr(winShare) : "–", "Win share", delta == null ? "" : (delta >= 0 ? "+" : "") + (delta * 100).toFixed(1) + " pts vs " + pctStr(baselineRate)),
        statBox(baselineRate == null ? "–" : pctStr(baselineRate), "Team round baseline", atlas.baseline[0] ? atlas.baseline[1] + " / " + atlas.baseline[0] + " rounds won" : "no rounds")
      ].join("");
      $("spotHint").innerHTML = "<b>Pick an ability</b> to see its counter-drill and cast-origin arrow overlay, or click a row in the setup table below to select it. " +
        "Use the class filter to isolate smokes, flashes, mollies, traps, ultimates and more.";
    }
  }
  function statBox(v, k, d) { return '<div class="stat"><div class="stat-v">' + esc(v) + '</div><div class="stat-k">' + esc(k) + "</div>" + (d ? '<div class="stat-delta">' + esc(d) + "</div>" : "") + "</div>"; }

  function renderSetupTable(atlas, specific) {
    const body = $("setupBody"), head = $("setupHead");
    if (specific) {
      $("tableTitle").textContent = "Top cast setups — " + (abilityMeta(S.ability).label || S.ability);
      $("tableSub").textContent = S.team + " · " + mapLabel(S.map) + " · " + sideLabel(S.side) + " · " + fmtInt(atlas.stats.casts) + " casts";
      head.innerHTML = "<tr><th>Cell</th><th>Sector</th><th class='num'>Casts</th><th class='num'>Rounds</th><th class='num'>Conv %</th><th class='num'>Punish %</th><th class='num'>Win share</th><th class='num'>Dmg (3s)</th></tr>";
      const rows = (IDX.util.get(atlas.tms + "|" + S.ability) || []).slice().sort((a, b) => b[6] - a[6]).slice(0, 18);
      if (!rows.length) { body.innerHTML = '<tr><td colspan="8">No qualified casts for this ability in this slice.</td></tr>'; }
      else {
        body.innerHTML = rows.map((r) => {
          const casts = r[6], ok = casts >= MIN_N;
          const rate = (n) => ok ? pctStr(n / casts) : '<span class="tag-low">low n</span>';
          return '<tr class="selectable' + (S.selectedCell === r[4] ? " is-selected" : "") + '" data-cell="' + r[4] + '">' +
            "<td class='mono'>" + esc(cellRef(r[4])) + "</td><td class='mono'>" + SECTOR_LABELS[r[5]] + " " + SECTOR_ARROWS[r[5]] + "</td>" +
            "<td class='num'>" + fmtInt(casts) + "</td><td class='num'>" + fmtInt(r[7]) + "</td>" +
            "<td class='num'>" + rate(r[8]) + "</td><td class='num'>" + rate(r[10]) + "</td><td class='num'>" + rate(r[11]) + "</td><td class='num'>" + fmtInt(r[9]) + "</td></tr>";
        }).join("");
        body.querySelectorAll("tr[data-cell]").forEach((tr) => tr.addEventListener("click", () => { S.selectedCell = Number(tr.dataset.cell); renderUtility(); }));
      }
      $("setupNote").textContent = "Click a row to highlight its cell on the map. Sector = the direction the caster was facing (eight 45° bins). Rounds = distinct rounds with at least one cast in that cell+sector bucket; rounds are not additive across rows.";
    } else {
      $("tableTitle").textContent = "Ability summary" + (S.klass === "all" ? "" : " — " + S.klass);
      $("tableSub").textContent = S.team + " · " + mapLabel(S.map) + " · " + sideLabel(S.side) + " · " + fmtInt(atlas.abRows.length) + " abilities · click a row to inspect";
      head.innerHTML = "<tr><th>Ability</th><th>Agent</th><th>Class</th><th class='num'>Casts</th><th class='num'>Rounds</th><th class='num'>Conv %</th><th class='num'>Punish %</th><th class='num'>Win share</th><th class='num'>Dmg (3s)</th></tr>";
      const rows = atlas.abRows.slice().sort((a, b) => b[4] - a[4]).slice(0, 24);
      if (!rows.length) { body.innerHTML = '<tr><td colspan="9">No casts for this team, map, side and class filter.</td></tr>'; }
      else {
        body.innerHTML = rows.map((r) => {
          const m = abilityMeta(r[2]), casts = r[4], ok = casts >= MIN_N;
          const rate = (n) => ok ? pctStr(n / casts) : '<span class="tag-low">low n</span>';
          return '<tr class="selectable" data-ability="' + esc(r[2]) + '">' +
            "<td><b>" + esc(m.label) + "</b></td><td>" + esc(agentLabel(m.agent)) + "</td><td><span class='badge class-" + esc(m["class"]) + "'>" + esc(m["class"]) + "</span></td>" +
            "<td class='num'>" + fmtInt(casts) + "</td><td class='num'>" + fmtInt(r[5]) + "</td>" +
            "<td class='num'>" + rate(r[6]) + "</td><td class='num'>" + rate(r[8]) + "</td><td class='num'>" + rate(r[9]) + "</td><td class='num'>" + fmtInt(r[7]) + "</td></tr>";
        }).join("");
        body.querySelectorAll("tr[data-ability]").forEach((tr) => tr.addEventListener("click", () => {
          S.ability = tr.dataset.ability; S.selectedCell = null;
          populateUtilityControls();
          renderUtility();
        }));
      }
      $("setupNote").textContent = "Rates are cast-weighted across the selected abilities. Click an ability row to switch the map to that ability and reveal its cast-origin arrows and top setups.";
    }
  }

  // ================================================================== OPERATOR PROFILER
  function initOperatorControls() {
    const teams = teamsList();
    $("opTeamSelect").innerHTML = teams.map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>").join("");
    S.opTeam = teams.includes(S.opTeam) ? S.opTeam : teams[0];
    $("opTeamSelect").value = S.opTeam;
    populateOpControls();
  }
  function opTeamPlayers(team) { return IDX.opByTeam.get(team) || []; }

  function populateOpControls() {
    $("opTeamSelect").value = S.opTeam;
    const players = opTeamPlayers(S.opTeam);
    if (!players.length) {
      $("opPlayerSelect").innerHTML = '<option value="">No Operator purchases in scope</option>';
      S.opPlayer = null;
      populateOpMapSelect();
      return;
    }
    if (!S.opPlayer || !players.some((p) => p.pid === S.opPlayer)) S.opPlayer = players[0].pid;
    $("opPlayerSelect").innerHTML = players.map((p) => '<option value="' + esc(p.pid) + '"' + (p.pid === S.opPlayer ? " selected" : "") + ">" + esc(p.name) + " — " + p.op_kills + " K / " + p.op_rounds + " OP rounds</option>").join("");
    populateOpMapSelect();
  }
  function currentOpPlayer() { return opTeamPlayers(S.opTeam).find((p) => p.pid === S.opPlayer) || null; }

  function opMapsForPlayer(p) {
    if (!p) return [];
    const cells = IDX.opCells.get(p.pid + "|" + p.team) || [];
    const set = new Set(Object.keys(p.maps || {}));
    for (const c of cells) set.add(c[2]);
    return Array.from(set).sort();
  }
  function populateOpMapSelect() {
    const p = currentOpPlayer();
    const maps = opMapsForPlayer(p);
    if (!maps.length) { S.opMap = null; $("opMapSelect").innerHTML = '<option value="">No map</option>'; return; }
    if (!S.opMap || maps.indexOf(S.opMap) < 0) {
      let best = maps[0], bestK = -1;
      for (const m of maps) { const v = (p.maps && p.maps[m]) || [0, 0, 0]; if (v[1] > bestK) { bestK = v[1]; best = m; } }
      S.opMap = best;
    }
    $("opMapSelect").innerHTML = maps.map((m) => '<option value="' + esc(m) + '"' + (m === S.opMap ? " selected" : "") + ">" + esc(mapLabel(m)) + "</option>").join("");
  }

  function medianDist(hist) {
    const total = (hist || []).reduce((a, b) => a + b, 0);
    if (!total) return null;
    let acc = 0;
    for (let i = 0; i < hist.length; i++) { acc += hist[i]; if (acc >= total / 2) return i * 10 + 5; }
    return null;
  }

  function renderOperator() {
    const team = S.opTeam;
    const players = opTeamPlayers(team);
    const teamInfo = DATA.teams.find((t) => t.name === team);
    const teamRoundsTotal = teamInfo ? teamInfo.rounds : 0;
    const opRounds = players.reduce((a, p) => a + p.op_rounds, 0);
    const kills = players.reduce((a, p) => a + p.op_kills, 0);
    const deaths = players.reduce((a, p) => a + p.op_deaths, 0);
    $("opTeamSummary").innerHTML =
      "<span><b>" + fmtInt(opRounds) + "</b> OP player-rounds</span>" +
      "<span><b>" + pctStr(ratio(opRounds, teamRoundsTotal), 1) + "</b> of team rounds</span>" +
      "<span><b>" + fmtInt(kills) + "</b> kills</span>" +
      "<span><b>" + fmtInt(deaths) + "</b> deaths</span>" +
      "<span><b>" + (deaths ? (kills / deaths).toFixed(2) : (kills ? "∞" : "0.00")) + "</b> K/D</span>";
    $("opLedgerSub").textContent = team + " · " + players.length + " player" + (players.length === 1 ? "" : "s") + " bought the Operator · " + fmtInt(opRounds) + " operator-rounds in scope";

    const tbody = $("opTableBody");
    if (!players.length) {
      tbody.innerHTML = '<tr><td colspan="8">No Operator purchases were recorded for ' + esc(team) + " in this scope.</td></tr>";
    } else {
      tbody.innerHTML = players.map((p) => {
        const kd = p.op_deaths ? (p.op_kills / p.op_deaths).toFixed(2) : (p.op_kills ? "∞" : "0.00");
        const agents = Object.entries(p.agents || {}).sort((a, b) => b[1] - a[1]).map(([a, n]) => agentLabel(a) + " ×" + n).join(", ");
        return '<tr class="selectable' + (p.pid === S.opPlayer ? " is-selected" : "") + '" data-pid="' + esc(p.pid) + '">' +
          "<td><b>" + esc(p.name) + "</b></td><td>" + esc(agents) + "</td>" +
          "<td class='num'>" + fmtInt(p.op_rounds) + "</td><td class='num'>" + pctStr(ratio(p.op_rounds, p.rounds_played), 1) + "</td>" +
          "<td class='num'>" + fmtInt(p.op_kills) + "</td><td class='num'>" + fmtInt(p.op_deaths) + "</td>" +
          "<td class='num'>" + kd + "</td><td class='num'>" + ratio(p.op_kills, p.op_rounds).toFixed(2) + "</td></tr>";
      }).join("");
      tbody.querySelectorAll("tr[data-pid]").forEach((tr) => tr.addEventListener("click", () => {
        S.opPlayer = tr.dataset.pid; S.opMap = null;
        $("opPlayerSelect").value = S.opPlayer;
        populateOpMapSelect();
        renderOperator();
      }));
    }
    renderOperatorDetail();
    renderOpHeat();
  }

  function renderOperatorDetail() {
    const p = currentOpPlayer();
    if (!p) {
      $("opTitle").textContent = "Operator profile";
      $("opSub").textContent = "No Operator data for this team in the current scope.";
      $("opBadge").textContent = "Operator";
      $("opStats").innerHTML = statBox("–", "OP rounds");
      $("opHint").innerHTML = "Operator profiling only uses buy-phase inventory snapshots. Pick another team or widen the pipeline scope (for example <code>--scope cloud9</code> includes low-rate VCT Americas 2025 series for the Operator ledger).";
      $("opHistogram").innerHTML = '<p class="note" style="margin-top:0">No kill distance samples.</p>';
      $("opSideBody").innerHTML = '<tr><td colspan="5">–</td></tr>';
      $("opMapBody").innerHTML = '<tr><td colspan="5">–</td></tr>';
      return;
    }
    const kd = p.op_deaths ? (p.op_kills / p.op_deaths).toFixed(2) : (p.op_kills ? "∞" : "0.00");
    const agents = Object.entries(p.agents || {}).sort((a, b) => b[1] - a[1]);
    const med = medianDist(p.dist_hist);
    const histTotal = (p.dist_hist || []).reduce((a, b) => a + b, 0);
    const longKills = (p.dist_hist || []).slice(3).reduce((a, b) => a + b, 0); // >=30 m
    const closeKills = (p.dist_hist || []).slice(0, 2).reduce((a, b) => a + b, 0); // <20 m

    $("opTitle").textContent = p.name + " — Operator profile";
    $("opSub").textContent = p.team + " · " + agents.map(([a, n]) => agentLabel(a) + " ×" + n + " OP rounds").join(", ");
    $("opBadge").textContent = "Operator";
    $("opStats").innerHTML = [
      statBox(fmtInt(p.op_rounds), "OP rounds", pctStr(ratio(p.op_rounds, p.rounds_played), 1) + " of " + fmtInt(p.rounds_played) + " played"),
      statBox(fmtInt(p.op_kills), "Operator kills"),
      statBox(fmtInt(p.op_deaths), "Operator deaths"),
      statBox(kd, "K/D"),
      statBox(ratio(p.op_kills, p.op_rounds).toFixed(2), "Kills / OP round"),
      statBox(med == null ? "–" : "~" + med + " m", "Median kill distance", histTotal ? pctStr(ratio(longKills, histTotal)) + " of kills ≥ 30 m" : "")
    ].join("");

    // deterministic insight
    let tip = "";
    if (histTotal >= MIN_N) {
      if (longKills / histTotal >= 0.55) tip = "Long-range Operator profile: " + pctStr(longKills / histTotal) + " of kills come from 30 m or further. Contest those sightlines with smokes/flashes or avoid dry long peeks; force the Operator to reposition with utility first.";
      else if (closeKills / histTotal >= 0.5) tip = "Close-range Operator profile: " + pctStr(closeKills / histTotal) + " of kills are inside 20 m. Clear tight angles with utility and trade immediately rather than winning a slow aim duel.";
      else tip = "Mixed-range Operator profile: kills are spread across distance bands (median ~" + med + " m). Deny the first free long angle, then clear the tight follow-up with utility.";
    } else {
      tip = "Kill-distance sample is below " + MIN_N + " kills, so treat the distance profile as a lead only.";
    }
    const atk = p.side.attacker || [0, 0, 0], def = p.side.defender || [0, 0, 0];
    const atkKd = atk[2] ? (atk[1] / atk[2]).toFixed(2) : (atk[1] ? "∞" : "–");
    const defKd = def[2] ? (def[1] / def[2]).toFixed(2) : (def[1] ? "∞" : "–");
    tip += " <br><b>Side split:</b> attack " + atk[1] + " K / " + atk[2] + " D (KD " + atkKd + ") in " + atk[0] + " OP rounds; defense " + def[1] + " K / " + def[2] + " D (KD " + defKd + ") in " + def[0] + " OP rounds.";
    $("opHint").innerHTML = tip;

    // histogram
    const hist = p.dist_hist || [];
    const maxHist = Math.max(1, ...hist);
    $("opHistogram").innerHTML = hist.map((n, i) => {
      const lo = i * 10, hi = lo + 10;
      return '<div class="hist-row"><span>' + lo + "–" + hi + ' m</span><div class="hist-track"><div class="hist-fill" style="width:' + (n / maxHist * 100).toFixed(1) + '%"></div></div><span class="hist-n">' + n + "</span></div>";
    }).join("");

    // side & map splits
    const sideOrder = ["attacker", "defender"];
    $("opSideBody").innerHTML = sideOrder.map((s) => {
      const v = p.side[s] || [0, 0, 0];
      const k = v[2] ? (v[1] / v[2]).toFixed(2) : (v[1] ? "∞" : "0.00");
      return "<tr><td>" + sideLabel(s === "attacker" ? 0 : 1) + "</td><td class='num'>" + v[0] + "</td><td class='num'>" + v[1] + "</td><td class='num'>" + v[2] + "</td><td class='num'>" + k + "</td></tr>";
    }).join("");
    const mapRows = Object.entries(p.maps || {}).sort((a, b) => b[1][0] - a[1][0]);
    $("opMapBody").innerHTML = mapRows.length ? mapRows.map(([m, v]) => {
      const k = v[2] ? (v[1] / v[2]).toFixed(2) : (v[1] ? "∞" : "0.00");
      return "<tr><td>" + esc(mapLabel(m)) + "</td><td class='num'>" + v[0] + "</td><td class='num'>" + v[1] + "</td><td class='num'>" + v[2] + "</td><td class='num'>" + k + "</td></tr>";
    }).join("") : '<tr><td colspan="5">–</td></tr>';
  }

  function renderOpHeat() {
    const p = currentOpPlayer();
    const svg = $("opMap");
    if (!p || !S.opMap) {
      $("opHeatTitle").textContent = "Operator kill & death cells";
      $("opHeatSub").textContent = "No Operator map to display.";
      svg.innerHTML = "";
      return;
    }
    const rows = (IDX.opCells.get(p.pid + "|" + p.team) || []).filter((r) => r[2] === S.opMap);
    const cells = new Map();
    let totK = 0, totD = 0;
    for (const r of rows) {
      let c = cells.get(r[3]); if (!c) { c = { k: 0, d: 0 }; cells.set(r[3], c); }
      if (r[4] === "kill") { c.k += r[5]; totK += r[5]; } else { c.d += r[5]; totD += r[5]; }
    }
    $("opHeatTitle").textContent = p.name + " — Operator kill / death cells · " + mapLabel(S.opMap);
    $("opHeatSub").textContent = totK + " kills at victim position (K) and " + totD + " deaths of the Operator holder (D) plotted on this map · scope total " + p.op_kills + " K / " + p.op_deaths + " D";
    const maxTot = Math.max(1, ...Array.from(cells.values()).map((c) => c.k + c.d));
    const cs = 46, ox = 34, oy = 30, total = N * N, parts = [];
    parts.push('<text x="' + ox + '" y="14" class="grid-title">' + esc(mapLabel(S.opMap).toUpperCase() + " · OPERATOR KILLS (CYAN) vs DEATHS (ROSE) · " + N + "×" + N + " GRID") + "</text>");
    for (let col = 0; col < N; col += 3) parts.push('<text x="' + (ox + col * cs + cs / 2) + '" y="' + (oy - 6) + '" class="axis-label" text-anchor="middle">C' + (col + 1) + "</text>");
    for (let row = 0; row < N; row += 3) parts.push('<text x="' + (ox - 7) + '" y="' + (oy + row * cs + cs / 2 + 4) + '" class="axis-label" text-anchor="end">R' + (row + 1) + "</text>");
    for (let c = 0; c < total; c++) {
      const col = c % N, row = Math.floor(c / N), x = ox + col * cs, y = oy + row * cs;
      const cell = cells.get(c);
      let fill = "#0d1829", label = "", title = "Cell " + cellRef(c) + ": no Operator kills or deaths on this map", dim = true;
      if (cell) {
        const tot = cell.k + cell.d;
        const shareK = tot ? cell.k / tot : 0.5;
        const target = [Math.round(251 + (34 - 251) * shareK), Math.round(113 + (211 - 113) * shareK), Math.round(133 + (238 - 133) * shareK)];
        const intensity = 0.3 + 0.7 * (tot / maxTot);
        fill = mixColor(bgRgb, target, intensity);
        label = cell.k + "/" + cell.d; dim = false;
        title = "Cell " + cellRef(c) + " — Operator kills: " + cell.k + " · Operator deaths: " + cell.d;
      }
      if (c === S.selectedCell) { /* operator map selection not shared with atlas */ }
      parts.push('<g><rect class="cell" x="' + x + '" y="' + y + '" width="' + cs + '" height="' + cs + '" rx="3" fill="' + fill + '"/><title>' + esc(title) + "</title>" +
        (label ? '<text class="cell-label' + (dim ? " dim" : "") + '" x="' + (x + cs / 2) + '" y="' + (y + cs / 2 + 4) + '">' + esc(label) + "</text>" : "") + "</g>");
    }
    svg.innerHTML = parts.join("");
  }

  // ================================================================== COMP LEDGER
  function initCompsControls() {
    const teams = teamsList();
    $("compTeamSelect").innerHTML = teams.map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>").join("");
    S.compTeam = teams.includes(S.compTeam) ? S.compTeam : teams[0];
    populateCompsControls();
  }
  function populateCompsControls() {
    $("compTeamSelect").value = S.compTeam;
    const opts = [{ value: "all", label: "All maps" }].concat(mapsForTeam(S.compTeam).map((m) => ({ value: m, label: mapLabel(m) })));
    if (S.compMap !== "all" && !opts.some((o) => o.value === S.compMap)) S.compMap = "all";
    $("compMapSelect").innerHTML = opts.map((o) => '<option value="' + esc(o.value) + '"' + (o.value === S.compMap ? " selected" : "") + ">" + esc(o.label) + "</option>").join("");
  }
  function renderComps() {
    const team = S.compTeam;
    $("compBaseSub").textContent = team + " round-win baseline by map and side";
    const baseRows = DATA.team_rounds.filter((r) => r[0] === team && (S.compMap === "all" || r[1] === S.compMap))
      .slice().sort((a, b) => a[1].localeCompare(b[1]) || a[2] - b[2]);
    const baseBody = $("compBaselineBody");
    if (!baseRows.length) baseBody.innerHTML = '<tr><td colspan="5">No rounds recorded.</td></tr>';
    else baseBody.innerHTML = baseRows.map((r) => {
      const rate = ratio(r[4], r[3]);
      return "<tr><td>" + esc(mapLabel(r[1])) + "</td><td>" + sideLabel(r[2]) + "</td><td class='num'>" + fmtInt(r[3]) + "</td><td class='num'>" + fmtInt(r[4]) + "</td>" +
        "<td><span class='mono'>" + pctStr(rate, 1) + "</span><div class='rate-bar'><span style='width:" + (clamp(rate, 0, 1) * 100).toFixed(1) + "%'></span></div></td></tr>";
    }).join("");

    let rows = (IDX.compsTeam.get(team) || []).filter((r) => S.compMap === "all" || r[1] === S.compMap).slice().sort((a, b) => b[4] - a[4] || a[1].localeCompare(b[1]));
    rows = rows.slice(0, 60);
    $("compTitle").textContent = "Composition performance — " + team;
    $("compSub").textContent = (S.compMap === "all" ? "All maps" : mapLabel(S.compMap)) + " · " + rows.length + " composition rows shown" + (rows.length >= 60 ? " (top 60 by rounds)" : "");
    const body = $("compBody");
    if (!rows.length) { body.innerHTML = '<tr><td colspan="6">No compositions recorded for this slice.</td></tr>'; return; }
    body.innerHTML = rows.map((r) => {
      const rate = ratio(r[5], r[4]);
      const agents = r[3].split("|").map((a) => agentLabel(a)).join(" · ");
      return "<tr><td>" + sideLabel(r[2]) + "</td><td><div class='comp-agents'>" + esc(agents) + "</div></td>" +
        "<td class='num'>" + fmtInt(r[4]) + "</td><td class='num'>" + fmtInt(r[5]) + "</td>" +
        "<td><span class='mono'>" + pctStr(rate, 1) + "</span><div class='rate-bar'><span style='width:" + (clamp(rate, 0, 1) * 100).toFixed(1) + "%'></span></div></td>" +
        "<td>" + (r[4] < 8 ? '<span class="tag-low">low n</span>' : '<span class="tag-ok">n=' + r[4] + "</span>") + "</td></tr>";
    }).join("");
    if (S.compMap === "all") $("compSub").textContent += " · open a single map for cleaner comparisons";
  }

  // ================================================================== SCOUTING BRIEF
  function initBriefControls() {
    const teams = teamsList();
    $("briefTeamSelect").innerHTML = teams.map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>").join("");
    S.briefTeam = teams.includes(S.briefTeam) ? S.briefTeam : teams[0];
    populateBriefControls();
  }
  function populateBriefControls() {
    $("briefTeamSelect").value = S.briefTeam;
    const maps = mapsForTeam(S.briefTeam);
    if (maps.indexOf(S.briefMap) < 0) S.briefMap = topMapForTeam(S.briefTeam);
    $("briefMapSelect").innerHTML = maps.map((m) => '<option value="' + esc(m) + '"' + (m === S.briefMap ? " selected" : "") + ">" + esc(mapLabel(m)) + "</option>").join("");
  }
  function briefFacts(team, map) {
    const sides = [0, 1].map((side) => {
      const tr = teamRounds(team, map, side);
      const abRows = (IDX.ability.get(team + "|" + map + "|" + side) || []).slice().sort((a, b) => b[4] - a[4]);
      const threats = abRows.filter((r) => r[4] >= MIN_N).slice(0, 2).map((r) => {
        const ab = r[2], m = abilityMeta(ab);
        let topCell = null, topSector = null, topCasts = 0;
        for (const u of IDX.util.get(team + "|" + map + "|" + side + "|" + ab) || []) {
          if (u[6] > topCasts) { topCasts = u[6]; topCell = u[4]; topSector = u[5]; }
        }
        return { ab, meta: m, casts: r[4], rounds: r[5], conv: r[6], dmg: r[7], deaths: r[8], wins: r[9], topCell, topSector, topCasts };
      });
      return { side, rounds: tr[0], wins: tr[1], threats, abilityCount: abRows.length };
    });
    const ops = (IDX.opByTeam.get(team) || []).filter((p) => p.op_rounds >= MIN_OP).slice(0, 2);
    const comps = (IDX.compsTeam.get(team) || []).filter((r) => r[1] === map).slice().sort((a, b) => b[4] - a[4]);
    const compBySide = [0, 1].map((side) => comps.filter((r) => r[2] === side).slice(0, 2));
    return {
      team, map, sides, ops, compBySide,
      totalRounds: sides[0].rounds + sides[1].rounds, totalWins: sides[0].wins + sides[1].wins
    };
  }

  function threatLineHtml(t) {
    const c = t.meta["class"] || "utility";
    return '<div class="brief-box"><h3>' + esc(agentLabel(t.meta.agent) + " — " + t.meta.label) + ' <span class="badge class-' + esc(c) + '">' + esc(c) + "</span></h3>" +
      "<p><code>" + fmtInt(t.casts) + " casts</code> across <code>" + fmtInt(t.rounds) + "</code> rounds · kill conversion <b>" + pctStr(t.conv / t.casts) +
      "</b> · caster punished <b>" + pctStr(t.deaths / t.casts) + "</b> · win share <b>" + pctStr(t.wins / t.casts) + "</b> · <code>" + Math.round(t.dmg / t.casts) + " dmg/cast</code></p>" +
      "<p>Most frequent cast origin: <code>" + esc(t.topCell == null ? "–" : cellRef(t.topCell)) + (t.topSector == null ? "" : " · " + SECTOR_LABELS[t.topSector] + " " + SECTOR_ARROWS[t.topSector]) + "</code> (" + fmtInt(t.topCasts) + " casts).</p>" +
      '<p class="counter"><b>Counter-drill:</b> ' + esc(COUNTER_HINTS[c] || COUNTER_HINTS.utility) + "</p></div>";
  }

  function renderBrief() {
    if (!S.briefTeam || !S.briefMap) {
      $("briefOut").innerHTML = '<p class="note" style="margin-top:0">Select a team and map.</p>';
      lastBriefMd = "";
      return;
    }
    const f = briefFacts(S.briefTeam, S.briefMap);
    const meta = DATA.meta;
    const html = [];
    const md = [];
    html.push("<h1>Scouting brief — " + esc(f.team + " on " + mapLabel(f.map)) + "</h1>");
    md.push("# Scouting brief — " + f.team + " on " + mapLabel(f.map));
    const stamp = "Aggregate scope: " + (meta.scope ? meta.scope.label : "") + " · " + (meta.counts.series || 0) + " series · " + (meta.counts.rounds || 0) + " rounds in dataset · built " + meta.generated_at_utc + " UTC";
    html.push('<p class="meta-line">' + esc(stamp) + "</p>");
    md.push("_" + stamp + "_");

    html.push('<h2>Round baseline on ' + esc(mapLabel(f.map)) + "</h2>");
    md.push("\n## Round baseline on " + mapLabel(f.map));
    const baseBoxes = f.sides.map((s) => {
      const rate = s.rounds ? s.wins / s.rounds : null;
      return '<div class="brief-box"><h3>' + sideLabel(s.side) + "</h3><p><b>" + s.wins + " – " + (s.rounds - s.wins) + "</b> · " + (rate == null ? "no rounds" : pctStr(rate, 1) + " round win rate") + " · sample " + s.rounds + " rounds</p></div>";
    }).join("");
    html.push('<div class="brief-grid">' + baseBoxes + "</div>");
    f.sides.forEach((s) => md.push("- " + sideLabel(s.side) + ": " + s.wins + "-" + (s.rounds - s.wins) + (s.rounds ? " (" + pctStr(s.wins / s.rounds, 1) + ")" : "") + ", " + s.rounds + " rounds"));

    html.push("<h2>Utility threats to respect</h2>");
    md.push("\n## Utility threats to respect");
    f.sides.forEach((s) => {
      html.push("<h3>" + sideLabel(s.side) + " — top setups (gate: ≥ " + MIN_N + " casts)</h3>");
      md.push("\n### " + sideLabel(s.side) + " (gate: >= " + MIN_N + " casts)");
      if (!s.threats.length) {
        html.push('<p class="note">No ability on this side cleared the ' + MIN_N + '-cast gate in the current scope.</p>');
        md.push("_No ability on this side cleared the " + MIN_N + "-cast gate._");
      } else {
        html.push('<div class="brief-grid">' + s.threats.map(threatLineHtml).join("") + "</div>");
        s.threats.forEach((t) => {
          md.push("- **" + agentLabel(t.meta.agent) + " — " + t.meta.label + "** (" + (t.meta["class"] || "utility") + "): " + t.casts + " casts in " + t.rounds +
            " rounds, conv " + pctStr(t.conv / t.casts) + ", punished " + pctStr(t.deaths / t.casts) + ", win share " + pctStr(t.wins / t.casts) +
            "; top origin " + (t.topCell == null ? "-" : cellRef(t.topCell)) + (t.topSector == null ? "" : " " + SECTOR_LABELS[t.topSector]) +
            ". Counter: " + (COUNTER_HINTS[t.meta["class"]] || COUNTER_HINTS.utility));
        });
      }
    });

    html.push("<h2>Operator report</h2>");
    md.push("\n## Operator report");
    if (!f.ops.length) {
      html.push('<p class="note">No player on this team reached the ' + MIN_OP + '-round Operator gate in the current scope.</p>');
      md.push("_No player on this team reached the " + MIN_OP + "-round Operator gate._");
    } else {
      f.ops.forEach((p) => {
        const med = medianDist(p.dist_hist);
        const histTotal = (p.dist_hist || []).reduce((a, b) => a + b, 0);
        const longK = (p.dist_hist || []).slice(3).reduce((a, b) => a + b, 0);
        const kd = p.op_deaths ? (p.op_kills / p.op_deaths).toFixed(2) : (p.op_kills ? "∞" : "0.00");
        const atk = p.side.attacker || [0, 0, 0], def = p.side.defender || [0, 0, 0];
        const mapRows = Object.entries(p.maps || {}).sort((a, b) => b[1][1] - a[1][1]);
        const bestMap = mapRows.length ? mapRows[0] : null;
        const agents = Object.entries(p.agents || {}).sort((a, b) => b[1] - a[1]).map(([a, n]) => agentLabel(a) + " x" + n).join(", ");
        const text = p.name + " (" + agents + "): " + p.op_rounds + " OP rounds (" + pctStr(ratio(p.op_rounds, p.rounds_played), 1) + " of rounds played), " +
          p.op_kills + " K / " + p.op_deaths + " D (K/D " + kd + "), median kill distance " + (med == null ? "–" : "~" + med + " m") +
          (histTotal ? " (" + pctStr(longK / histTotal) + " of kills ≥ 30 m)" : "") +
          "; attack " + atk[1] + "K/" + atk[2] + "D in " + atk[0] + " OP rounds, defense " + def[1] + "K/" + def[2] + "D in " + def[0] + " OP rounds" +
          (bestMap ? "; top kill map " + mapLabel(bestMap[0]) + " (" + bestMap[1][1] + " K)" : "") + ".";
        html.push('<div class="brief-box"><h3>' + esc(p.name) + " — Operator</h3><p>" + esc(text) + "</p>" +
          '<p class="counter"><b>Counter-drill:</b> ' + esc(med != null && histTotal >= MIN_N && med >= 25 ? "Long-range Operator: deny the 30 m+ sightlines with smokes/flashes before dry peeking; clear with a teammate." : "Clear tight Operator angles with utility and trade immediately; do not give a free first peek.") + "</p></div>");
        md.push("- " + text + " Counter: deny first free peek, clear with utility + trade.");
      });
    }

    html.push("<h2>Composition tendencies</h2>");
    md.push("\n## Composition tendencies");
    f.compBySide.forEach((rows, side) => {
      if (!rows.length) return;
      html.push("<h3>" + sideLabel(side) + "</h3><ul>");
      md.push("- " + sideLabel(side) + ":");
      rows.forEach((r) => {
        const agents = r[3].split("|").map(agentLabel).join(" · ");
        const rate = pctStr(ratio(r[5], r[4]), 1);
        const low = r[4] < 8 ? " [low n]" : "";
        html.push("<li><b>" + rate + "</b> (" + r[5] + "/" + r[4] + " rounds" + low + ") — " + esc(agents) + "</li>");
        md.push("  - " + rate + " (" + r[5] + "/" + r[4] + " rounds" + low + "): " + agents);
      });
      html.push("</ul>");
    });

    html.push("<h2>How to read this brief</h2><ul>" +
      "<li>Cells are <b>cast origins</b> on a " + N + "×" + N + " grid, not landing points — use them to predict where utility is thrown from and which lane the caster is facing.</li>" +
      "<li>Rates are only shown above the " + MIN_N + "-cast gate (Operator " + MIN_OP + "-round gate). Small samples are leads, not conclusions.</li>" +
      "<li>Conversion / punish / win share are observed associations within 6 s windows, not causal attributions.</li>" +
      "<li>Operator kills use kill events whose weapon delta is <code>operator</code>; OP rounds use buy-phase inventory snapshots.</li></ul>");
    md.push("\n## How to read this brief\n- Cast origins, not landing points. Rates gated at n >= " + MIN_N + " casts (" + MIN_OP + " OP rounds).\n- Associations, not causal effects.\n- Operator rounds from buy-phase snapshots; kills from weaponKills=operator.");

    $("briefOut").innerHTML = html.join("");
    lastBriefMd = md.join("\n");
  }

  async function copyText(txt) {
    try { await navigator.clipboard.writeText(txt); return true; } catch (e) { /* fallback below */ }
    try {
      const ta = document.createElement("textarea");
      ta.value = txt; ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      const ok = document.execCommand("copy"); ta.remove(); return ok;
    } catch (e) { return false; }
  }

  // ================================================================== METHOD
  function renderMethod() {
    const meta = DATA.meta;
    const defs = [
      ["Cast-origin grid", "Each qualified ability cast (in_grid, quality = ok, 5 Hz interpolation) is mapped to a " + N + "×" + N + " cell over the map bounds using its interpolated position. The grid shows where utility is released, not where it lands."],
      ["Aim sector", "The caster's facing vector at the cast frame is binned into eight 45° sectors (E, NE, N, NW, W, SW, S, SE). The cell corner arrow is the dominant sector for that cell."],
      ["Kill conversion (6 s)", "Share of casts after which the caster's team recorded at least one kill within " + meta.windows.kill_s + " s. Binary per cast; multiple kills count once."],
      ["Caster punished (6 s)", "Share of casts after which the caster died within " + meta.windows.death_s + " s — a proxy for over-extending or being traded."],
      ["Ability damage (3 s)", "Sum of damage the caster dealt with the same ability source within " + meta.windows.damage_s + " s of the cast (damage events matched on ability source name)."],
      ["Win share", "Share of casts that happened in a round the caster's team won. Team round baseline = team's wins / rounds on that map and side."],
      ["Operator rounds", "Round snapshots at the end of freeze time whose inventory contains the Operator, resolved against the active game only."],
      ["Operator kill & distance", "Kills whose weapon delta is operator. Distance = killer-to-victim position at the kill event, in 10 m histogram bins (median reported as bin midpoint)."],
      ["Sample gates", "Utility rates are hidden below " + meta.thresholds.min_setup_n + " casts per cell/ability; Operator cards require at least " + meta.thresholds.min_operator_rounds + " OP rounds."],
      ["Low-rate exclusion", "Series flagged 1 Hz (or detected from frame gaps > 600 ms) are excluded from the atlas and kept only for round/Operator ledgers."]
    ];
    $("methodDefs").innerHTML = defs.map((d) => '<div class="def"><b>' + esc(d[0]) + "</b><span>" + esc(d[1]) + "</span></div>").join("");

    const labels = {
      utility_rollup_matches_ability: "Cell buckets roll up to ability totals",
      unknown_abilities: "All ability ids mapped to an agent/class",
      comps_rounds_match_team_rounds: "Composition rounds match team-round ledger",
      operator_kill_cells_le_total: "Operator kill cells do not exceed kill total",
      operator_death_cells_le_total: "Operator death cells do not exceed death total",
      map_bounds_consistent: "Map bounds consistent across games",
      atlas_series_have_casts: "Atlas series contain qualified casts"
    };
    $("qaBody").innerHTML = Object.entries(meta.qa || {}).map(([k, v]) => {
      const detail = Array.isArray(v.detail) ? (v.detail.length > 8 ? v.detail.length + " items" : JSON.stringify(v.detail)) : String(v.detail);
      return "<tr><td>" + esc(labels[k] || k) + "</td><td>" + (v.ok ? '<span class="tag-ok">OK</span>' : '<span class="tag-low">FAIL</span>') + '</td><td class="mono">' + esc(detail) + "</td></tr>";
    }).join("");
    $("qaNote").textContent = "These structural checks run inside the pipeline at merge time (qa_all_ok = " + meta.qa_all_ok + "). They verify internal arithmetic consistency of the aggregate bundle only; they are not an external audit or a formal acceptance verdict.";

    $("coverageSub").textContent = (meta.scope ? meta.scope.label : "") + " · " + meta.counts.series + " series · " + meta.counts.games + " games · " + meta.counts.rounds + " rounds";
    $("eventsBody").innerHTML = (meta.events || []).map((e) =>
      "<tr><td>" + esc(e.event) + "</td><td class='num'>" + fmtInt(e.series) + "</td><td class='num'>" + fmtInt(e.games) + "</td><td class='num'>" + fmtInt(e.rounds) + "</td><td class='num'>" + fmtInt(e.atlas_series) + "</td></tr>"
    ).join("");

    $("licenseNote").textContent = meta.license_note || "";
    $("methodNotes").innerHTML = [
      "Built for the Cloud9 x JetBrains: Sky's The Limit Hackathon 2026, Category 1 (VAL/GC). Not affiliated with or endorsed by Riot Games, Cloud9, JetBrains or GRID.",
      "Grid cell coordinates are internal indices (column·row) — they are not Riot callout names.",
      "Rounds from abandoned or restarted games (absent from the final series state) are dropped before aggregation; the count is recorded per series in 08_AuditReceipts/series_audit.json.",
      "Excluded low-rate events in this build: " + (meta.excluded_low_rate_events && meta.excluded_low_rate_events.length ? meta.excluded_low_rate_events.join(", ") : "none") + ".",
      "No raw GRID events, frame data or per-event positions are stored in this bundle; only aggregate counts and rates.",
      "Schema version " + meta.schema_version + " · pipeline " + meta.project + " v" + meta.version + " · built " + meta.generated_at_utc + " UTC."
    ].map((x) => "<li>" + esc(x) + "</li>").join("");
  }

  document.addEventListener("DOMContentLoaded", boot);
})();
