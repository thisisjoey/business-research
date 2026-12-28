const $ = id => document.getElementById(id);
const esc = s => String(s).replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
const inSection = id => RESEARCH.filter(r => r.section === id);
const sectionOf = id => SECTIONS.find(s => s.id === id);

const status = s => `<span class="status ${s.toLowerCase().replace(" ", "-")}">${esc(s)}</span>`;
const list = (items, showSection) => items.length
  ? `<ul class="rows">${items.map(r => `<li><a href="#/research/${r.id}">
      <span class="row-title">${esc(r.title)}</span>
      ${showSection ? `<span class="row-section">${esc(sectionOf(r.section).name)}</span>` : ""}
      ${status(r.status)}</a></li>`).join("")}</ul>`
  : `<p class="empty">No research here yet. Add an entry in data.js to see it listed.</p>`;

function overview() {
  return `<h1>Overview</h1>
    <p class="lead">All of our business research in one place.</p>
    <h2>Startups and investors</h2>
    <div class="cards">
      <a class="card" href="#/all-companies"><strong>All companies</strong><span>${num(COUNTS.companies)} companies, with industry, business type, revenue where it's known, and who backed them.</span></a>
      <a class="card" href="#/india"><strong>Indian companies</strong><span>${num(COUNTS.india)} companies from India, with city, rounds and investors.</span></a>
      <a class="card" href="#/yc"><strong>Y Combinator</strong><span>${num(COUNTS.yc)} companies in YC's public directory.</span></a>
      <a class="card" href="#/funds"><strong>VC funds</strong><span>${num(COUNTS.funds)} funds, ${num(COUNTS.withPortfolio)} with the companies they backed.</span></a>
      <a class="card" href="#/investors"><strong>Individual investors</strong><span>${num(COUNTS.people)} people who back Indian startups, and their portfolios.</span></a>
    </div>`;
}
const sectionPage = s => `<h1>${esc(s.name)}</h1><p class="lead">${esc(s.about)}</p>${list(inSection(s.id))}`;
const bullets = a => `<ul class="bullets">${a.map(x => `<li>${esc(x)}</li>`).join("")}</ul>`;
const researchPage = r => `<article>
    <a class="back" href="#/section/${r.section}">Back to ${esc(sectionOf(r.section).name)}</a>
    <h1>${esc(r.title)}</h1>${status(r.status)}
    <section class="answer"><h2>Answer</h2><p>${esc(r.answer)}</p></section>
    <h2>Findings</h2>${bullets(r.findings)}
    <h2>Next step</h2><p>${esc(r.nextStep)}</p>
    <h2>Sources</h2>${bullets(r.sources)}</article>`;

function toggleMenu(open) {
  document.body.classList.toggle("menu-open", open);
  $("menu").setAttribute("aria-expanded", open);
}

function render() {
  const [, kind, id] = location.hash.split("?")[0].split("/");
  const research = kind === "research" && RESEARCH.find(r => r.id === id);
  const section = kind === "section" && sectionOf(id);
  const dir = { "all-companies": companiesPage, india: indiaPage, yc: ycPage, funds: fundsPage, investors: investorsPage, fund: fundPage }[kind];
  const active = dir ? (kind !== "fund" ? kind : (id || "").startsWith("person") ? "investors" : "funds") : research ? research.section : section ? section.id : kind ? null : "";

  $("main").innerHTML = research ? researchPage(research)
    : section ? sectionPage(section)
    : dir ? `<h1>Loading</h1>`
    : !kind ? overview()
    : `<h1>Page not found</h1><p><a href="#/">Go to the overview</a></p>`;

  const link = (href, name, key, count = "") =>
    `<a href="${href}" ${key === active ? 'aria-current="page"' : ""}>${esc(name)}<span>${count}</span></a>`;
  $("nav").innerHTML = link("#/", "Overview", "") + `<p>Startups and investors</p>` +
    link("#/all-companies", "All companies", "all-companies", num(COUNTS.companies)) +
    link("#/india", "Indian companies", "india", num(COUNTS.india)) +
    link("#/yc", "Y Combinator", "yc", num(COUNTS.yc)) +
    link("#/funds", "VC funds", "funds", num(COUNTS.funds)) +
    link("#/investors", "Individual investors", "investors", num(COUNTS.people));

  if (dir) dir(decodeURIComponent(id || ""));
  document.title = `${$("main").querySelector("h1").textContent} | Business Research`;
  toggleMenu(false);
}

addEventListener("hashchange", () => {
  if (location.hash === "#main") return; // skip link
  render(); scrollTo(0, 0); $("main").focus();
});
$("menu").onclick = () => toggleMenu(!document.body.classList.contains("menu-open"));
$("scrim").onclick = () => toggleMenu(false);
addEventListener("keydown", e => e.key === "Escape" && toggleMenu(false));
render();
