// Edit this file to change the side nav and the research shown on the site.
const SECTIONS = [
  { id: "market",      name: "Market",      about: "Market size, growth and demand." },
  { id: "competitors", name: "Competitors", about: "Who else is in the space, and how they compare." },
  { id: "customers",   name: "Customers",   about: "Who buys, what they need and why they choose." },
  { id: "industry",    name: "Industry",    about: "Trends, regulation and shifts to watch." },
  { id: "companies",   name: "Company profiles",   about: "Profiles of individual businesses." },
];

// Placeholder entries. status: "Planned", "In progress" or "Done"
const RESEARCH = [
  { id: "market-size", section: "market", status: "In progress", title: "How big is the market we want to enter?" },
  { id: "main-competitors", section: "competitors", status: "Planned", title: "Who are our main competitors?" },
  { id: "competitor-pricing", section: "competitors", status: "Planned", title: "How do competitors price their services?" },
  { id: "buying-reasons", section: "customers", status: "In progress", title: "Why do customers choose one provider over another?" },
  { id: "industry-trends", section: "industry", status: "Planned", title: "Which trends will change the industry?" },
  { id: "company-profile", section: "companies", status: "Done", title: "Company profile template" },
].map(r => ({
  answer: "Placeholder: write the main answer here in one or two sentences.",
  findings: ["Placeholder: first finding", "Placeholder: second finding", "Placeholder: third finding"],
  nextStep: "Placeholder: what the business should do with this.",
  sources: ["Placeholder: report, interview or link"],
  ...r,
}));
