// Pages for companies, YC, VC funds and individual investors. Data lives in data/*.json.
const PAGE = 90;
const num = n => Number(n).toLocaleString("en-US");
const load = (() => {
  const cache = {};
  return name => cache[name] ??= fetch(`data/${name}.json`).then(r => {
    if (!r.ok) throw new Error(r.status);
    return r.json();
  }).catch(e => { delete cache[name]; throw e; });
})();
const host = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch { return ""; } };
const web = u => /^https?:\/\//i.test(u || "") ? u : "";
const YC_LOGO = "https://bookface-images.s3.amazonaws.com/small_logos/";

function logo(name, url, src) {
  const from = src || (host(url) && `https://www.google.com/s2/favicons?sz=128&domain=${encodeURIComponent(host(url))}`);
  return `<span class="logo">${from
    ? `<img src="${esc(from)}" alt="" loading="lazy" referrerpolicy="no-referrer" data-initial="${esc(name[0])}">`
    : esc(name[0])}</span>`;
}
// A logo that fails to load becomes the company's first letter.
addEventListener("error", e => {
  if (e.target.matches?.(".logo img")) e.target.replaceWith(e.target.dataset.initial);
}, true);

function tile({ name, url, src, meta = "", note = "", profile, guessed, person }) {
  const link = web(url) || web(profile);
  const label = web(url) ? host(url) : link ? "Fund's profile page" : "No website found";
  return `<li class="tile">${logo(name, web(url), src)}<div>
    <strong>${esc(name)}</strong>
    ${link ? `<a href="${esc(link)}" target="_blank" rel="noopener noreferrer">${esc(label)}</a>${guessed ? ` <span class="dim">matched by name</span>` : ""}` : person ? "" : `<span class="dim">${label}</span>`}
    ${note ? `<p>${esc(note)}</p>` : ""}${meta}</div></li>`;
}

// Heading, search, filters and a list that grows with "Show more".
function browser({ title, lead, back = "", items, text, draw, filters = [], sorts = [], noun, csv }) {
  const main = $("main"); let shown = PAGE, hits = items;
  main.innerHTML = `${back}<h1>${esc(title)}</h1><p class="lead">${lead}</p>
    <div class="tools"><input type="search" id="q" placeholder="Search by name or website" aria-label="Search by name or website">
    ${filters.map((f, i) => `<select data-f="${i}" aria-label="${esc(f.label)}"><option value="">${esc(f.label)}</option>${
      f.options.map(o => `<option>${esc(o)}</option>`).join("")}</select>`).join("")}
    ${sorts.length ? `<label class="sort">Sort by <select id="order">${sorts.map((o, i) => `<option value="${i}">${esc(o[0])}</option>`).join("")}</select></label>` : ""}</div>
    ${csv ? `<p class="downloads">${csv.map(([f, t]) => `<a href="data/${f}" download>${esc(t)}</a>`).join("")}</p>` : ""}
    <p class="count" id="count" role="status"></p><ul class="tiles" id="tiles"></ul>
    <button class="more" id="more">Show more</button>`;
  const paint = () => {
    $("tiles").innerHTML = hits.slice(0, shown).map(draw).join("");
    $("count").textContent = hits.length ? `${num(hits.length)} ${noun}` : `No ${noun} match. Try a shorter search or clear the filters.`;
    $("more").hidden = shown >= hits.length;
  };
  const filter = () => {
    const q = $("q").value.trim().toLowerCase();
    const on = [...main.querySelectorAll("select[data-f]")].filter(s => s.value).map(s => [filters[s.dataset.f], s.value]);
    hits = items.filter(x => (!q || text(x).toLowerCase().includes(q)) && on.every(([f, v]) => f.test(x, v)));
    if (sorts.length) hits.sort(sorts[$("order").value][1]);
    if (q) { // names that start with the search come first
      const rank = x => text(x).toLowerCase().startsWith(q) ? 0 : 1;
      hits.sort((a, b) => rank(a) - rank(b));
    }
    shown = PAGE; paint();
  };
  let wait;
  $("q").oninput = () => { clearTimeout(wait); wait = setTimeout(filter, 120); };
  main.querySelectorAll(".tools select").forEach(s => s.onchange = filter);
  $("more").onclick = () => { shown += PAGE; paint(); };
  paint();
  document.title = `${title} | Business Research`;
}

// Runs a page once its data is in, unless the reader has moved on.
async function withData(names, show) {
  const at = location.hash;
  try {
    const data = await Promise.all(names.map(load));
    if (location.hash === at) show(...data);
  } catch (e) {
    console.error(e);
    if (location.hash === at) $("main").innerHTML = `<h1>Couldn't load the data</h1>
      <p>Check that the local server is running in the Research folder, then reload the page.</p>`;
  }
}
const unique = a => [...new Set(a.filter(Boolean))];


// funds.json rows: { id, name, kind, url, country, count, note, sectors, stages, countries, standing, years, shark }
const PERSON = "Individual investor";
const fundsPage = () => investorList(false), investorsPage = () => investorList(true);
function investorList(people) {
  withData(["funds"], rows => {
    const funds = rows.filter(f => (f.kind === PERSON) === people);
    const all = get => { const n = new Map(); funds.forEach(f => get(f).forEach(v => n.set(v, (n.get(v) || 0) + 1))); return [...n].sort((a, b) => b[1] - a[1]).map(x => x[0]); };
    const pairs = o => Object.entries(o).map(([k, n]) => `${num(n)} ${k.toLowerCase()}`).join(", ");
    browser({
      title: people ? "Individual investors" : "VC funds", noun: people ? "investors" : "funds", items: funds,
      csv: people ? [["individual-investors.csv", "Download the investor list (CSV)"], ["fund-companies.csv", "Download every investor's companies (CSV)"]]
        : [["fund-companies.csv", "Download every fund's companies (CSV)"], ["vc-funds.csv", "Download the fund list (CSV)"]],
      lead: people ? "People named as investors in Indian startups. Open a person to see and filter the companies they backed. Portfolios come from published rounds, so they are not complete."
        : "Venture funds, angel networks, accelerators and corporate investors. Open a fund to see and filter the companies it backed.",
      text: f => `${f.name} ${host(f.url)}`,
      filters: [
        people ? { label: "Any source", options: ["On Shark Tank India", "Not on Shark Tank India"], test: (f, v) => !!f.shark === (v[0] === "O") }
          : { label: "Any type", options: unique(funds.map(f => f.kind)).sort(), test: (f, v) => f.kind === v },
        !people && { label: "Fund based anywhere", options: unique(funds.map(f => f.country)).sort(), test: (f, v) => f.country === v },
        { label: "Any main sector", options: all(f => f.sectors).sort(), test: (f, v) => f.sectors.includes(v) },
        { label: "Any stage", options: STAGE_ORDER.filter(s => funds.some(f => f.stages.includes(s))), test: (f, v) => f.stages.includes(v) },
        { label: "Backs companies from", options: all(f => f.countries).sort(), test: (f, v) => f.countries.includes(v) },
        { label: "Any portfolio size", options: Object.keys(SIZES).filter(k => funds.some(f => SIZES[k](f.count))), test: (f, v) => SIZES[v](f.count) },
      ].filter(Boolean),
      sorts: [["Most companies", (a, b) => b.count - a.count], ["Most recent investment", (a, b) => (b.years[1] || 0) - (a.years[1] || 0)], ["Name, A to Z", (a, b) => a.name.localeCompare(b.name)]],
      draw: f => tile({ name: f.name, url: f.url, person: people, meta: `
        ${people ? "" : `<span class="meta">${esc(f.kind)}</span>`}
        ${f.country ? `<span class="meta">${esc(f.country)}</span>` : ""}
        ${f.sectors.length ? `<span class="meta">Mostly ${esc(f.sectors.join("; "))}</span>` : ""}
        ${Object.keys(f.standing).length ? `<span class="meta">${esc(pairs(f.standing))}</span>` : ""}
        ${f.years.length ? `<span class="meta">First investments ${f.years[0] === f.years[1] ? f.years[0] : `${f.years[0]} to ${f.years[1]}`}</span>` : ""}
        ${f.shark ? `<span class="meta">${num(f.shark)} agreed on air on Shark Tank India</span>` : ""}
        ${f.count ? `<a class="open" href="${f.id === "ycombinator.com" ? "#/yc" : `#/fund/${encodeURIComponent(f.id)}`}">See ${num(f.count)} ${f.count === 1 ? "company" : "companies"}</a>` : `<span class="meta">Companies not collected yet</span>`}` }),
    });
  });
}
const STAGE_ORDER = ["Pre-seed", "Angel round", "Seed", "Early stage", "Pre-Series A", "Series A", "Series B", "Series C", "Series D or later", "Growth", "Debt", "YC batch"];
const SIZES = { "100 or more": n => n >= 100, "25 to 99": n => n >= 25 && n < 100, "10 to 24": n => n >= 10 && n < 25, "2 to 9": n => n > 1 && n < 10, "1": n => n === 1, "Not collected yet": n => !n };
