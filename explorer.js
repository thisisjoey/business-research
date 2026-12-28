// Company explorer: the filterable list behind All companies, Y Combinator and each fund.
// data/directory.json holds companies as rows, plus who funded them:
//   [name, website, profile, yc logo, description, founded, [sectors], country, [[standing, source]], website check,
//    then for YC only: batch, team size, hiring, [tags], top company]
//   funds: { investorId: [[company index], [year], [stage], [link source]] }
//     year 0 is unknown. Stage 0 and up is the stage when it invested, -1 is unknown, and
//     -2 and down is a stage the fund only lists for the company today: -(stage) - 2.
//   rest: [[company index], [year], [stage], [link source], [investor names]], rounds the investors above don't cover
//   more: { companyIndex: [Indian city, website was matched by name] }
const YC = "ycombinator.com";

const loadCompanies = () => load("directory").then(d => d.items ? d : Promise.all([d, load("funds")]).then(([d, funds]) => {
  const at = (list, i) => i >= 0 ? list[i] : "";
  const items = d.companies.map((r, i) => ({
    i, name: r[0], url: r[1], profile: r[2], logo: r[3] && YC_LOGO + r[3], about: r[4], founded: r[5],
    sector: r[6].map(s => d.sectors[s]), country: at(d.countries, r[7]), site: r[9],
    standing: r[8].map(x => d.standings[x[0]][0]), why: r[8].map(x => d.sources[x[1]]),
    city: d.more[i]?.[0] || "", guessed: !!d.more[i]?.[1],
    batch: r.length > 10 ? d.batches[r[10]] : "", team: r[11] || 0, hiring: !!r[12],
    tag: (r[13] || []).map(t => d.tags[t]), top: !!r[14], rounds: [], find: "",
  }));
  for (const f of funds) {
    const [ids, years, stages, from] = d.funds[f.id] || [[], [], [], []];
    ids.forEach((c, n) => items[c].rounds.push({ id: f.id, fund: f.name, kind: f.kind, year: years[n], entry: stages[n] >= 0,
      stage: at(d.stages, stages[n] < -1 ? -stages[n] - 2 : stages[n]), from: d.linkSources[from[n]] }));
  }
  for (const c of items) c.backers = c.rounds.length;
  d.rest[0].forEach((c, n) => items[c].rounds.push({ id: "", fund: "", names: d.rest[4][n], year: d.rest[1][n], entry: true,
    stage: at(d.stages, d.rest[2][n]), from: d.linkSources[d.rest[3][n]] }));
  for (const c of items) {
    c.first = c.rounds.reduce((y, r) => r.year && (!y || r.year < y) ? r.year : y, 0);
    c.last = c.rounds.reduce((y, r) => Math.max(y, r.year), 0);
    c.find = `${c.name} ${host(c.url)}`.toLowerCase();
    c.words = `${c.find} ${c.about} ${c.sector.join(" ")} ${c.tag.join(" ")} ${c.country} ${c.city}`.toLowerCase();
  }
  return Object.assign(d, { items, fundList: funds });
}));

// Pick lists. `all` adds a "match every one" switch, `none` offers companies with nothing on record.
const NONE = "No data";
const PICKS = {
  standing: { label: "Current standing", get: c => c.standing, all: true, order: d => d.standings.map(s => s[0]) },
  sector: { label: "Sector", get: c => c.sector, all: true, none: true },
  stage: { label: "Stage or series", get: c => c.rounds.map(r => r.stage), order: () => STAGE_ORDER, none: true },
  country: { label: "Country of origin", get: c => [c.country], none: true },
  fund: { label: "Backed by", get: c => c.rounds.map(r => r.fund), all: true, more: true },
  kind: { label: "Type of investor", get: c => c.rounds.map(r => r.kind), all: true, more: true },
  city: { label: "City or state (India)", get: c => [c.city], more: true },
  batch: { label: "YC batch", get: c => [c.batch], order: d => d.batches, more: true },
  tag: { label: "YC tag", get: c => c.tag, all: true, more: true },
};
const picked = k => c => { const v = PICKS[k].get(c).filter(Boolean); return v.length || !PICKS[k].none ? v : [NONE]; };
const RANGES = {
  year: { label: "Funding year" },
  founded: { label: "Founded", get: c => c.founded, more: true },
  team: { label: "Team size", get: c => c.team, more: true },
  backers: { label: "Number of backers", get: c => c.backers, more: true },
};
const CHOICES = {
  site: { label: "Website", options: { live: "Live", down: "Not loading" }, test: (c, v) => c.site === (v === "live" ? 1 : 2) },
  hiring: { label: "Hiring (YC only)", options: { yes: "Hiring now" }, test: c => c.hiring },
  top: { label: "YC top company", options: { yes: "Top companies only" }, test: c => c.top },
};
const SORTS = {
  backers: ["Most backers", (a, b) => b.backers - a.backers],
  newest: ["Latest funding year", (a, b) => b.last - a.last],
  oldest: ["Earliest funding year", (a, b) => (a.first || 9999) - (b.first || 9999)],
  founded: ["Newest founded", (a, b) => b.founded - a.founded],
  team: ["Largest team", (a, b) => b.team - a.team],
  name: ["Name, A to Z", (a, b) => a.name.localeCompare(b.name)],
};

// Filters live in the address, so a filtered view can be bookmarked.
function readFilters() {
  const q = new URLSearchParams(location.hash.split("?")[1]), f = { q: q.get("q") || "", not: q.get("not") || "", sort: q.get("sort") || "" };
  for (const k in PICKS) { f[k] = q.getAll(k); f[k + "All"] = q.has(k + "All"); }
  for (const k in RANGES) f[k] = [parseInt(q.get(k + "From")) || "", parseInt(q.get(k + "To")) || ""];
  for (const k in CHOICES) f[k] = Object.hasOwn(CHOICES[k].options, q.get(k) || "") ? q.get(k) : "";
  return f;
}
function writeFilters(f) {
  const q = new URLSearchParams();
  for (const k of ["q", "not", "sort"]) if (f[k]) q.set(k, f[k]);
  for (const k in PICKS) { f[k].forEach(v => q.append(k, v)); if (f[k].length > 1 && f[k + "All"]) q.set(k + "All", 1); }
  for (const k in RANGES) { if (f[k][0] !== "") q.set(k + "From", f[k][0]); if (f[k][1] !== "") q.set(k + "To", f[k][1]); }
  for (const k in CHOICES) if (f[k]) q.set(k, f[k]);
  history.replaceState(null, "", location.hash.split("?")[0] + (q.size ? `?${q}` : ""));
}

function matcher(f, baseFund) {
  const words = f.q.toLowerCase().split(/\s+/).filter(Boolean);
  const not = f.not.toLowerCase().split(",").map(s => s.trim()).filter(Boolean);
  const set = r => r[0] !== "" || r[1] !== "";
  const within = (n, [a, b]) => n > 0 && (a === "" || n >= a) && (b === "" || n <= b);
  const plain = Object.keys(PICKS).filter(k => f[k].length && k !== "fund" && k !== "stage");
  const byRound = f.fund.length || f.stage.length || set(f.year);
  // Fund, stage and year have to be true of the same investment. A stage that only
  // describes the company today can't be tied to the year it was funded.
  const round = (r, funds) => (!funds.length || funds.includes(r.fund)) && (!f.stage.length || (f.stage.includes(r.stage || NONE) && (r.entry || !set(f.year))))
    && (!set(f.year) || within(r.year, f.year)) && (!baseFund || f.fund.length || r.id === baseFund);
  return c => words.every(w => c.words.includes(w)) && !not.some(w => c.words.includes(w))
    && plain.every(k => { const v = picked(k)(c); return f[k + "All"] ? f[k].every(x => v.includes(x)) : f[k].some(x => v.includes(x)); })
    && (!byRound || (f.fundAll && f.fund.length > 1 ? f.fund.every(x => c.rounds.some(r => round(r, [x]))) : c.rounds.some(r => round(r, f.fund))))
    && ["founded", "team", "backers"].every(k => !set(f[k]) || within(RANGES[k].get(c), f[k]))
    && Object.keys(CHOICES).every(k => !f[k] || CHOICES[k].test(c, f[k]));
}

const roundText = r => [r.fund || r.names || "Investor not named", r.entry && r.stage, r.year].filter(Boolean).join(", ")
  + (r.stage && !r.entry ? ` (listed as ${r.stage})` : "") + (r.from.startsWith("Shark Tank") ? " (Shark Tank India, agreed on air)" : "");
function companyTile(c, baseFund) {
  const order = (a, b) => (b.id === baseFund) - (a.id === baseFund) || (b.year > 0) - (a.year > 0) || a.year - b.year;
  const known = c.rounds.filter(r => r.id).sort(order), other = c.rounds.filter(r => !r.id).sort(order);
  const li = r => `<li title="Recorded by: ${esc(r.from)}">${esc(roundText(r))}</li>`;
  const rows = (label, all) => !all.length ? "" : `<span class="meta backed">${label}</span><ul class="rounds">${all.slice(0, 2).map(li).join("")}</ul>
    ${all.length > 2 ? `<details><summary>${all.length - 2} more</summary><ul class="rounds">${all.slice(2).map(li).join("")}</ul></details>` : ""}`;
  const mine = baseFund && baseFund !== YC && known.find(r => r.id === baseFund);
  const facts = [c.founded && `Founded ${c.founded}`, c.team && `${num(c.team)} people`, c.batch && `YC ${c.batch}`].filter(Boolean);
  return tile({ name: c.name, url: c.url, guessed: c.guessed, src: c.logo, profile: c.profile, note: c.about, meta: `
    <ul class="tags">${c.standing.map((t, i) => `<li class="tag ${esc(t.toLowerCase().replace(/[^a-z]+/g, "-"))}" title="${esc(c.why[i])}">${esc(t)}</li>`).join("")}</ul>
    <span class="meta">Country of origin: ${esc(c.country || "no data")}${c.city && c.country === "India" ? ` (${esc(c.city)})` : ""}</span>
    ${c.sector.length ? `<span class="meta">${esc(c.sector.slice(0, 3).join("; "))}</span>` : ""}
    ${facts.length ? `<span class="meta">${esc(facts.join(", "))}</span>` : ""}
    ${rows("Backed by", known)}${rows(known.length ? "Other rounds on record" : "Funding rounds on record", other)}
    ${mine ? `<span class="meta">Source: ${esc(mine.from)}</span>` : ""}` });
}

function saveCsv(list, title) {
  const cell = v => { v = String(v ?? ""); if (/^[=+\-@]/.test(v)) v = "'" + v; return `"${v.replace(/"/g, '""')}"`; };
  const rows = [["Name", "Website", "Description", "Sectors", "Country of origin", "City or state (India)", "Current standing", "Standing based on", "Founded", "First funding year on record", "Backed by", "Number of backers", "Other rounds on record", "Funding recorded by", "Website matched by name", "YC batch", "Team size"],
    ...list.map(c => [c.name, c.url, c.about, c.sector.join("; "), c.country || NONE, c.city, c.standing.join("; "), c.why.join("; "), c.founded || "", c.first || "", ...[r => r.id, r => !r.id].map(f => c.rounds.filter(f).map(roundText).join("; ")).flatMap((t, i) => i ? [t] : [t, c.backers]), unique(c.rounds.map(r => r.from)).join("; "), c.guessed ? "Yes" : "", c.batch, c.team || ""])];
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob(["\ufeff" + rows.map(r => r.map(cell).join(",")).join("\r\n")], { type: "text/csv" }));
  a.download = `${title.toLowerCase().replace(/[^a-z0-9]+/g, "-")}.csv`;
  a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000);
}

// A fund's companies at a glance.
function summary(items, fund) {
  const top = (get, n) => {
    const m = new Map(); for (const c of items) for (const v of get(c)) if (v && v !== NONE) m.set(v, (m.get(v) || 0) + 1);
    return [...m].sort((a, b) => b[1] - a[1]).slice(0, n).map(([v, k]) => `${esc(v)} (${num(k)})`).join(", ") || "No data";
  };
  const rounds = items.flatMap(c => c.rounds.filter(r => r.id === fund)), years = rounds.map(r => r.year).filter(Boolean);
  return `<dl class="glance">
    <div><dt>Current standing</dt><dd>${top(c => c.standing, 6)}</dd></div>
    <div><dt>Top sectors</dt><dd>${top(c => c.sector, 4)}</dd></div>
    <div><dt>Countries of origin</dt><dd>${top(c => [c.country], 5)}</dd></div>
    <div><dt>First investments</dt><dd>${years.length ? `${Math.min(...years)} to ${Math.max(...years)}, known for ${num(years.length)} of ${num(items.length)}` : "No data"}</dd></div></dl>`;
}

// Where the Indian funding records come from.
const SOURCES = `<details class="guide"><summary>Where the Indian funding data comes from</summary><dl>
  <div><dt>Funds' own websites</dt><dd>Portfolio pages of Indian funds, angel networks and incubators.</dd></div>
  <div><dt><a href="https://startuptalky.com/" target="_blank" rel="noopener noreferrer">StartupTalky</a></dt><dd>Funding tables for 2014 and 2019 to 2026, and pages on individual investors. Investor pages rarely give a year.</dd></div>
  <div><dt><a href="https://www.openml.org/d/43310" target="_blank" rel="noopener noreferrer">Trak.in funding list</a></dt><dd>Indian funding rounds from 2015 to 2020, public domain.</dd></div>
  <div><dt><a href="https://github.com/Rama-Mwenda/Indian_Ecosystem_Analysis" target="_blank" rel="noopener noreferrer">Indian startup funding data</a></dt><dd>Funding rounds from 2018 to 2021.</dd></div>
  <div><dt><a href="https://data.mendeley.com/datasets/26z825m62x/1" target="_blank" rel="noopener noreferrer">Fliar Research, Indian Startup Funding Rounds 2015–2026</a></dt><dd>A free sample of 5,006 rounds under <a href="https://creativecommons.org/licenses/by-nc/4.0/" target="_blank" rel="noopener noreferrer">CC BY-NC 4.0</a>, for non-commercial use only. Changed here: an investor, year or stage is used only when the quoted news sentence supports it.</dd></div>
  <div><dt><a href="https://en.wikipedia.org/wiki/Shark_Tank_India" target="_blank" rel="noopener noreferrer">Wikipedia, Shark Tank India</a></dt><dd>Seasons 1 to 5, CC BY-SA. These deals were agreed on air and some may never have closed. The year is the season's.</dd></div>
  <div><dt>Gaps</dt><dd>A year is the first investment on record, which may not be the first one made. People are matched by name, so two investors with the same name can be merged.</dd></div></dl></details>`;

function explorer({ d, title, lead, back = "", baseFund = "", only, sources = false }) {
  const main = $("main"), at = location.hash.split("?")[0];
  const items = baseFund ? (d.funds[baseFund]?.[0] || []).map(i => d.items[i]) : only ? d.items.filter(only) : d.items;
  const f = readFilters(); let shown = PAGE, hits = [];

  const options = {};
  for (const k in PICKS) {
    const n = new Map();
    for (const c of items) for (const v of new Set(picked(k)(c))) n.set(v, (n.get(v) || 0) + 1);
    const order = PICKS[k].order?.(d);
    options[k] = [...n].sort((a, b) => (a[0] === NONE) - (b[0] === NONE) || (order ? order.indexOf(a[0]) - order.indexOf(b[0]) : b[1] - a[1]));
  }
  const picker = k => options[k].length < 2 ? "" : `<details class="pick" data-pick="${k}"><summary>${PICKS[k].label}<b></b></summary><div class="menu">
    ${options[k].length > 12 ? `<input type="search" placeholder="Find" aria-label="Find in ${PICKS[k].label}">` : ""}
    ${PICKS[k].all ? `<label class="all"><input type="checkbox" data-all="${k}"> Must match every one I pick</label>` : ""}
    <div class="options"></div></div></details>`;
  const range = k => `<fieldset class="range"><legend>${RANGES[k].label}</legend>
    <input type="number" inputmode="numeric" min="0" data-range="${k}" data-end="0" placeholder="From" aria-label="${RANGES[k].label} from">
    <input type="number" inputmode="numeric" min="0" data-range="${k}" data-end="1" placeholder="To" aria-label="${RANGES[k].label} to"></fieldset>`;
  const choice = k => `<label class="choice">${CHOICES[k].label}<select data-choice="${k}"><option value="">Any</option>${
    Object.entries(CHOICES[k].options).map(([v, t]) => `<option value="${v}">${t}</option>`).join("")}</select></label>`;
  const of = (group, more, draw) => Object.keys(group).filter(k => !!group[k].more === more).map(draw).join("");

  main.innerHTML = `${back}<h1>${esc(title)}</h1><p class="lead">${lead}</p>${baseFund ? summary(items, baseFund) : ""}
    <details class="guide"><summary>What the standing tags mean</summary><dl>${d.standings.map(([t, m]) => `<div><dt>${esc(t)}</dt><dd>${esc(m)}</dd></div>`).join("")}</dl></details>${sources ? SOURCES : ""}
    <div class="tools"><input type="search" id="q" placeholder="Search names, websites and descriptions" aria-label="Search names, websites and descriptions">
      <label class="sort">Sort by <select id="sort"><option value="">${baseFund ? "Default order" : "Most backers"}</option>${
        Object.entries(SORTS).filter(([k]) => baseFund || k !== "backers").map(([k, s]) => `<option value="${k}">${s[0]}</option>`).join("")}</select></label></div>
    <div class="filters">${of(PICKS, false, picker)}${range("year")}</div>
    <details class="advanced" id="advanced"><summary>Advanced filters</summary><div class="filters">
      ${of(PICKS, true, picker)}${of(RANGES, true, range)}${Object.keys(CHOICES).map(choice).join("")}
      <label class="choice wide">Leave out companies that mention<input id="not" placeholder="crypto, gaming"></label></div></details>
    <div class="chips" id="chips"></div>
    <div class="result"><p class="count" id="count" role="status"></p><button class="link" id="csv">Download these as CSV</button></div>
    <p class="hint" id="hint"></p>
    <ul class="tiles" id="tiles"></ul><button class="more" id="more">Show more</button>`;

  const drawOptions = k => {
    const box = main.querySelector(`[data-pick="${k}"]`); if (!box) return;
    const find = box.querySelector("input[type=search]")?.value.trim().toLowerCase() || "";
    const list = options[k].filter(([v]) => !find || v.toLowerCase().includes(find));
    box.querySelector(".options").innerHTML = list.slice(0, 150).map(([v, n]) => `<label><input type="checkbox" value="${esc(v)}" ${f[k].includes(v) ? "checked" : ""}> <span>${esc(v)}</span> <small>${num(n)}</small></label>`).join("")
      + (list.length > 150 ? `<p>Type above to find ${num(list.length - 150)} more.</p>` : list.length ? "" : `<p>Nothing matches.</p>`);
  };
  const paint = () => {
    $("tiles").innerHTML = hits.slice(0, shown).map(c => companyTile(c, baseFund)).join("");
    $("more").hidden = shown >= hits.length;
  };
  // Put the current filters into the controls.
  const sync = () => {
    $("q").value = f.q; $("not").value = f.not; $("sort").value = f.sort;
    main.querySelectorAll("[data-range]").forEach(i => i.value = f[i.dataset.range][i.dataset.end]);
    main.querySelectorAll("[data-choice]").forEach(s => s.value = f[s.dataset.choice]);
    main.querySelectorAll("[data-all]").forEach(b => b.checked = f[b.dataset.all + "All"]);
    for (const k in PICKS) drawOptions(k);
  };
  const update = () => {
    const chips = [];
    for (const k in PICKS) {
      f[k].forEach(v => chips.push([k, v, `${PICKS[k].label}: ${v}`]));
      const b = main.querySelector(`[data-pick="${k}"] summary b`); if (b) b.textContent = f[k].length ? ` (${f[k].length})` : "";
    }
    for (const k in RANGES) { const [a, b] = f[k]; if (a !== "" || b !== "") chips.push([k, "", `${RANGES[k].label}: ${a === "" ? `up to ${b}` : b === "" ? `${a} or later`.replace("or later", k === "team" || k === "backers" ? "or more" : "or later") : a === b ? a : `${a} to ${b}`}`]); }
    for (const k in CHOICES) if (f[k]) chips.push([k, "", CHOICES[k].options[f[k]]]);
    if (f.not) chips.push(["not", "", `Without: ${f.not}`]);
    $("chips").innerHTML = chips.map(([k, v, t]) => `<button data-off="${k}" data-value="${esc(v)}" aria-label="Remove filter ${esc(t)}">${esc(t)} <span aria-hidden="true">×</span></button>`).join("")
      + (chips.length ? `<button class="link" data-off="everything">Clear all</button>` : "");

    hits = items.filter(matcher(f, baseFund));
    const sort = SORTS[f.sort || (baseFund ? "" : "backers")]; if (sort) hits.sort(sort[1]);
    const q = f.q.trim().toLowerCase();
    if (q) { const rank = c => c.name.toLowerCase() === q ? 0 : c.find.startsWith(q) ? 1 : c.find.includes(q) ? 2 : 3; hits.sort((a, b) => rank(a) - rank(b)); }
    $("count").textContent = hits.length ? `${num(hits.length)} ${hits.length === 1 ? "company" : "companies"}` : "No companies match. Remove a filter or widen a range.";
    $("csv").hidden = !hits.length;

    // Say how many companies a filter can't judge.
    const inFund = r => !baseFund || r.id === baseFund;
    const blank = { sector: ["sector", c => !c.sector.length], stage: [f.year.some(x => x !== "") ? "stage at investment" : "stage", c => !c.rounds.some(r => inFund(r) && r.stage && (r.entry || f.year.every(x => x === "")))], country: ["country", c => !c.country],
      year: ["funding year", c => !c.rounds.some(r => inFund(r) && r.year)], founded: ["founding year", c => !c.founded], team: ["team size", c => !c.team] };
    const gaps = Object.keys(blank).filter(k => k in RANGES || !f[k].includes(NONE)).filter(k => k in RANGES ? f[k].some(x => x !== "") : f[k].length)
      .map(k => [blank[k][0], items.filter(blank[k][1]).length]).filter(g => g[1]).map(([t, n]) => `${num(n)} with no ${t} on record`);
    $("hint").textContent = gaps.length ? `Not shown: ${gaps.join(", ")}.` : "";
    shown = PAGE; paint(); writeFilters(f);
  };

  let wait; const soon = () => { clearTimeout(wait); wait = setTimeout(() => location.hash.split("?")[0] === at && $("sort") && update(), 180); };
  $("q").oninput = e => { f.q = e.target.value; soon(); };
  $("not").oninput = e => { f.not = e.target.value; soon(); };
  $("sort").onchange = e => { f.sort = e.target.value; update(); };
  $("more").onclick = () => { shown += PAGE; paint(); };
  $("csv").onclick = () => saveCsv(hits, title);
  main.querySelectorAll("[data-range]").forEach(i => i.oninput = () => { f[i.dataset.range][i.dataset.end] = i.value === "" ? "" : Math.max(0, parseInt(i.value) || 0); soon(); });
  main.querySelectorAll("[data-choice]").forEach(s => s.onchange = () => { f[s.dataset.choice] = s.value; update(); });
  main.querySelectorAll("[data-pick]").forEach(box => {
    const k = box.dataset.pick;
    const find = box.querySelector("input[type=search]"); if (find) find.oninput = () => drawOptions(k);
    box.onchange = e => {
      if (e.target.dataset.all) f[k + "All"] = e.target.checked;
      else if (e.target.type === "checkbox") f[k] = e.target.checked ? [...f[k], e.target.value] : f[k].filter(v => v !== e.target.value);
      else return;
      update();
    };
  });
  $("chips").onclick = e => {
    const b = e.target.closest("[data-off]"); if (!b) return;
    const k = b.dataset.off, clear = k => { f[k] = k in PICKS ? [] : k in RANGES ? ["", ""] : ""; if (k in PICKS) f[k + "All"] = false; };
    if (k === "everything") [...Object.keys(PICKS), ...Object.keys(RANGES), ...Object.keys(CHOICES), "not"].forEach(clear);
    else if (k in PICKS) f[k] = f[k].filter(v => v !== b.dataset.value);
    else clear(k);
    sync(); update(); $("q").focus({ preventScroll: true });
  };
  sync(); update();
  $("advanced").open = Object.entries({ ...PICKS, ...RANGES }).some(([k, v]) => v.more && f[k].some(x => x !== "")) || Object.keys(CHOICES).some(k => f[k]) || !!f.not;
  document.title = `${title} | Business Research`;
}

// Only one pick list open at a time; Escape or a click elsewhere closes it.
const closePicks = except => document.querySelectorAll(".pick[open]").forEach(p => p !== except && (p.open = false));
addEventListener("click", e => closePicks(e.target.closest?.(".pick")));
addEventListener("keydown", e => {
  const open = e.key === "Escape" && document.querySelector(".pick[open]");
  if (open) { open.open = false; open.querySelector("summary").focus(); }
});

async function withCompanies(show) {
  const at = location.hash;
  try { const d = await loadCompanies(); if (location.hash === at) show(d); }
  catch (e) {
    console.error(e);
    if (location.hash === at) $("main").innerHTML = `<h1>Couldn't load the data</h1>
      <p>Check that the local server is running in the Research folder, then reload the page.</p>`;
  }
}
const companiesPage = () => withCompanies(d => explorer({ d, title: "All companies",
  sources: true, lead: "Companies backed by YC, a fund or an individual investor, with the funding details on record." }));
const indiaPage = () => withCompanies(d => explorer({ d, title: "Indian companies", only: c => c.country === "India", sources: true,
  lead: "Companies founded or based in India, with their funding rounds, investors, city and standing." }));
const ycPage = () => withCompanies(d => explorer({ d, title: "Y Combinator", baseFund: YC,
  lead: "Every company in YC's public directory, newest batch first. Funding year is the year of the YC batch." }));
const fundPage = id => withCompanies(d => {
  const f = d.fundList.find(x => x.id === id);
  if (!f || !d.funds[id]) { $("main").innerHTML = `<h1>Investor not found</h1><p><a href="#/funds">See all VC funds</a> or <a href="#/investors">individual investors</a></p>`; return; }
  const person = f.kind === PERSON;
  explorer({ d, title: f.name, baseFund: id, sources: person,
    back: person ? `<a class="back" href="#/investors">Back to individual investors</a>` : `<a class="back" href="#/funds">Back to VC funds</a>`,
    lead: `${web(f.url) ? `<a href="${esc(f.url)}" target="_blank" rel="noopener noreferrer">${esc(host(f.url))}</a>. ` : ""}${esc(f.note)}` });
});
