/* ACIP (Agentic Career Intelligence Platform): vanilla JS, no build step. */
const $ = (s, el = document) => el.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/* ---------- Icons (inline, stroke) ---------- */
const P = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/>',
  kanban: '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 7v7M12 7v4M16 7v10"/>',
  layers: '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
  check: '<path d="M20 6L9 17l-5-5"/>',
  shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="M9 12l2 2 4-4"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
  mail: '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="M3 7l9 6 9-6"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3z"/>',
  gear: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 00.3 1.8l.1.1a2 2 0 11-2.8 2.8l-.1-.1a1.7 1.7 0 00-1.8-.3 1.7 1.7 0 00-1 1.5V21a2 2 0 11-4 0v-.1a1.7 1.7 0 00-1.1-1.5 1.7 1.7 0 00-1.8.3l-.1.1a2 2 0 11-2.8-2.8l.1-.1a1.7 1.7 0 00.3-1.8 1.7 1.7 0 00-1.5-1H3a2 2 0 110-4h.1a1.7 1.7 0 001.5-1.1 1.7 1.7 0 00-.3-1.8l-.1-.1a2 2 0 112.8-2.8l.1.1a1.7 1.7 0 001.8.3H9a1.7 1.7 0 001-1.5V3a2 2 0 114 0v.1a1.7 1.7 0 001 1.5 1.7 1.7 0 001.8-.3l.1-.1a2 2 0 112.8 2.8l-.1.1a1.7 1.7 0 00-.3 1.8V9a1.7 1.7 0 001.5 1H21a2 2 0 110 4h-.1a1.7 1.7 0 00-1.5 1z"/>',
  radar: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><path d="M12 12l6-6"/>',
  bot: '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 14h.01M15 14h.01"/>',
  users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0113 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14.5a5 5 0 016 5.5"/>',
  spark: '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>',
  file: '<path d="M14 3H7a2 2 0 00-2 2v14a2 2 0 002 2h10a2 2 0 002-2V8z"/><path d="M14 3v5h5"/>',
  send: '<path d="M22 2L11 13M22 2l-7 20-4-9-9-4z"/>',
  x: '<path d="M18 6L6 18M6 6l12 12"/>',
  ext: '<path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 01-1 1H5a1 1 0 01-1-1V7a1 1 0 011-1h5"/>',
  arrow: '<path d="M5 12h14M13 6l6 6-6 6"/>',
  swap: '<path d="M7 7h13l-4-4M17 17H4l4 4"/>',
  bell: '<path d="M6 8a6 6 0 0112 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 004 0"/>',
  cal: '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  trend: '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  play: '<path d="M7 4l13 8-13 8z"/>',
  inbox: '<path d="M3 13l3-8h12l3 8v6a2 2 0 01-2 2H5a2 2 0 01-2-2z"/><path d="M3 13h5l1 3h6l1-3h5"/>',
  warn: '<path d="M12 3l10 18H2z"/><path d="M12 10v4M12 17h.01"/>',
  bolt: '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
};
const icon = (n, cls = "") => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${P[n] || ""}</svg>`;
const hydrateIcons = (root = document) => root.querySelectorAll("i[data-i]").forEach((el) => (el.outerHTML = icon(el.dataset.i)));

/* ---------- Helpers ---------- */
const api = async (path, body) => {
  const r = await fetch("/api/" + path, body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {});
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
};
// msg is always plain text (never parsed as HTML). Optional link = { href: "#queue", text: "live log" }.
const toast = (msg, err = false, link = null) => {
  const t = document.createElement("div");
  t.className = "toast" + (err ? " err" : "");
  t.innerHTML = icon(err ? "warn" : "check"); // static SVG only
  const body = document.createElement("div");
  body.textContent = String(msg ?? "");
  if (link && /^#[\w\/-]*$/.test(link.href)) {
    const a = document.createElement("a");
    a.href = link.href; a.textContent = link.text;
    body.append(" · ", a);
  }
  t.appendChild(body);
  $("#toasts").appendChild(t);
  setTimeout(() => { t.style.transition = "opacity .3s"; t.style.opacity = 0; setTimeout(() => t.remove(), 300); }, 3600);
};
const ago = (s) => {
  if (!s) return "";
  const d = new Date(s.replace(" ", "T") + (s.includes("Z") || s.includes("+") ? "" : "Z"));
  const m = Math.round((Date.now() - d) / 60000);
  if (m < -1440) return "in " + Math.round(-m / 1440) + "d";
  if (m < -60) return "in " + Math.round(-m / 60) + "h";
  if (m < 0) return "soon";
  if (m < 1) return "now";
  if (m < 60) return m + "m ago";
  if (m < 1440) return Math.round(m / 60) + "h ago";
  return Math.round(m / 1440) + "d ago";
};
const fmtDate = (s) => s ? new Date(s.replace(" ", "T") + "Z").toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" }) : "—";
const hue = (s) => { let h = 0; for (const c of String(s)) h = (h * 31 + c.charCodeAt(0)) % 360; return h; };
const LOGO_COLORS = ["var(--brand)", "var(--orange)", "var(--shadow-off)", "var(--text-2)"];
const logo = (co, size = "") => {
  const ini = String(co || "?").split(/\s+/).map((w) => w[0]).join("").slice(0, 2).toUpperCase();
  return `<div class="logo ${size}" style="background:${LOGO_COLORS[hue(co || "?") % LOGO_COLORS.length]}">${esc(ini)}</div>`;
};
const scoreColor = (s) => s >= 80 ? "var(--mint)" : s >= 70 ? "var(--accent)" : s >= 60 ? "var(--amber)" : "var(--rose)";
const ring = (score, size = 40, stroke = 4, lg = false) => {
  if (score == null) return `<div class="ring" style="width:${size}px;height:${size}px"><b class="faint">—</b></div>`;
  const r = (size - stroke) / 2, c = 2 * Math.PI * r, off = c * (1 - score / 100);
  return `<div class="ring ${lg ? "lg" : ""}" style="width:${size}px;height:${size}px">
    <svg width="${size}" height="${size}"><circle cx="${size / 2}" cy="${size / 2}" r="${r}" stroke="var(--track)" stroke-width="${stroke}" fill="none"/>
    <circle cx="${size / 2}" cy="${size / 2}" r="${r}" stroke="${scoreColor(score)}" stroke-width="${stroke}" fill="none" stroke-linecap="round"
      stroke-dasharray="${c}" stroke-dashoffset="${off}" style="filter:drop-shadow(0 0 6px ${scoreColor(score)}55)"/></svg><b>${score}</b></div>`;
};
const USER = { name: "", timezone: "", home_label: "Home country" };  // filled from /api/user
const PRIO = { 1: ["Remote", "mint"], 2: ["Relocation", "sky"], 3: ["Home country", "amber"], 9: ["Other", ""] };
const prioChip = (p) => p ? `<span class="chip dot ${PRIO[p]?.[1] || ""}">${PRIO[p]?.[0] || "Other"}</span>` : "";
const VERDICT = { apply: ["Apply", "mint"], investigate: ["Investigate", "amber"], skip: ["Skip", "rose"] };
const verdictChip = (v) => v ? `<span class="chip ${VERDICT[v][1]}">${VERDICT[v][0]}</span>` : "";
const CLASS = { interview_invite: ["Interview", "mint"], offer: ["Offer", "mint"], rejection: ["Rejection", "rose"], info_request: ["Info request", "amber"],
  assessment: ["Assessment", "amber"], acknowledgement: ["Received", ""], other: ["Other", ""] };
// Agents may store list items as strings or objects ({question, task_id, ...}); show readable text either way.
const qText = (q) => typeof q === "string" ? q : (q && (q.question || q.text || q.title)) || JSON.stringify(q);
const riskOf = (s) => (String(s || "").match(/Top risk:\s*([A-Za-z–-]+(?:\s*[–-]\s*[A-Za-z]+)?)/) || [])[1] || s || null;
const riskChip = (r) => { r = riskOf(r); if (!r) return ""; const lv = r.toLowerCase(); return `<span class="chip ${lv.startsWith("high") ? "rose" : lv.includes("medium") ? "amber" : "mint"}" title="Top rejection risk from the critical tests">Risk: ${esc(r)}</span>`; };
const fitChip = (v) => {
  if (v.fit_after == null) return "";
  const d = v.fit_after - (v.fit_before ?? v.fit_after);
  const tip = v.delta_reason ? `Initial → tailored. ${v.delta_reason}` : "Fit score of the tailored CV: initial → tailored, and the most reachable if open questions are confirmed";
  return `<span class="chip violet" title="${esc(tip)}">Initial ${v.fit_before ?? "?"} → tailored <b>${v.fit_after}</b>${d > 0 ? ` (+${d})` : ""}${v.fit_max && v.fit_max > v.fit_after ? ` · max ${v.fit_max}` : ""}</span>`;
};
const newChip = (v) => v.discovered_at && Date.now() - new Date(v.discovered_at.replace(" ", "T") + "Z") < 36e5 * 24 ? `<span class="chip amber">New</span>` : "";
const shownScore = (v, fallback) => v.fit_after ?? fallback;
const empty = (txt, ic = "spark") => `<div class="empty">${icon(ic)}${txt}</div>`;

/* ---------- Charts ---------- */
const spark = (vals, color = "var(--accent)") => {
  if (!vals.length) return "";
  const w = 120, h = 44, max = Math.max(1, ...vals);
  const pts = vals.map((v, i) => [(i / (vals.length - 1 || 1)) * w, h - 4 - (v / max) * (h - 10)]);
  const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  const id = "g" + Math.random().toString(36).slice(2, 7);
  return `<svg class="spark" viewBox="0 0 ${w} ${h}" preserveAspectRatio="none"><defs><linearGradient id="${id}" x1="0" x2="0" y1="0" y2="1">
    <stop offset="0" stop-color="${color}" stop-opacity=".35"/><stop offset="1" stop-color="${color}" stop-opacity="0"/></linearGradient></defs>
    <path d="${d} L${w} ${h} L0 ${h}Z" fill="url(#${id})"/><path d="${d}" fill="none" stroke="${color}" stroke-width="1.6"/></svg>`;
};
const areaChart = (rows) => {
  const w = 640, h = 290, pl = 28, pb = 24, pt = 10;
  const max = Math.max(4, ...rows.map((r) => Math.max(r.discovered, r.applied)));
  const x = (i) => pl + (i / (rows.length - 1)) * (w - pl - 8);
  const y = (v) => pt + (1 - v / max) * (h - pt - pb);
  const line = (k) => rows.map((r, i) => (i ? "L" : "M") + x(i).toFixed(1) + " " + y(r[k]).toFixed(1)).join(" ");
  const grid = [0, .25, .5, .75, 1].map((f) => { const v = Math.round(max * f); return `<line x1="${pl}" x2="${w - 8}" y1="${y(v)}" y2="${y(v)}" stroke="var(--track)"/><text x="${pl - 8}" y="${y(v) + 4}" text-anchor="end" fill="var(--faint)" font-size="10">${v}</text>`; }).join("");
  const labels = rows.map((r, i) => i % 2 ? "" : `<text x="${x(i)}" y="${h - 6}" text-anchor="middle" fill="var(--faint)" font-size="10">${new Date(r.day).toLocaleDateString(undefined, { month: "short", day: "numeric" })}</text>`).join("");
  const dots = rows.map((r, i) => `<g class="hov"><rect x="${x(i) - 14}" y="${pt}" width="28" height="${h - pt - pb}" fill="transparent"><title>${r.day}: ${r.discovered} discovered · ${r.applied} applied</title></rect></g>`).join("");
  return `<svg class="chart" viewBox="0 0 ${w} ${h}"><defs>
    <linearGradient id="ga" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--accent)" stop-opacity=".38"/><stop offset="1" stop-color="var(--accent)" stop-opacity="0"/></linearGradient>
    <linearGradient id="gb" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="var(--mint)" stop-opacity=".3"/><stop offset="1" stop-color="var(--mint)" stop-opacity="0"/></linearGradient></defs>
    ${grid}${labels}
    <path d="${line("discovered")} L${x(rows.length - 1)} ${y(0)} L${x(0)} ${y(0)}Z" fill="url(#ga)"/>
    <path d="${line("discovered")}" fill="none" stroke="var(--accent)" stroke-width="2"/>
    <path d="${line("applied")} L${x(rows.length - 1)} ${y(0)} L${x(0)} ${y(0)}Z" fill="url(#gb)"/>
    <path d="${line("applied")}" fill="none" stroke="var(--mint)" stroke-width="2"/>${dots}</svg>`;
};
const funnelBars = (f) => {
  const max = Math.max(1, f[0]?.n || 1);
  return f.map((s, i) => `<div class="funnel-row"><span class="lab">${s.stage}</span>
    <div class="bar ${i >= 4 ? "mint" : ""}"><span style="width:${(s.n / max) * 100}%"></span></div>
    <span class="n">${s.n}${i ? `<div class="pct">${f[i - 1].n ? Math.round((s.n / f[i - 1].n) * 100) : 0}%</div>` : ""}</span></div>`).join("");
};
const donut = (parts) => {
  const total = parts.reduce((a, p) => a + p.n, 0) || 1, r = 52, c = 2 * Math.PI * r;
  let acc = 0;
  const arcs = parts.map((p) => { const len = (p.n / total) * c; const s = `<circle cx="70" cy="70" r="${r}" fill="none" stroke="${p.color}" stroke-width="14" stroke-dasharray="${Math.max(0, len - 2)} ${c}" stroke-dashoffset="${-acc}"/>`; acc += len; return s; }).join("");
  return `<div class="row" style="gap:22px"><svg width="140" height="140" style="transform:rotate(-90deg)"><circle cx="70" cy="70" r="${r}" fill="none" stroke="var(--track)" stroke-width="14"/>${arcs}</svg>
    <div class="stack" style="gap:8px">${parts.map((p) => `<div class="row small"><i style="width:9px;height:9px;border-radius:3px;background:${p.color}"></i><span class="muted" style="min-width:70px">${p.label}</span><b>${p.n}</b></div>`).join("")}</div></div>`;
};

/* ---------- Actions ---------- */
const ACTION_LABEL = { run_scout: "Scout run", run_sources: "Source refresh", check_inbox: "Inbox check", evaluate: "Evaluation", tailor: "Tailoring",
  prepare_application: "Application prep", prep_interview: "Interview prep", report: "Report", custom: "Task", autopilot: "Autopilot run" };
async function act(type, vacancy_id = null, payload = null) {
  try {
    const r = await api("action", { type, vacancy_id, payload });
    toast(r.runner === "auto" ? `${ACTION_LABEL[type]} started · agents working` : `${ACTION_LABEL[type]} queued`, false,
      r.runner === "auto" ? { href: "#queue", text: "live log" } : { href: "#queue", text: "Open Queue to run it" });
    refreshMeta();
  } catch (e) { toast(e.message, true); }
}
async function decide(id, decision) {
  let reason = null;
  if (decision === "rejected") reason = prompt("Why skip? (optional, helps the strategy analysis)") || null;
  try {
    await api("decision", { vacancy_id: id, decision, reason });
    toast(decision === "approved" ? "Approved · tailoring started" : decision === "rejected" ? "Skipped" : "Marked as maybe");
    Drawer.close(); render();
  } catch (e) { toast(e.message, true); }
}
async function taskUpdate(id, body, msg) {
  try { await api("task/" + id, body); toast(msg); render(); } catch (e) { toast(e.message, true); }
}

/* ---------- Router ---------- */
const ROUTES = [
  { id: "overview", label: "Overview", ic: "grid", group: "Command" },
  { id: "piles", label: "Two Piles", ic: "layers", group: "Command", count: "together" },
  { id: "approvals", label: "Approvals", ic: "shield", group: "Command", count: "approvals" },
  { id: "queue", label: "Queue", ic: "bolt", group: "Command", count: "queue" },
  { id: "pipeline", label: "Pipeline", ic: "kanban", group: "Search" },
  { id: "interviews", label: "Interviews", ic: "mic", group: "Search" },
  { id: "inbox", label: "Inbox", ic: "inbox", group: "Search" },
  { id: "insights", label: "Insights", ic: "chart", group: "Intelligence" },
  { id: "sources", label: "Sources", ic: "globe", group: "Intelligence" },
  { id: "settings", label: "Settings", ic: "gear", group: "Intelligence" },
];
ROUTES.forEach((r, i) => (r.fig = "Fig. " + String(i + 1).padStart(2, "0")));
const store = { get(k, d) { try { return localStorage.getItem(k) ?? d; } catch (e) { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
const state = { counts: {}, pipeFilter: "all", see: store.get("cc-see", "0") === "1", labels: store.get("cc-labels", "1") === "1" };
const route = () => (location.hash.slice(1) || "overview").split("/")[0];


function renderNav() {
  let g = "", html = "";
  for (const r of ROUTES) {
    if (r.group !== g) { g = r.group; html += `<div class="nav-label">${g}</div>`; }
    const n = r.count ? state.counts[r.count] : 0;
    html += `<button class="nav-item ${route() === r.id ? "active" : ""}" onclick="location.hash='${r.id}'">${icon(r.ic)}<span>${r.label}</span>${n ? `<span class="count ${r.count === "together" ? "hot" : ""}">${n}</span>` : ""}</button>`;
  }
  $("#nav").innerHTML = html;
}


async function refreshMeta() {
  try {
    const [o, a] = await Promise.all([api("overview"), api("actions")]);
    state.counts = { together: o.kpis.together_open, approvals: o.kpis.to_review, queue: o.queue };
    $("#demo-badge").hidden = !a.demo;
    const busy = a.items.filter((x) => x.status === "running").length, queued = a.items.filter((x) => x.status === "queued").length;
    $("#runner").classList.toggle("busy", busy + queued > 0);
    $("#runner-text").textContent = busy ? `${busy} agent${busy > 1 ? "s" : ""} running` : queued ? `${queued} queued${a.runner === "auto" ? " · starting" : " · open Queue"}` : "Agents idle";
    renderNav();
  } catch (e) { /* offline */ }
}

const VIEWS = {};
async function render() {
  const deep = location.hash.match(/^#job\/(\d+)(?:\/(\w+))?/);  // #job/<id> or #job/<id>/<tab>
  if (deep) { history.replaceState(null, "", "#pipeline"); setTimeout(() => Drawer.open(+deep[1], deep[2]), 300); }
  const r = ROUTES.find((x) => x.id === route()) || ROUTES[0];
  $("#title").textContent = r.label;
  $("#crumb").textContent = r.group;
  renderNav();
  const view = $("#view");
  try {
    view.innerHTML = await VIEWS[r.id]();
    view.style.animation = "none"; view.offsetHeight; view.style.animation = "";
    hydrateIcons(view);
    VIEWS[r.id + "_after"]?.();
  } catch (e) {
    view.innerHTML = `<div class="card card-b">${empty("Couldn't load: " + esc(e.message), "warn")}</div>`;
  }
  refreshMeta();
}
window.addEventListener("hashchange", render);

/* ---------- Overview ---------- */
VIEWS.overview = async () => {
  const o = await api("overview"), k = o.kpis, d = o.daily;
  const hr = new Date().getHours();
  const greet = hr < 12 ? "Good morning" : hr < 18 ? "Good afternoon" : "Good evening";
  const kpis = [
    ["New this week", k.new_7d, "", "radar", d.map((x) => x.discovered), "var(--accent)"],
    ["To review", k.to_review, "", "shield", [], "var(--orange)"],
    ["Applied", k.applied, "", "send", d.map((x) => x.applied), "var(--mint)"],
    ["Response rate", k.response_rate, "%", "trend", [], "var(--sky)"],
    ["Interviews", k.interviews, "", "mic", [], "var(--mint)"],
    ["Avg fit score", k.avg_score, "", "target", [], "var(--accent)"],
  ];
  return `
  <div class="hero">
    <div><h2>${greet}${USER.name ? `, <span class="hl">${esc(USER.name)}</span>` : ""}</h2>
      <p>${k.together_open ? `<b>${k.together_open} items</b> need you. ` : "Nothing needs you right now. "}${o.upcoming.length ? `Next interview: <b>${esc(o.upcoming[0].company)}</b> ${ago(o.upcoming[0].scheduled_at)}.` : ""}</p></div>
    <div class="hero-stats">
      <div class="hero-stat"><b>${o.funnel[0].n}</b><span>Tracked roles</span></div>
      <div class="hero-stat"><b>${k.offers}</b><span>Offers</span></div>
      <div class="hero-stat"><b>${o.queue}</b><span>Agent queue</span></div>
    </div>
  </div>
  <div class="grid g-kpi">${kpis.map(([l, v, suf, ic, s, c]) => `<div class="card kpi" style="--k:${c}"><div class="kpi-l">${icon(ic)}${l}</div><div class="kpi-v">${v}<small>${suf}</small></div>${spark(s, c)}</div>`).join("")}</div>
  ${Autopilot.strip(o)}
  <div class="grid g-2 mt">
    <div class="card"><div class="card-h"><div class="card-t">${icon("trend")}Activity · 14 days</div><div class="legend"><span><i style="background:var(--accent)"></i>Discovered</span><span><i style="background:var(--mint)"></i>Applied</span></div></div>
      <div class="card-b">${areaChart(d)}</div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("target")}Conversion funnel</div></div><div class="card-b">${funnelBars(o.funnel)}</div></div>
  </div>
  <div class="grid g-3 mt">
    <div class="card"><div class="card-h"><div class="card-t">${icon("users")}Needs you</div><a class="small" href="#piles">All →</a></div><div class="card-b list">
      ${o.together.map((t) => `<div class="li click" onclick="location.hash='piles'"><span class="chip ${t.priority == 1 ? "rose" : t.priority == 2 ? "amber" : ""}">${esc(t.kind.replace("_", " "))}</span><div class="li-main"><div class="li-t">${esc(t.title)}</div><div class="li-s">${esc(t.company || "General")}${t.due_at ? " · due " + ago(t.due_at) : ""}</div></div></div>`).join("") || empty("You're all caught up", "check")}
    </div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("spark")}Top matches to review</div><a class="small" href="#approvals">Review →</a></div><div class="card-b list">
      ${o.top.map((v) => `<div class="li click" onclick="Drawer.open(${v.id})">${logo(v.company)}<div class="li-main"><div class="li-t">${esc(v.title)}</div><div class="li-s">${esc(v.company)} · ${PRIO[v.location_priority]?.[0] || ""}</div></div>${ring(v.fit_score, 36, 3.5)}</div>`).join("") || empty("No roles waiting", "check")}
    </div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("bell")}Interviews & alerts</div></div><div class="card-b list">
      ${o.upcoming.map((i) => `<div class="li click" onclick="Drawer.open(${i.vacancy_id})"><div class="feed-dot" style="color:var(--mint)">${icon("cal")}</div><div class="li-main"><div class="li-t">${esc(i.company)} · ${esc(i.stage.replace("_", " "))}</div><div class="li-s">${fmtDate(i.scheduled_at)} · ${esc(i.format || "")}</div></div><span class="chip mint">${ago(i.scheduled_at)}</span></div>`).join("")}
      ${o.alerts.map((c) => `<div class="li click" onclick="${c.vacancy_id ? `Drawer.open(${c.vacancy_id})` : "location.hash='inbox'"}"><div class="feed-dot" style="color:var(--amber)">${icon("mail")}</div><div class="li-main"><div class="li-t">${esc(c.subject)}</div><div class="li-s">${esc(c.company || c.from_addr)} · ${ago(c.received_at)}</div></div></div>`).join("")}
      ${!o.upcoming.length && !o.alerts.length ? empty("No interviews or urgent mail", "bell") : ""}
    </div></div>
  </div>
  <div class="card mt"><div class="card-h"><div class="card-t">${icon("bot")}Agent activity</div><span class="card-sub">Live log from all sub-agents</span></div><div class="card-b list feed">
    ${o.events.map((e) => `<div class="li"><div class="feed-dot" style="color:${e.agent === "you" ? "var(--orange-text)" : "var(--brand)"}">${icon(e.agent === "you" ? "users" : "bot")}</div><div class="li-main"><div class="small"><b>${esc(e.agent)}</b> <span class="muted">${esc(e.message)}</span>${e.company ? ` <span class="faint">· ${esc(e.company)}</span>` : ""}</div></div><time>${ago(e.created_at)}</time></div>`).join("") || empty("No activity yet. Run a scout to begin.", "bot")}
  </div></div>`;
};

/* ---------- Queue ---------- */
const ACTION_WHO = { run_scout: "Job scout", run_sources: "Source scout", check_inbox: "Inbox monitor", evaluate: "Fit analyzer", tailor: "CV tailor",
  prepare_application: "Application agent", fill_answers: "Application agent", prep_interview: "Interview prep", report: "Tracking & reporting", custom: "Orchestrator", autopilot: "Autopilot" };
const ACTION_WHAT = { ...ACTION_LABEL, fill_answers: "Fill approved answers into form" };
VIEWS.queue = async () => {
  const [a, r] = await Promise.all([api("actions"), api("runner")]), items = a.items;
  const open = items.filter((x) => x.status === "queued" || x.status === "running").reverse();
  const past = items.filter((x) => x.status === "done" || x.status === "failed").slice(0, 15);
  const what = (x) => { let p = x.payload; if (p && typeof p === "object" && p.prompt) return p.prompt.slice(0, 140) + (p.prompt.length > 140 ? "…" : ""); if (p && p.period) return p.period + " report"; return ""; };
  const row = (x, live) => `<div class="qitem ${x.status}">
      <div class="qi-main"><div class="row" style="gap:8px"><span class="chip ${x.status === "running" ? "mint" : x.status === "queued" ? "amber" : x.result === "Cancelled by the user" ? "" : x.status === "failed" ? "rose" : "mint"}">${x.status === "running" ? '<span class="spin"></span>Running' : x.status === "queued" ? "Queued" : x.result === "Cancelled by the user" ? "Cancelled" : x.status === "failed" ? "Failed" : "Done"}</span>
        <b>${esc(ACTION_WHAT[x.type] || x.type)}</b>${x.company ? `<span class="muted">· ${esc(x.company)}${x.title ? " · " + esc(x.title) : ""}</span>` : ""}</div>
        <div class="small muted" style="margin-top:4px">${esc(ACTION_WHO[x.type] || "Agent")} · clicked ${ago(x.created_at)}${x.finished_at ? " · finished " + ago(x.finished_at) : ""}</div>
        ${what(x) ? `<div class="small" style="margin-top:4px">${esc(what(x))}</div>` : ""}${!live && x.result ? `<div class="small muted" style="margin-top:4px">→ ${esc(x.result)}</div>` : ""}</div>
      ${x.status === "queued" ? `<button class="btn sm primary" ${r.running ? "disabled" : ""} onclick="Queue.run(${x.id})">${icon("play")}Run</button><button class="btn sm ghost danger" onclick="Queue.cancel(${x.id})">${icon("x")}Cancel</button>` : ""}
      ${x.vacancy_id ? `<button class="btn sm ghost" onclick="Drawer.open(${x.vacancy_id})">Role</button>` : ""}</div>`;
  let banner;
  if (r.running) banner = `<div class="gate run-live">${icon("bot")}<div style="flex:1"><b>Agents are working${r.target ? ` on action #${r.target}` : " through the queue"}.</b> Started ${esc(r.started.slice(9, 11) + ":" + r.started.slice(11, 13))}. Live log below.</div><button class="btn sm danger" onclick="Queue.stop()">Stop</button></div>`;
  else if (r.error === "login") banner = `<div class="gate warn">${icon("warn")}<div style="flex:1"><b>One-time setup: sign the Claude engine in.</b> Open Terminal, paste this, type <span class="mono">/login</span>, sign in with your Claude account in the browser, then type <span class="mono">/exit</span>:
      <div class="cmd mono">${esc(r.login_cmd || "claude")}</div>After that, press Run again.</div><button class="btn sm" onclick="Queue.copy()">Copy command</button></div>`;
  else if (!r.available) banner = `<div class="gate warn">${icon("warn")}<div><b>Claude engine not found on this Mac.</b> Open the Claude desktop app once, then reload.</div></div>`;
  else banner = `<div class="gate">${icon("bolt")}<div style="flex:1"><b>${open.length ? `${open.length} action${open.length > 1 ? "s" : ""} waiting.` : "Nothing waiting."}</b> ${r.auto ? "Auto-run is on: buttons start agents immediately. Use Run here only to retry." : "Run them all, run one, or cancel what you don't want."}${r.error && r.error !== "login" ? ` <span style="color:var(--rose)">Last run ended with ${esc(r.error)}.</span>` : ""}</div>
      ${open.length ? `<button class="btn primary" onclick="Queue.run()">${icon("play")}Run all now</button>` : ""}</div>`;
  return `${banner}
    ${r.running || r.log ? `<div class="card"><div class="card-h"><div class="card-t">${icon("bot")}${r.running ? "Live run log" : "Last run log"}</div><span class="card-sub">${r.running ? "updates every 3 s" : r.finished ? "finished " + esc(r.finished) : ""}</span></div><div class="card-b"><pre class="runlog" id="runlog">${esc(r.log || "")}</pre></div></div>` : ""}
    <div class="card mt"><div class="card-h"><div class="card-t">${icon("bolt")}Waiting to run · ${open.length}</div><span class="card-sub">Oldest first, in the order agents will take them</span></div>
      <div class="card-b">${open.map((x) => row(x, true)).join("") || empty("Queue is empty. Buttons across the dashboard add work here.", "check")}</div></div>
    <div class="card mt"><div class="card-h"><div class="card-t">${icon("check")}Recently finished</div></div>
      <div class="card-b">${past.map((x) => row(x, false)).join("") || empty("Nothing has run yet", "bot")}</div></div>`;
};
VIEWS.queue_after = () => {
  const el = $("#runlog"); if (el) el.scrollTop = el.scrollHeight;
  clearTimeout(Queue.timer);
  Queue.timer = setTimeout(async () => {
    if (route() !== "queue") return;
    try { const r = await api("runner"); if (r.running || Queue.wasRunning) { Queue.wasRunning = r.running; render(); } else Queue.timer = setTimeout(VIEWS.queue_after, 3000); } catch (e) {}
  }, 3000);
};
const Queue = {
  timer: null, wasRunning: false,
  async run(id) {
    try { await api("run", id ? { action_id: id } : {}); Queue.wasRunning = true; toast(id ? `Running action #${id}` : "Agents started on the queue"); render(); }
    catch (e) { toast(e.message, true); render(); }
  },
  async stop() { if (confirm("Stop the running agents?")) { await api("run/stop", {}); toast("Stopping…"); setTimeout(render, 1500); } },
  async cancel(id) {
    try { await api(`action/${id}/cancel`, {}); toast("Cancelled"); render(); } catch (e) { toast(e.message, true); }
  },
  async copy() { const r = await api("runner"); navigator.clipboard?.writeText(r.login_cmd || "claude"); toast("Command copied · paste it in Terminal"); },
};


/* ---------- Autopilot ---------- */
const Autopilot = {
  strip(o) {
    const r = o.last_run, ap = o.autopilot || {};
    const st = r ? (r.finished ? `${fmtDate(r.started)} · ${r.found} found · <b>${r.new} new</b> · ${r.tailored} tailored · ${r.notified} alerts${r.error ? ` · <span style="color:var(--rose)">error</span>` : ""}` : `running since ${fmtDate(r.started)}`) : "No run yet";
    return `<div class="gate" style="margin-bottom:18px">${icon("radar")}<div style="flex:1"><b>Autopilot ${ap.enabled ? "on" : "off"}</b>${ap.enabled ? ` · ${(ap.schedule || []).join(" & ")} · alerts at fit ≥ ${ap.tailor_threshold}` : ""}<div class="small muted">Last run: ${st}</div></div>
      <button class="btn sm" onclick="Autopilot.run()">${icon("play")}Run now</button><a class="btn sm ghost" href="#settings">Settings</a></div>`;
  },
  card(ap) {
    const runs = ap.runs || [];
    return `<div class="card"><div class="card-h"><div class="card-t">${icon("radar")}Autopilot</div><span class="card-sub">${ap.enabled ? `Next run ${esc(ap.next_run || "—")} (${esc(USER.timezone || "local time")})` : "Off"}${ap.busy ? " · running now" : ""}</span></div>
      <div class="card-b"><div class="ap-grid">
        <label class="ap-f"><span>Status</span><select class="input" id="ap-enabled"><option value="1" ${ap.enabled ? "selected" : ""}>On</option><option value="0" ${!ap.enabled ? "selected" : ""}>Off</option></select></label>
        <label class="ap-f"><span>Run times (${esc(USER.timezone || "local time")}, comma-separated)</span><input class="input" id="ap-schedule" value="${esc((ap.schedule || []).join(", "))}" placeholder="09:00, 18:00"></label>
        <label class="ap-f"><span>Tailor + alert at fit ≥</span><input class="input" id="ap-threshold" type="number" min="0" max="100" value="${ap.tailor_threshold}"></label>
        <label class="ap-f"><span>Telegram</span><select class="input" id="ap-notify"><option value="per_job" ${ap.notify === "per_job" ? "selected" : ""}>One message per job</option><option value="digest" ${ap.notify === "digest" ? "selected" : ""}>One digest per run</option></select></label>
        <label class="ap-f"><span>Max new roles per run</span><input class="input" id="ap-max" type="number" min="1" max="50" value="${ap.max_new_per_run}"></label>
      </div>
      <div class="small" id="ap-err" style="color:var(--rose);min-height:18px;margin-top:6px"></div>
      <div class="row"><button class="btn primary" onclick="Autopilot.save()">${icon("check")}Save autopilot</button><button class="btn" onclick="Autopilot.run()">${icon("play")}Run now</button>
        <span class="small muted">Sources: everything active on the <a href="#sources">Sources</a> page. Autopilot never applies or fills forms.</span></div>
      ${runs.length ? `<table class="mt"><thead><tr><th>Run</th><th>Found</th><th>New</th><th>Closed</th><th>Tailored</th><th>Alerts</th><th>Result</th></tr></thead><tbody>
        ${runs.map((r) => `<tr><td class="small">${fmtDate(r.started)}</td><td>${r.found}</td><td><b>${r.new}</b></td><td>${r.closed}</td><td>${r.tailored}</td><td>${r.notified}</td><td class="small ${r.error ? "" : "muted"}" style="${r.error ? "color:var(--rose)" : ""}">${esc(r.error || r.summary || (r.finished ? "" : "running…"))}</td></tr>`).join("")}</tbody></table>` : `<div class="small muted mt">No autopilot runs yet.</div>`}
      </div></div>`;
  },
  async save() {
    const err = $("#ap-err"); err.textContent = "";
    const schedule = $("#ap-schedule").value.split(",").map((x) => x.trim()).filter(Boolean);
    if (!schedule.length || schedule.some((t) => !/^\d{1,2}:\d{2}$/.test(t))) { err.textContent = "Enter run times as HH:MM, separated by commas (e.g. 09:00, 18:00)."; return; }
    const th = +$("#ap-threshold").value;
    if (!(th >= 0 && th <= 100)) { err.textContent = "Threshold must be between 0 and 100."; return; }
    try {
      await api("autopilot", { enabled: $("#ap-enabled").value === "1", schedule, tailor_threshold: th, notify: $("#ap-notify").value, max_new_per_run: +$("#ap-max").value || 15 });
      toast("Autopilot saved"); render();
    } catch (e) { err.textContent = e.message; }
  },
  async run() {
    try { const r = await api("autopilot/run", {}); toast(r.already ? "Autopilot is already running" : "Autopilot started", false, r.already ? null : { href: "#queue", text: "live log" }); render(); } catch (e) { toast(e.message, true); }
  },
};

/* ---------- Pipeline ---------- */
const COLS = [["discovered", "Discovered"], ["evaluated", "Evaluated"], ["approved", "Approved"], ["tailored", "Tailored"], ["ready", "Ready"], ["applied", "Applied"], ["interview", "Interview"], ["offer", "Offer"], ["rejected", "Closed"]];
VIEWS.pipeline = async () => {
  const all = (await api("pipeline")).filter((v) => !(v.status === "closed" && v.company === "Archived Co"));
  state.pipe = all;
  const f = state.pipeFilter;
  const rows = all.filter((v) => f === "all" || String(v.location_priority) === f);
  const filt = [["all", "All"], ["1", "Remote"], ["2", "Relocation"], ["3", USER.home_label]];
  return `<div class="row between wrap filters"><div class="seg">${filt.map(([k, l]) => `<button class="${f === k ? "on" : ""}" onclick="state.pipeFilter='${k}';render()">${l}</button>`).join("")}</div>
    <span class="small muted">${rows.length} roles · drag cards to change status</span></div>
  <div class="kanban">${COLS.map(([s, label]) => {
    const items = rows.filter((v) => (s === "rejected" ? ["rejected", "closed", "skipped"].includes(v.status) : v.status === s));
    return `<div class="col" data-status="${s}"><div class="col-h"><span>${label}</span><span class="chip">${items.length}</span></div>
      ${items.map((v) => `<div class="kcard" draggable="true" data-id="${v.id}" onclick="Drawer.open(${v.id})">
        <div class="co">${logo(v.company, "")}<span>${esc(v.company)}</span></div><div class="ti">${esc(v.title)}</div>
        <div class="row between"><div class="row wrap" style="gap:5px">${newChip(v)}${prioChip(v.location_priority)}${verdictChip(v.verdict)}${riskChip(v.risk)}${fitChip(v)}</div>${ring(shownScore(v, v.fit_score), 30, 3)}</div></div>`).join("")}</div>`;
  }).join("")}</div>`;
};
VIEWS.pipeline_after = () => {
  document.querySelectorAll(".kcard").forEach((c) => {
    c.addEventListener("dragstart", (e) => { c.classList.add("dragging"); e.dataTransfer.setData("text/plain", c.dataset.id); });
    c.addEventListener("dragend", () => c.classList.remove("dragging"));
  });
  document.querySelectorAll(".col").forEach((col) => {
    col.addEventListener("dragover", (e) => { e.preventDefault(); col.classList.add("over"); });
    col.addEventListener("dragleave", () => col.classList.remove("over"));
    col.addEventListener("drop", async (e) => {
      e.preventDefault(); col.classList.remove("over");
      const id = e.dataTransfer.getData("text/plain");
      try { await api("status", { vacancy_id: +id, status: col.dataset.status }); toast("Status updated"); render(); } catch (er) { toast(er.message, true); }
    });
  });
};

/* ---------- Two Piles ---------- */
const KIND_IC = { approve_apply: "shield", question: "spark", screening: "file", submit: "send", follow_up: "mail", prep: "mic", mock: "mic", strategy: "trend", scout: "radar", tailor: "file", review_docs: "file", other: "bolt" };
VIEWS.piles = async () => {
  const tasks = await api("tasks");
  const ag = tasks.filter((t) => t.pile === "agent"), tg = tasks.filter((t) => t.pile === "together");
  const card = (t) => `<div class="task p${t.priority}" id="task-${t.id}">
    <div class="row between"><div class="row" style="gap:6px"><span class="chip ${t.pile === "agent" ? "violet" : "amber"}">${icon(KIND_IC[t.kind] || "bolt")}${esc(t.kind.replace("_", " "))}</span>
      ${t.status === "in_progress" ? `<span class="chip mint"><span class="spin"></span>Working</span>` : ""}</div>
      <span class="small faint">${t.due_at ? "due " + ago(t.due_at) : ago(t.created_at)}</span></div>
    <div class="task-t">${esc(t.title)}</div>
    ${t.company ? `<div class="small muted" style="cursor:pointer" onclick="Drawer.open(${t.vacancy_id})">${esc(t.company)} · ${esc(t.vacancy_title || "")} →</div>` : ""}
    ${t.detail ? `<div class="small muted" style="margin-top:6px">${esc(t.detail)}</div>` : ""}
    <div class="task-a">
      ${t.pile === "together" ? `
        ${["question", "screening", "strategy"].includes(t.kind) ? `<button class="btn sm primary" onclick="Piles.answer(${t.id})">${icon("send")}Answer</button>` : ""}
        ${t.kind === "approve_apply" && t.vacancy_id ? `<button class="btn sm success" onclick="decide(${t.vacancy_id},'approved')">${icon("check")}Approve</button><button class="btn sm" onclick="Drawer.open(${t.vacancy_id})">Review</button>` : ""}
        ${t.kind === "mock" ? `<button class="btn sm primary" onclick="Piles.copy('/prep ${t.vacancy_id} mock')">${icon("play")}Start mock</button>` : ""}
        ${t.kind === "submit" ? `<button class="btn sm primary" onclick="location.hash='approvals'">${icon("shield")}Review</button>` : ""}
        ${t.kind === "review_docs" && t.vacancy_id ? `<button class="btn sm primary" onclick="Drawer.open(${t.vacancy_id},'cv')">${icon("file")}Review CV</button>` : ""}
        <button class="btn sm" onclick="taskUpdate(${t.id},{status:'done'},'Marked done')">${icon("check")}Done</button>
        <button class="btn sm ghost" onclick="taskUpdate(${t.id},{pile:'agent',run:true},'Handed to agents')">${icon("swap")}Give to agent</button>`
      : `
        <button class="btn sm primary" onclick="taskUpdate(${t.id},{status:'in_progress',run:true},'Agent started')">${icon("play")}Run now</button>
        <button class="btn sm ghost" onclick="taskUpdate(${t.id},{pile:'together'},'Moved to Together')">${icon("swap")}Do together</button>`}
      <button class="btn sm ghost icon" title="Dismiss" onclick="taskUpdate(${t.id},{status:'dismissed'},'Dismissed')">${icon("x")}</button>
    </div></div>`;
  return `<div class="grid g-2e">
    <div class="card pile"><div class="pile-h"><div class="pile-ic" style="color:var(--accent-2)">${icon("bot")}</div>
      <div><div class="card-t">Agent does it</div><div class="card-sub">${ag.length} tasks · ${ag.filter((t) => t.status === "in_progress").length} running</div></div>
      <button class="btn sm" style="margin-left:auto" onclick="act('report',null,{period:'daily'})">${icon("chart")}Daily report</button></div>
      <div class="pile-b">${ag.map(card).join("") || empty("Agents have nothing queued", "bot")}</div></div>
    <div class="card pile"><div class="pile-h"><div class="pile-ic" style="color:var(--amber)">${icon("users")}</div>
      <div><div class="card-t">Together</div><div class="card-sub">${tg.length} items need your input</div></div></div>
      <div class="pile-b">${tg.map(card).join("") || empty("Nothing needs you", "check")}</div></div></div>`;
};
const Piles = {
  answer(id) {
    const el = $("#task-" + id);
    if ($("textarea", el)) return;
    el.insertAdjacentHTML("beforeend", `<textarea class="input" placeholder="Your answer. If it confirms experience, the agent adds it to your experience bank and re-scores."></textarea>
      <div class="task-a"><button class="btn sm primary">${icon("send")}Send to agent</button></div>`);
    const ta = $("textarea", el); ta.focus();
    el.lastElementChild.firstElementChild.onclick = () => ta.value.trim() && taskUpdate(id, { answer: ta.value.trim(), status: "done" }, "Answer saved · agent will update");
  },
  copy(cmd) { navigator.clipboard?.writeText(cmd); toast(`Copied ${cmd} · paste in Claude Code`); },
};

/* ---------- Answer agent questions in place ---------- */
const Questions = {
  items: [],
  box(vid, list, title) {
    if (!(list || []).length) return "";
    return `<div class="qbox"><b style="color:var(--accent-2)">${icon("spark")} ${title}</b>${list.map((q) => {
      const i = Questions.items.push({ vid, q: qText(q), task: q && q.task_id }) - 1;
      return `<div class="qa" id="qa-${i}"><div class="qa-q">${esc(qText(q))}</div>
        <div class="qa-row"><textarea class="input" rows="2" placeholder="Type your answer. Saying 'no' is fine too."></textarea>
        <button class="btn sm primary" onclick="Questions.send(${i})">Send</button></div></div>`;
    }).join("")}<div class="small muted" style="margin-top:6px">Answers go to your experience bank and the role is re-scored automatically.</div></div>`;
  },
  async send(i) {
    const it = Questions.items[i], el = $("#qa-" + i), text = $("textarea", el).value.trim();
    if (!text) return toast("Type an answer first", true);
    try {
      await api("answer", { vacancy_id: it.vid, question: it.q, task_id: it.task, answer: text });
      el.innerHTML = `<div class="qa-q">${esc(it.q)}</div><div class="small" style="color:var(--mint);font-weight:600">✓ Answered: ${esc(text)}</div>`;
      toast("Answer saved · re-scoring started"); refreshMeta();
    } catch (e) { toast(e.message, true); }
  },
};

/* ---------- Approvals ---------- */
VIEWS.approvals = async () => {
  const a = await api("approvals");
  return `<div class="gate">${icon("shield")}<div><b style="color:var(--text)">Approval gates are on.</b> Nothing is applied for, answered, or submitted without you. Agents fill forms with what you approve here; you press Apply on the form yourself.</div></div>
  <div class="row between" style="margin:6px 0 12px"><div class="card-t">${icon("target")}Decide · ${a.decide.length}</div></div>
  <div class="stack">${a.decide.map((v) => `<div class="card decide">
      ${ring(shownScore(v, v.fit_score), 64, 5, true)}
      <div style="min-width:0"><div class="row wrap" style="gap:6px">${verdictChip(v.verdict)}${prioChip(v.location_priority)}${riskChip(v.risk)}${fitChip(v)}${v.eligibility && v.eligibility !== "eligible" ? `<span class="chip rose">${esc(v.eligibility)}</span>` : ""}</div>
        <div style="font-size:16px;font-weight:600;margin-top:8px;letter-spacing:-.01em">${esc(v.title)}</div><div class="muted small">${esc(v.company)} · ${esc(v.location || "")}</div>
        <ul class="reasons">${(v.top_reasons || []).map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
        ${Questions.box(v.id, v.open_questions, "Before deciding, the agent asks")}</div>
      <div class="decide-a"><button class="btn success" onclick="decide(${v.id},'approved')">${icon("check")}Approve & tailor</button>
        <button class="btn" onclick="Drawer.open(${v.id})">${icon("file")}Full matrix</button>
        <button class="btn ghost" onclick="decide(${v.id},'maybe')">Maybe</button>
        <button class="btn danger" onclick="decide(${v.id},'rejected')">${icon("x")}Skip</button></div></div>`).join("") || `<div class="card card-b">${empty("No roles waiting for a decision", "check")}</div>`}</div>
  <div class="row between" style="margin:26px 0 12px"><div class="card-t">${icon("send")}Ready to submit · ${a.submit.length}</div></div>
  <div class="stack">${a.submit.map((s) => `<div class="card"><div class="card-h"><div class="row">${logo(s.company)}<div><div class="card-t">${esc(s.title)}</div><div class="card-sub">${esc(s.company)} · ${esc(s.next_action || "form filled, stopped before submit")}</div></div></div>
      <a class="btn sm" href="${esc(s.url)}" target="_blank">${icon("ext")}Posting</a></div>
      <div class="card-b"><table><thead><tr><th>Screening question</th><th>Proposed answer</th></tr></thead><tbody>
        ${(s.screening_answers || []).map(Approvals.norm).map((q, i) => `<tr><td class="small">${esc(q.q)}</td><td><input class="input" data-app="${s.id}" data-i="${i}" data-q="${esc(q.q)}" value="${esc(q.ask ? "" : q.a)}" placeholder="${q.ask ? "Your answer" : ""}" style="${q.ask ? "border-color:var(--orange)" : ""}"></td></tr>`).join("") || '<tr><td colspan="2" class="small muted">No screening questions on this form.</td></tr>'}
      </tbody></table>
      ${Approvals.steps(s)}</div></div>`).join("") || `<div class="card card-b">${empty("No applications awaiting submit", "send")}</div>`}</div>`;
};
const Approvals = {
  async approve(id) {
    const inputs = [...document.querySelectorAll(`input[data-app="${id}"]`)];
    if (inputs.some((i) => !i.value.trim())) return toast("Fill every answer first", true);
    const qs = inputs.map((i) => ({ q: i.closest("tr").firstElementChild.textContent, a: i.value.trim() }));
    try { await api("application/" + id, { screening_answers: qs, approve: true }); toast("Answers approved · the agent will put them into the form, then you press Apply"); render(); } catch (e) { toast(e.message, true); }
  },
  norm(x) { const q = x.q || x.question || "", a = x.a ?? x.proposed_answer ?? ""; return { q, a, ask: !a || String(a).toUpperCase().startsWith("ASK") }; },
  steps(s) {
    const form = s.apply_url || s.url, filling = (s.next_action || "").startsWith("Agent is filling");
    return `<div class="steps">
      <div class="step"><span class="n">1</span><div><b>Check the answers</b><div class="small muted">Edit any value above.</div></div>
        <button class="btn sm" onclick="Approvals.approve(${s.id})">${icon("check")}${filling ? "Re-send answers" : "Approve answers"}</button></div>
      <div class="step"><span class="n">2</span><div><b>Open the filled form & press Apply</b><div class="small muted">It's open in Chrome (Claude tab group). If you closed it, this link opens the form again.</div></div>
        <a class="btn sm primary" href="${esc(form)}" target="_blank">${icon("ext")}Open form</a></div>
      <div class="step"><span class="n">3</span><div><b>Done? Mark it submitted</b><div class="small muted">Starts the 7-day follow-up and inbox tracking.</div></div>
        <button class="btn sm success" onclick="Approvals.submitted(${s.id})">${icon("send")}I've submitted</button></div>
      <div class="row" style="justify-content:flex-end"><button class="btn sm ghost danger" onclick="Approvals.reject(${s.id})">Withdraw</button></div>
    </div>`;
  },
  async submitted(id) {
    if (!confirm("Mark this application as submitted?")) return;
    try { await api("application/" + id, { submitted: true }); toast("Marked submitted · follow-up set for 7 days"); render(); if ($("#drawer").classList.contains("on")) Drawer.open(Drawer.id, "cv"); } catch (e) { toast(e.message, true); }
  },
  async reject(id) { if (confirm("Withdraw this application?")) { await api("application/" + id, { reject: true }); toast("Withdrawn"); render(); } },
};

/* ---------- Interviews ---------- */
VIEWS.interviews = async () => {
  const list = await api("interviews");
  const STAGES = ["screening", "hiring_manager", "technical", "panel", "final"];
  const byVac = {};
  list.forEach((i) => (byVac[i.vacancy_id] ||= { ...i, stages: [] }).stages.push(i));
  const vs = Object.values(byVac);
  return vs.map((v) => {
    const next = v.stages.find((s) => s.outcome === "pending");
    return `<div class="card" style="margin-bottom:16px"><div class="card-h"><div class="row">${logo(v.company)}<div><div class="card-t">${esc(v.title)}</div><div class="card-sub">${esc(v.company)}</div></div></div>
      <div class="row"><button class="btn sm" onclick="act('prep_interview',${v.vacancy_id})">${icon("spark")}Generate prep</button><button class="btn sm primary" onclick="Piles.copy('/prep ${v.vacancy_id} mock')">${icon("play")}Start mock</button></div></div>
      <div class="card-b"><div class="row" style="gap:0;margin:8px 0 18px">${STAGES.map((st, i) => {
        const s = v.stages.find((x) => x.stage === st);
        const col = !s ? "var(--faint)" : s.outcome === "passed" ? "var(--mint)" : s.outcome === "failed" ? "var(--rose)" : "var(--accent)";
        return `<div style="flex:1;text-align:center;position:relative">${i ? `<div style="position:absolute;top:9px;right:50%;width:100%;height:2px;background:${s ? col : "var(--track)"}"></div>` : ""}
          <div style="position:relative;width:20px;height:20px;border-radius:50%;margin:0 auto;background:${s ? col : "var(--sunk)"};box-shadow:0 0 0 4px var(--bg)${s && s.outcome === "pending" ? "" : ""}"></div>
          <div class="small" style="margin-top:8px;color:${s ? "var(--text)" : "var(--faint)"}">${st.replace("_", " ")}</div></div>`;
      }).join("")}</div>
      ${next ? `<div class="meta"><div><span>Next stage</span><b>${esc(next.stage.replace("_", " "))}</b></div><div><span>When</span><b>${fmtDate(next.scheduled_at)}</b></div><div><span>Format</span><b>${esc(next.format || "—")}</b></div></div>` : ""}
      ${v.prep_path ? `<div class="mt"><a href="/file?path=${encodeURIComponent(v.prep_path)}" target="_blank">${icon("file")} Prep pack</a></div>` : ""}</div></div>`;
  }).join("") || `<div class="card card-b">${empty("No interviews yet. Invitations detected in Gmail appear here automatically.", "mic")}</div>`;
};

/* ---------- Inbox ---------- */
VIEWS.inbox = async () => {
  const list = await api("inbox");
  return `<div class="card"><div class="card-h"><div class="card-t">${icon("inbox")}Employer communications</div><button class="btn sm" onclick="act('check_inbox')">${icon("mail")}Check now</button></div>
    <div class="card-b">${list.length ? `<table><thead><tr><th>From</th><th>Subject</th><th>Type</th><th>Role</th><th>Received</th></tr></thead><tbody>
    ${list.map((c) => `<tr style="cursor:pointer" onclick="${c.vacancy_id ? `Drawer.open(${c.vacancy_id})` : ""}"><td class="small">${esc(c.from_addr)}</td><td><div style="font-weight:550">${esc(c.subject)}</div><div class="small muted">${esc(c.snippet || "")}</div></td>
      <td><span class="chip ${CLASS[c.classification]?.[1] || ""}">${CLASS[c.classification]?.[0] || "—"}</span>${c.importance === "urgent" ? ' <span class="chip rose">Urgent</span>' : ""}</td>
      <td class="small">${esc(c.company || "Unmatched")}</td><td class="small muted">${ago(c.received_at)}</td></tr>`).join("")}</tbody></table>` : empty("No employer email yet. Connect Gmail (see README) and click Check now.", "mail")}</div></div>`;
};

/* ---------- Insights ---------- */
VIEWS.insights = async () => {
  const s = await api("insights");
  const bands = ["85+", "75–84", "60–74", "<60"].map((b) => ({ b, n: s.score_bands.find((x) => x.band === b)?.n || 0 }));
  const bmax = Math.max(1, ...bands.map((x) => x.n));
  const tbl = (rows, label) => `<table><thead><tr><th>${label}</th><th>Found</th><th>Applied</th><th>Interviews</th><th style="width:30%">Yield</th></tr></thead><tbody>
    ${rows.map((r) => `<tr><td>${esc(r.k)}</td><td>${r.total}</td><td>${r.applied}</td><td>${r.interviews}</td><td><div class="bar thin mint"><span style="width:${r.total ? Math.min(100, ((r.applied + r.interviews * 2) / r.total) * 300) : 0}%"></span></div></td></tr>`).join("")}</tbody></table>`;
  const recs = s.report?.recommendations || [];
  const oc = Object.fromEntries(s.outcomes.map((o) => [o.k, o.n]));
  return `${Team.render(s)}
  <div class="grid g-2"><div class="card"><div class="card-h"><div class="card-t">${icon("target")}Conversion funnel</div><span class="card-sub">Step-to-step conversion</span></div><div class="card-b">${funnelBars(s.funnel)}</div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("layers")}Outcomes</div></div><div class="card-b">${donut([
      { label: "Active", n: (oc.evaluated || 0) + (oc.approved || 0) + (oc.tailored || 0) + (oc.ready || 0) + (oc.applied || 0), color: "var(--accent)" },
      { label: "Interview", n: (oc.interview || 0) + (oc.offer || 0), color: "var(--mint)" },
      { label: "Rejected", n: oc.rejected || 0, color: "var(--rose)" },
      { label: "Skipped", n: oc.skipped || 0, color: "var(--faint)" }])}</div></div></div>
  <div class="card mt"><div class="card-h"><div class="card-t">${icon("spark")}Strategy recommendations</div><span class="card-sub">From the latest ${esc(s.report?.period || "")} report</span></div>
    <div class="card-b grid g-3">${recs.map((r) => `<div class="task"><div class="task-t">${esc(r.title)}</div><div class="small muted">${esc(r.detail)}</div>
      <div class="small" style="margin-top:8px;color:var(--accent-2)">→ ${esc(r.change)}</div>
      <div class="task-a"><button class="btn sm primary" onclick="act('custom',null,{prompt:${esc(JSON.stringify("The user approved this recommendation: " + r.title + ". Apply: " + r.change + ". Show the config diff."))}})">${icon("check")}Apply suggestion</button></div></div>`).join("") || empty("Run a weekly report to get recommendations", "trend")}</div></div>
  <div class="grid g-2e mt">
    <div class="card"><div class="card-h"><div class="card-t">${icon("globe")}By source</div></div><div class="card-b">${tbl(s.by_source, "Source")}</div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("radar")}By location priority</div></div><div class="card-b">${tbl(s.by_priority, "Priority")}</div></div></div>
  <div class="grid g-3 mt">
    <div class="card"><div class="card-h"><div class="card-t">${icon("chart")}Score distribution</div></div><div class="card-b"><div class="row" style="align-items:flex-end;height:150px;gap:14px">
      ${bands.map((x) => `<div style="flex:1;text-align:center"><div class="small" style="font-weight:600">${x.n}</div><div style="height:${(x.n / bmax) * 110}px;min-height:3px;margin-top:6px;border-radius:4px 4px 0 0;border:1.5px solid var(--ink);background:${x.b === "85+" || x.b === "75–84" ? "var(--mint)" : "var(--sunk)"}"></div><div class="small muted" style="margin-top:6px">${x.b}</div></div>`).join("")}</div></div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("warn")}Most common gaps</div></div><div class="card-b">
      ${s.top_gaps.map((g) => `<div class="funnel-row" style="grid-template-columns:1fr 70px 24px"><span class="lab small">${esc(g.gap)}</span><div class="bar thin"><span style="width:${(g.n / s.top_gaps[0].n) * 100}%"></span></div><span class="n small">${g.n}</span></div>`).join("") || empty("No gaps recorded yet", "check")}</div></div>
    <div class="card"><div class="card-h"><div class="card-t">${icon("file")}Lessons learned</div></div><div class="card-b list">
      ${s.lessons.map((l) => `<div class="li"><div class="li-main"><div class="small" style="font-weight:550">${esc(l.lesson || l.feedback)}</div><div class="li-s">${esc(l.company || "")} · ${esc(l.source)}</div></div></div>`).join("") || empty("Feedback appears here", "file")}</div></div></div>`;
};

/* ---------- Team orchestration (Insights) ---------- */
const Team = {
  FLOW: [
    { id: "source-scout", name: "Source scout", role: "Finds and scores job boards, career pages, Telegram channels", types: ["run_sources"] },
    { id: "job-scout", name: "Job scout", role: "Pulls new roles from every source, filters and dedupes", types: ["run_scout"] },
    { id: "fit-analyzer", name: "Fit analyzer", role: "Requirement matrix, score and verdict against your CV", types: ["evaluate"] },
    { gate: "approve_apply", name: "You · approve", role: "Decide which roles to pursue" },
    { id: "cv-tailor", name: "CV tailor", role: "Evidence-only CV and cover letter per role", types: ["tailor"] },
    { id: "application-agent", name: "Application agent", role: "Fills the form, stops before submit", types: ["prepare_application"] },
    { gate: "submit", name: "You · submit", role: "Final check and submit" },
    { id: "inbox-monitor", name: "Inbox monitor", role: "Reads Gmail replies, updates status, alerts", types: ["check_inbox"] },
    { id: "interview-prep", name: "Interview prep", role: "Research, STAR stories, mock interviews", types: ["prep_interview"] },
  ],
  state(a, s) {
    const act = s.active_actions || [];
    if (act.some((x) => a.types.includes(x.type) && x.status === "running")) return ["running", "mint", "Working"];
    if (act.some((x) => a.types.includes(x.type))) return ["queued", "amber", "Queued"];
    return ["idle", "", "Idle"];
  },
  node(a, i, s) {
    const num = String(i + 1).padStart(2, "0");
    if (a.gate) {
      const n = (s.gates || {})[a.gate] || 0;
      return `<div class="agent-node gate-node"><div class="an-top"><span class="an-num">${num}</span><span class="chip ${n ? "amber" : ""}">${n ? n + " waiting" : "clear"}</span></div>
        <div class="an-name">${a.name}</div><div class="an-role">${a.role}</div>
        <div class="an-meta">${a.gate === "submit" ? '<a href="#approvals">Open approvals →</a>' : '<a href="#approvals">Review roles →</a>'}</div></div>`;
    }
    const d = (s.agents || {})[a.id] || {}, [st, cls, label] = Team.state(a, s);
    return `<div class="agent-node ${st}"><div class="an-top"><span class="an-num">${num}</span><span class="chip ${cls}">${st === "running" ? '<span class="spin"></span>' : ""}${label}</span></div>
      <div class="an-name">${a.name}</div><div class="an-role">${a.role}</div>
      <div class="an-meta"><b>${d.runs || 0}</b> logged · ${d.last ? ago(d.last) : "not run yet"}</div>
      ${d.message ? `<div class="an-last" title="${esc(d.message)}">“${esc(d.message)}”</div>` : ""}</div>`;
  },
  render(s) {
    const tr = (s.agents || {})["tracking-reporting"] || {}, act = s.active_actions || [];
    const running = act.filter((x) => x.status === "running").length, queued = act.length - running;
    const trState = Team.state({ types: ["report"] }, s);
    return `<div class="card team"><div class="card-h"><div class="card-t">${icon("users")}Team orchestration</div>
        <span class="card-sub">${running ? running + " working · " : ""}${queued ? queued + " queued · " : ""}8 agents · 2 approval gates</span></div>
      <div class="card-b">
        <div class="orch"><div><div class="orch-k">Orchestrator · AGENT.md</div><div class="orch-v">Routes every task, enforces approval gates, keeps one shared database</div></div>
          <button class="btn sm" onclick="act('report',null,{period:'daily'})">Run daily report</button></div>
        <div class="flow">${Team.FLOW.map((a, i) => Team.node(a, i, s)).join("")}</div>
        <div class="overseer"><span class="chip ${trState[1]}">${trState[2]}</span><b>Tracking & reporting</b><span class="muted">watches the whole flow: follow-ups, reports, conversion analysis · ${tr.runs || 0} logged${tr.last ? " · " + ago(tr.last) : ""}</span></div>
      </div></div>`;
  },
};

/* ---------- Sources ---------- */
const SRC_T = { portal: "Portal", company: "Company", career_page: "Career page", telegram: "Telegram", aggregator: "Aggregator", linkedin: "LinkedIn" };
VIEWS.sources = async () => {
  const list = await api("sources");
  const meter = (v, c) => `<div class="row" style="gap:8px"><div class="bar thin ${c}" style="width:70px"><span style="width:${v || 0}%"></span></div><span class="small">${v ?? "—"}</span></div>`;
  return `<div class="card"><div class="card-h"><div class="card-t">${icon("globe")}Source registry · ${list.filter((s) => s.active).length} active</div>
      <div class="row"><button class="btn sm" onclick="Sources.add()">${icon("plus")}Add source</button><button class="btn sm primary" onclick="act('run_sources')">${icon("radar")}Discover & re-score</button></div></div>
    <div class="card-b" id="src-add"></div>
    <div class="card-b" style="padding-top:0">${list.length ? `<table><thead><tr><th>Source</th><th>Type</th><th>Method</th><th>Reliability</th><th>Relevance</th><th>Yield</th><th>Checked</th><th></th></tr></thead><tbody>
    ${list.map((s) => `<tr style="${s.active ? "" : "opacity:.45"}"><td><div style="font-weight:550">${esc(s.name)}</div><div class="small muted"><a href="${esc(s.url)}" target="_blank">${esc(s.url.replace(/^https?:\/\//, ""))}</a></div></td>
      <td><span class="chip ${s.type === "telegram" ? "sky" : s.type === "career_page" ? "violet" : ""}">${SRC_T[s.type] || s.type}</span></td><td class="mono muted">${esc(s.fetch_method || "")}</td>
      <td>${meter(s.reliability, "mint")}</td><td>${meter(s.relevance, "")}</td><td class="small">${s.jobs_relevant}/${s.jobs_found}</td><td class="small muted">${ago(s.last_checked_at) || "never"}</td>
      <td><button class="btn sm ghost" onclick="Sources.toggle(${s.id},${s.active ? 0 : 1})">${s.active ? "Pause" : "Resume"}</button></td></tr>`).join("")}</tbody></table>` : empty("No sources yet. Click Discover & re-score.", "globe")}</div></div>`;
};
const Sources = {
  add() {
    $("#src-add").innerHTML = `<div class="row wrap" style="gap:10px"><input class="input" id="sa-name" placeholder="Name" style="max-width:200px"><input class="input" id="sa-url" placeholder="https://… or t.me/s/channel" style="max-width:340px">
      <select class="input" id="sa-type" style="max-width:150px">${Object.entries(SRC_T).map(([k, v]) => `<option value="${k}">${v}</option>`).join("")}</select>
      <button class="btn primary sm" onclick="Sources.save()">Add & score</button></div>`;
  },
  async save() {
    const name = $("#sa-name").value.trim(), url = $("#sa-url").value.trim();
    if (!name || !url) return toast("Name and URL required", true);
    await api("source", { name, url, type: $("#sa-type").value }); toast("Source added · scoring queued"); render();
  },
  async toggle(id, active) { await api("source/" + id, { active }); render(); },
};

/* ---------- Settings ---------- */
VIEWS.settings = async () => {
  const [p, a, ap] = await Promise.all([api("profile"), api("actions"), api("autopilot")]);
  return `${Autopilot.card(ap)}<div class="grid g-2 mt"><div class="card"><div class="card-h"><div class="card-t">${icon("gear")}Search profile</div><span class="card-sub mono">config/profile.yaml</span></div>
      <div class="card-b"><textarea class="input code-editor" id="profile" spellcheck="false">${esc(p.text)}</textarea>
      <div class="row mt"><button class="btn primary" onclick="Settings.save()">${icon("check")}Save profile</button><span class="small muted">Target roles, priorities and thresholds. Agents read this on every run.</span></div></div></div>
    <div class="stack"><div class="card"><div class="card-h"><div class="card-t">${icon("bot")}Agent runner</div></div><div class="card-b small">
      <p style="margin-top:0">Mode: <span class="chip ${a.runner === "auto" ? "mint" : "amber"}">${a.runner === "auto" ? "Auto" : "Queue"}</span></p>
      <p class="muted">${a.runner === "auto" ? "Auto: every button starts the agents immediately (one run at a time; clicks during a run get a follow-up run)." : 'Manual: buttons add to the Queue; press Run there. Auto-run is off because the server was started with <span class="mono">AUTO_RUN=0</span> or the Claude engine was not found.'}</p></div></div>
      <div class="card"><div class="card-h"><div class="card-t">${icon("bolt")}Recent actions</div></div><div class="card-b list">
      ${a.items.slice(0, 10).map((x) => `<div class="li"><span class="chip ${x.status === "done" ? "mint" : x.status === "failed" ? "rose" : x.status === "running" ? "violet" : "amber"}">${x.status}</span><div class="li-main"><div class="li-t small">${ACTION_LABEL[x.type] || x.type}${x.vacancy_id ? " · #" + x.vacancy_id : ""}</div><div class="li-s">${esc(x.result || "")}</div></div><time class="small faint">${ago(x.created_at)}</time></div>`).join("") || empty("No actions yet", "bolt")}</div></div></div></div>`;
};
const Settings = { async save() { try { await api("profile", { text: $("#profile").value }); toast("Profile saved"); } catch (e) { toast(e.message, true); } } };

/* ---------- Drawer (job detail) ---------- */
const Drawer = {
  tab: "fit", docView: "cv",
  async open(id, tab) {
    this.id = id; this.tab = tab || "fit"; this.docView = "cv";
    $("#drawer").innerHTML = `<div class="dr-b">${empty("Loading…", "spark")}</div>`;
    $("#drawer").classList.add("on"); $("#scrim").classList.add("on");
    this.v = await api("vacancy/" + id);
    if (!tab && this.docs().cv) this.tab = "cv";
    this.draw();
  },
  docs() {
    const d = this.v?.documents || [], latest = (kind, ext) => d.filter((x) => x.kind === kind && x.path.endsWith(ext)).sort((a, b) => b.version - a.version || b.id - a.id)[0];
    return { cv: latest("cv", ".md"), cvDocx: latest("cv", ".docx"), cover: latest("cover_letter", ".md"), coverDocx: latest("cover_letter", ".docx"),
      changes: d.filter((x) => /change-matrix(-v\d+)?\.md$/.test(x.path)).sort((a, b) => b.id - a.id)[0],
      tests: d.filter((x) => /critical-tests(-v\d+)?\.md$/.test(x.path)).sort((a, b) => b.id - a.id)[0] };
  },
  setDoc(k) { this.docView = k; this.draw(); },
  async approveApply(id) {
    try {
      const r = await api("docs-approve", { vacancy_id: id });
      toast(r.queued ? 'CV approved · the agent is filling the form now and will stop before Apply. You get a Telegram alert when it is ready.'
        : `CV approved · application already ${esc(r.state.replace("_", " "))}`);
      this.v = await api("vacancy/" + id); this.draw(); refreshMeta();
    } catch (e) { toast(e.message, true); }
  },
  close() { $("#drawer").classList.remove("on"); $("#scrim").classList.remove("on"); },
  setTab(t) { this.tab = t; this.draw(); },
  draw() {
    const v = this.v, e = v.evaluation || {}, ap = v.application;
    const D = this.docs();
    const tabs = [...(D.cv ? [["cv", "CV & apply"]] : []), ["fit", "Fit matrix"], ["job", "Job"], ["docs", "Documents"], ["timeline", "Timeline"]];
    const btns = [];
    if (!e.id) btns.push(`<button class="btn primary sm" onclick="act('evaluate',${v.id})">${icon("target")}Evaluate</button>`);
    if (e.id && e.user_decision === "pending") btns.push(`<button class="btn success sm" onclick="decide(${v.id},'approved')">${icon("check")}Approve</button><button class="btn danger sm" onclick="decide(${v.id},'rejected')">Skip</button>`);
    if (e.user_decision === "approved") btns.push(`<button class="btn sm" onclick="act('tailor',${v.id})">${icon("file")}Tailor CV</button><button class="btn sm" onclick="act('prepare_application',${v.id})">${icon("send")}Prepare application</button>`);
    if (["interview", "applied"].includes(v.status)) btns.push(`<button class="btn sm" onclick="act('prep_interview',${v.id})">${icon("mic")}Interview prep</button>`);
    if (v.url) btns.push(`<a class="btn sm ghost" href="${esc(v.url)}" target="_blank">${icon("ext")}Posting</a>`);
    let body = "";
    if (this.tab === "fit") {
      body = e.id ? `<div class="row wrap" style="gap:6px;margin-bottom:14px">${(e.top_reasons || []).map((r) => `<span class="chip violet">${esc(r)}</span>`).join("")}</div>
        <table class="matrix"><thead><tr><th>Requirement</th><th>Status</th><th>Evidence</th></tr></thead><tbody>
        ${(e.matrix || []).map((m) => `<tr><td>${esc(m.requirement)}${m.must_have ? ' <span class="chip" style="height:18px">must</span>' : ""}<div class="small muted">${esc(m.note || "")}</div></td><td><span class="st ${m.status}">${m.status}</span></td><td class="mono muted">${esc(m.evidence || "—")}</td></tr>`).join("")}</tbody></table>
        <div class="grid g-3 mt">${[["Strengths", e.strengths, "mint"], ["Gaps", e.gaps, "amber"], ["Risks", e.risks, "rose"]].map(([t, arr, c]) => `<div class="task"><div class="small" style="color:var(--${c});font-weight:600">${t}</div><ul class="reasons">${(arr || []).map((x) => `<li>${esc(x)}</li>`).join("") || '<li class="faint">None</li>'}</ul></div>`).join("")}</div>
        ${Questions.box(v.id, v.questions || e.open_questions, "Agent questions")}`
        : empty("Not evaluated yet", "target");
    } else if (this.tab === "job") {
      body = `<div class="meta">${[["Location", v.location], ["Arrangement", v.work_arrangement], ["Employment", v.employment_type], ["Compensation", v.compensation], ["Sponsorship / relocation", v.sponsorship_relocation], ["Source", v.source_name], ["Published", fmtDate(v.published_at)], ["Discovered", fmtDate(v.discovered_at)], ["Eligibility", e.eligibility]].map(([l, x]) => `<div><span>${l}</span><b>${esc(x || "—")}</b></div>`).join("")}</div>
        <div class="desc mt">${esc(v.description || "No description stored.")}</div>`;
    } else if (this.tab === "cv" && D.cv) {
      const views = [["cv", "CV", D.cv], ["cover", "Cover letter", D.cover], ["changes", "What changed", D.changes], ["tests", "Critical tests", D.tests]].filter((x) => x[2]);
      const cur = (views.find((x) => x[0] === this.docView) || views[0])[2];
      const word = this.docView === "cover" ? D.coverDocx : D.cvDocx;
      const st = ap?.status;
      const stateBox = st === "awaiting_approval" ? `<div class="gate">${icon("send")}<div style="flex:1"><b>Form filled. Press Apply on it yourself.</b><div class="small">${esc(ap.next_action || "")}</div></div>
          <a class="btn sm primary" href="${esc(ap.apply_url || v.url)}" target="_blank">Open form</a><button class="btn sm success" onclick="Approvals.submitted(${ap.id})">I've submitted</button></div>`
        : st === "preparing" ? `<div class="gate">${icon("bot")}<div><b>The agent is preparing your application.</b> You'll get a Telegram message when the form is ready.</div></div>`
        : ["submitted", "in_review", "interview", "offer"].includes(st) ? `<div class="gate">${icon("check")}<div><b>Applied ${fmtDate(ap.applied_at)}.</b> Status: ${esc(st.replace("_", " "))}.</div></div>` : "";
      body = `${stateBox}
        ${(v.questions || []).length ? `<div style="margin-bottom:14px">${Questions.box(v.id, v.questions, `Answer to raise CV fit${v.fit_max ? ` toward ${v.fit_max}` : ""}`)}</div>` : ""}
        <div class="row between wrap" style="margin-bottom:12px"><div class="seg">${views.map(([k, l]) => `<button class="${(views.find((x) => x[0] === this.docView) ? this.docView : views[0][0]) === k ? "on" : ""}" onclick="Drawer.setDoc('${k}')">${l}</button>`).join("")}</div>
          <div class="row" style="gap:8px">
            <a class="btn sm" href="/doc?path=${encodeURIComponent(cur.path)}&print=1" target="_blank">${icon("file")}Download PDF</a>
            ${word && this.docView !== "changes" ? `<a class="btn sm ghost" href="/file?path=${encodeURIComponent(word.path)}">Word file</a>` : ""}
          </div></div>
        <iframe class="docframe" src="/doc?path=${encodeURIComponent(cur.path)}" title="Document preview"></iframe>
        <div class="apply-bar">
          <div class="small muted">Approving lets the application agent fill the form and attach this CV. It always stops before Submit; the final submit is yours.</div>
          ${["awaiting_approval", "submitted", "in_review", "interview", "offer"].includes(st) ? "" : `<button class="btn primary" onclick="Drawer.approveApply(${v.id})">${icon("check")}Approve & apply</button>`}
        </div>`;
    } else if (this.tab === "docs") {
      body = (v.documents.length ? `<div class="list">${v.documents.map((d) => `<div class="li">${icon("file")}<div class="li-main"><div class="li-t">${esc(d.kind.replace("_", " "))} v${d.version}</div><div class="li-s">${esc(d.change_summary || d.path)}</div></div><a class="btn sm" href="/file?path=${encodeURIComponent(d.path)}" target="_blank">Open</a></div>`).join("")}</div>` : empty("No documents yet", "file"))
        + (ap ? `<div class="meta mt"><div><span>Application</span><b>${esc(ap.status)}</b></div><div><span>Applied</span><b>${fmtDate(ap.applied_at)}</b></div><div><span>Next action</span><b>${esc(ap.next_action || "—")}</b></div></div>` : "");
    } else {
      const items = [...v.communications.map((c) => ({ t: c.received_at, mail: true, h: `<b>${esc(c.subject)}</b> <span class="chip ${CLASS[c.classification]?.[1] || ""}">${CLASS[c.classification]?.[0] || ""}</span><div class="small muted">${esc(c.snippet || "")}</div>` })),
        ...v.events.map((x) => ({ t: x.created_at, h: `<span class="small"><b>${esc(x.agent)}</b> <span class="muted">${esc(x.message)}</span></span>` }))].sort((a, b) => (b.t || "").localeCompare(a.t || ""));
      body = items.length ? `<div class="timeline">${items.map((i) => `<div class="tl ${i.mail ? "mail" : ""}">${i.h}<div class="small faint">${fmtDate(i.t)}</div></div>`).join("")}</div>` : empty("No history yet", "cal");
    }
    $("#drawer").innerHTML = `<div class="dr-h"><div class="row between" style="align-items:flex-start"><div class="row" style="gap:14px;align-items:flex-start">${ring(shownScore(v, e.fit_score), 64, 5, true)}
      <div><div class="row wrap" style="gap:6px">${verdictChip(e.verdict)}${prioChip(v.location_priority)}${riskChip(D.tests?.change_summary)}${fitChip(v)}<span class="chip">${esc(v.status)}</span></div>${v.delta_reason ? `<div class="small muted" style="margin-top:4px">Tailored score: ${esc(v.delta_reason)}</div>` : ""}
      <div style="font-size:19px;font-weight:650;letter-spacing:-.02em;margin-top:6px">${esc(v.title)}</div><div class="muted">${esc(v.company)} · ${esc(v.location || "")}</div></div></div>
      <button class="btn icon ghost" onclick="Drawer.close()">${icon("x")}</button></div>
      <div class="row wrap mt" style="gap:8px">${btns.join("")}</div>
      <div class="tabs">${tabs.map(([k, l]) => `<button class="${this.tab === k ? "on" : ""}" onclick="Drawer.setTab('${k}')">${l}</button>`).join("")}</div></div>
      <div class="dr-b">${body}</div>`;
  },
};

/* ---------- Command palette ---------- */
const Palette = {
  items: [], sel: 0,
  base() {
    return [
      ...ROUTES.map((r) => ({ label: "Go to " + r.label, ic: r.ic, k: "View", run: () => (location.hash = r.id) })),
      { label: "Run job scout", ic: "radar", k: "Agent", run: () => act("run_scout") },
      { label: "Check Gmail inbox", ic: "mail", k: "Agent", run: () => act("check_inbox") },
      { label: "Discover & re-score sources", ic: "globe", k: "Agent", run: () => act("run_sources") },
      { label: "Generate daily report", ic: "chart", k: "Agent", run: () => act("report", null, { period: "daily" }) },
      { label: "Generate weekly report", ic: "trend", k: "Agent", run: () => act("report", null, { period: "weekly" }) },
    ];
  },
  async open() {
    $("#palette").classList.add("on"); $("#palette-scrim").classList.add("on");
    const inp = $("#palette-input"); inp.value = ""; inp.focus();
    try { state.pipe = state.pipe || (await api("pipeline")); } catch (e) {}
    this.filter("");
  },
  close() { $("#palette").classList.remove("on"); $("#palette-scrim").classList.remove("on"); },
  filter(q) {
    q = q.toLowerCase();
    const jobs = (state.pipe || []).filter((v) => v.company !== "Archived Co").map((v) => ({ label: `${v.company} · ${v.title}`, ic: "target", k: v.fit_score ? v.fit_score + "" : "Role", run: () => Drawer.open(v.id) }));
    this.items = [...this.base(), ...jobs].filter((i) => i.label.toLowerCase().includes(q)).slice(0, 12);
    this.sel = 0; this.draw();
  },
  draw() { $("#palette-list").innerHTML = this.items.map((i, n) => `<div class="pi ${n === this.sel ? "sel" : ""}" onmousedown="Palette.exec(${n})">${icon(i.ic)}<span>${esc(i.label)}</span><span class="k">${i.k}</span></div>`).join("") || `<div class="empty">No matches</div>`; },
  exec(n) { const i = this.items[n]; this.close(); i && i.run(); },
};
$("#palette-input").addEventListener("input", (e) => Palette.filter(e.target.value));
$("#palette-input").addEventListener("keydown", (e) => {
  if (e.key === "ArrowDown") { Palette.sel = Math.min(Palette.items.length - 1, Palette.sel + 1); Palette.draw(); e.preventDefault(); }
  if (e.key === "ArrowUp") { Palette.sel = Math.max(0, Palette.sel - 1); Palette.draw(); e.preventDefault(); }
  if (e.key === "Enter") Palette.exec(Palette.sel);
});
document.addEventListener("keydown", (e) => {
  if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); $("#palette").classList.contains("on") ? Palette.close() : Palette.open(); }
  if (e.key === "Escape") { Palette.close(); Drawer.close(); }
});

async function loadUser() {
  try { Object.assign(USER, await api("user")); } catch (e) { /* keep defaults */ }
  PRIO[3][0] = USER.home_label || "Home country";
}

hydrateIcons();
loadUser().then(render);
setInterval(refreshMeta, 15000);
