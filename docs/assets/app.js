"use strict";

const I18N = {
  en: {
    title: "Building Energy Insights",
    subtitle: "Hourly load analytics · Jul–Sep 2026 · four simulated facilities",
    synthetic: "Synthetic data", loading: "Loading meter data…",
    loadError: "Could not load data/dashboard.json. Run `python main.py`, then serve the docs/ folder over HTTP.",
    all: "All facilities",
    kTotal: "Total energy", kCost: "Est. cost*", kOff: "Off-hours share", kFlags: "High-load flags",
    kDetect: "Detection precision / recall", kBase: "Base-to-peak", kCool: "Cooling sensitivity",
    hCost: "at SAR 0.25/kWh", hOff: "of energy while closed", hFlags: "hours to review",
    hDetect: "vs injected test spikes", hBase: "night floor ÷ P95 peak", hCool: "kWh per °C above 27 °C",
    hDays: "days", carpetTitle: "Load carpet",
    carpetNote: "Each cell is one hour. Columns are days, rows are hours of the day. Outlined cells are high-load flags.",
    profileTitle: "Average day", profileNote: "Mean kWh per hour, workdays (Sun–Thu) vs weekend (Fri–Sat)",
    tempTitle: "Temperature vs daily energy", tempNote: "Each dot is one day; dashed lines are least-squares fits. Red rings mark days with a high-load flag.",
    trendTitle: "Daily trend", trendNote: "Daily kWh with a 7-day rolling average. Markers show days with at least one high-load flag.",
    driversTitle: "What drives the load", driversNote: "Least-squares split of modelled energy into base, cooling and occupancy.",
    offTitle: "Energy outside operating hours", offNote: "Share of each facility's energy used while it is configured as closed.",
    flagsTitle: "High-load log", onlyFalse: "Show only flags without an injected spike",
    rule: (r, x) => `Flag when an hour exceeds ${r}× the median for the same facility, hour and weekend status, and is at least ${x} kWh above it.`,
    caveatTitle: "Read this before using the numbers",
    caveat: "All readings are simulated. Cost uses an illustrative SAR 0.25/kWh, not an official tariff. Off-hours energy is not automatically waste, and flags are prompts for review, not confirmed faults.",
    role: "Data Analytics | Business Intelligence | Artificial Intelligence", author: "Ahmed Aljabri",
    workday: "Sun–Thu", weekend: "Fri–Sat", rolling: "7-day average", daily: "Daily kWh", flagDay: "Day with flag",
    base: "Base", cooling: "Cooling", occupied: "Occupancy", fit: "fit",
    cols: ["Time", "Facility", "kWh", "Typical", "Excess", "Injected spike"], yes: "Yes", no: "No",
    hour: "Hour", kwh: "kWh", schedule: (s) => `Open ${pad(s.start)}:00–${pad(s.end)}:00${s.weekend ? ", 7 days" : ", Sun–Thu"}`,
    effLine: (e) => `Night baseload ${fmt(e.baseload, 1)} kWh · weekend ÷ workday ${fmt(e.weekend_vs_workday, 2)}`,
    switchTo: "العربية", switchLabel: "Switch to Arabic",
  },
  ar: {
    title: "رؤى استهلاك الطاقة في المباني",
    subtitle: "تحليل الأحمال بالساعة · يوليو–سبتمبر 2026 · أربع منشآت محاكاة",
    synthetic: "بيانات تجريبية", loading: "جارٍ تحميل بيانات العدادات…",
    loadError: "تعذّر تحميل data/dashboard.json. شغّل ‎python main.py‎ ثم افتح مجلد docs عبر خادم HTTP.",
    all: "كل المنشآت",
    kTotal: "إجمالي الطاقة", kCost: "التكلفة التقديرية*", kOff: "حصة خارج الدوام", kFlags: "تنبيهات الحمل المرتفع",
    kDetect: "دقة الرصد / الاستدعاء", kBase: "نسبة الحمل الأساسي للذروة", kCool: "حساسية التبريد",
    hCost: "بسعر 0.25 ريال/ك.و.س", hOff: "من الطاقة وقت الإغلاق", hFlags: "ساعة تحتاج مراجعة",
    hDetect: "مقارنة بالقفزات المحقونة للاختبار", hBase: "الحمل الليلي ÷ ذروة P95", hCool: "ك.و.س لكل درجة فوق 27°م",
    hDays: "يومًا", carpetTitle: "خريطة الأحمال",
    carpetNote: "كل خلية تمثل ساعة. الأعمدة أيام والصفوف ساعات اليوم. الخلايا المحددة بإطار هي تنبيهات الحمل المرتفع.",
    profileTitle: "اليوم المتوسط", profileNote: "متوسط ك.و.س لكل ساعة في أيام العمل (الأحد–الخميس) مقابل نهاية الأسبوع (الجمعة–السبت)",
    tempTitle: "الحرارة مقابل الاستهلاك اليومي", tempNote: "كل نقطة تمثل يومًا، والخطوط المتقطعة خطوط انحدار. الحلقات الحمراء أيام فيها تنبيه حمل مرتفع.",
    trendTitle: "الاتجاه اليومي", trendNote: "الاستهلاك اليومي مع متوسط متحرك لسبعة أيام. العلامات تشير إلى أيام فيها تنبيه واحد على الأقل.",
    driversTitle: "مكونات الحمل", driversNote: "تقسيم الطاقة المقدّرة بالمربعات الصغرى إلى حمل أساسي وتبريد وإشغال.",
    offTitle: "الطاقة خارج ساعات التشغيل", offNote: "نسبة طاقة كل منشأة خلال الساعات المحددة كإغلاق.",
    flagsTitle: "سجل الأحمال المرتفعة", onlyFalse: "اعرض التنبيهات التي لا تقابلها قفزة محقونة فقط",
    rule: (r, x) => `يُسجَّل التنبيه إذا تجاوزت الساعة ${r} ضعف الوسيط لنفس المنشأة والساعة ونوع اليوم، وزادت عنه ${x} ك.و.س على الأقل.`,
    caveatTitle: "قبل استخدام الأرقام",
    caveat: "كل القراءات محاكاة. التكلفة مبنية على سعر توضيحي 0.25 ريال/ك.و.س وليس تعرفة رسمية. الاستهلاك خارج الدوام ليس هدرًا بالضرورة، والتنبيهات مؤشرات للمراجعة وليست أعطالًا مؤكدة.",
    role: "تحليل البيانات | ذكاء الأعمال | الذكاء الاصطناعي", author: "أحمد الجابري",
    workday: "الأحد–الخميس", weekend: "الجمعة–السبت", rolling: "متوسط 7 أيام", daily: "ك.و.س يوميًا", flagDay: "يوم فيه تنبيه",
    base: "أساسي", cooling: "تبريد", occupied: "إشغال", fit: "جودة المطابقة",
    cols: ["الوقت", "المنشأة", "ك.و.س", "المعتاد", "الزيادة", "قفزة محقونة"], yes: "نعم", no: "لا",
    hour: "الساعة", kwh: "ك.و.س", schedule: (s) => `الدوام ${pad(s.start)}:00–${pad(s.end)}:00${s.weekend ? "، طوال الأسبوع" : "، الأحد–الخميس"}`,
    effLine: (e) => `الحمل الليلي ${fmt(e.baseload, 1)} ك.و.س · نهاية الأسبوع ÷ أيام العمل ${fmt(e.weekend_vs_workday, 2)}`,
    switchTo: "English", switchLabel: "التبديل إلى الإنجليزية",
  },
};
const SITE_AR = {
  "Administration Office": "المكتب الإداري", "Service Center": "مركز الخدمة",
  "Training Hub": "مركز التدريب", "Logistics Depot": "المستودع اللوجستي",
};
const C = { amber: "#f5a524", cyan: "#48c2c5", coral: "#ff7a66", violet: "#a99bf0", muted: "#8fa5ab", line: "#22353b", text: "#e8eef0" };
const RAMP = ["#0f2328", "#16484f", "#1f7473", "#5aa58b", "#e3b04b", "#f5a524", "#fff0c2"];

const state = { lang: "en", site: -1, data: null, onlyMissed: false, sort: { key: 0, asc: true } };
const $ = (s) => document.querySelector(s);
const t = (k) => I18N[state.lang][k];
const pad = (n) => String(n).padStart(2, "0");
const fmt = (v, d = 0) => Number(v).toLocaleString("en-US", { minimumFractionDigits: d, maximumFractionDigits: d });
const siteName = (n) => (state.lang === "ar" ? SITE_AR[n] || n : n);

function el(tag, attrs = {}, parent, text) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, v);
  if (text !== undefined) node.textContent = text;
  if (parent) parent.appendChild(node);
  return node;
}

function colour(x) {
  const v = Math.max(0, Math.min(1, x)) * (RAMP.length - 1);
  const i = Math.min(RAMP.length - 2, Math.floor(v));
  const a = RAMP[i], b = RAMP[i + 1], f = v - i;
  const h = (c, o) => parseInt(c.slice(o, o + 2), 16);
  const mix = (o) => Math.round(h(a, o) + (h(b, o) - h(a, o)) * f);
  return `rgb(${mix(1)},${mix(3)},${mix(5)})`;
}

/* ---------- tooltip ---------- */
const tip = $("#tip");
function showTip(e, text) {
  tip.textContent = text; tip.hidden = false;
  const x = Math.min(e.clientX + 14, window.innerWidth - tip.offsetWidth - 8);
  tip.style.left = `${x}px`; tip.style.top = `${e.clientY + 14}px`;
}
const hideTip = () => { tip.hidden = true; };

/* ---------- view model ---------- */
function view() {
  const d = state.data;
  if (state.site < 0) {
    const carpet = d.days.map((_, i) => Array.from({ length: 24 }, (_, h) => d.sites.reduce((s, x) => s + x.carpet[i][h], 0)));
    return { name: t("all"), profile: d.all.profile, daily: d.all.daily, carpet, flags: d.flags, single: null };
  }
  const s = d.sites[state.site];
  return { name: siteName(s.name), profile: s.profile, daily: s.daily, carpet: s.carpet,
           flags: d.flags.filter((f) => f.site === s.name), single: s };
}

/* ---------- KPI tiles ---------- */
function renderKpis(v) {
  const m = state.data.metrics;
  const total = v.single ? v.single.total_kwh : m.total_kwh;
  const off = v.single ? v.single.offhours_pct : m.offhours_pct;
  const tiles = [
    [t("kTotal"), `${fmt(total)} kWh`, `${m.days} ${t("hDays")}`, C.amber],
    [t("kCost"), `SAR ${fmt(total * state.data.meta.tariff_sar_per_kwh)}`, t("hCost"), C.amber],
    [t("kOff"), `${fmt(off, 1)}%`, t("hOff"), C.cyan],
    [t("kFlags"), fmt(v.flags.length), t("hFlags"), C.coral],
  ];
  if (v.single) {
    tiles.push([t("kBase"), fmt(v.single.efficiency.base_to_peak, 2), t("hBase"), C.violet]);
    tiles.push([t("kCool"), fmt(v.single.drivers.cooling, 2), t("hCool"), C.cyan]);
  } else {
    tiles.push([t("kDetect"), `${fmt(m.precision_pct, 1)}% / ${fmt(m.recall_pct, 1)}%`, t("hDetect"), C.violet]);
  }
  $("#kpis").innerHTML = tiles.map(([l, val, h, c]) =>
    `<div class="kpi" style="--accent:${c}"><div class="label">${l}</div><div class="value">${val}</div><div class="hint">${h}</div></div>`).join("");
}

/* ---------- carpet heatmap ---------- */
function renderCarpet(v) {
  const svg = $("#carpet"); svg.replaceChildren();
  const days = state.data.days, W = Math.max(640, svg.parentElement.clientWidth), L = 34, T = 6, B = 22;
  const cw = (W - L - 6) / days.length, ch = 9, H = T + ch * 24 + B;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`); svg.setAttribute("height", H);
  const flat = v.carpet.flat().sort((a, b) => a - b);
  const lo = flat[0], hi = flat[Math.floor(flat.length * 0.99)];
  const flagged = new Set(v.flags.map((f) => f.t.slice(0, 13)));
  const g = el("g", {}, svg);
  v.carpet.forEach((row, i) => row.forEach((val, h) => {
    el("rect", { x: L + i * cw, y: T + h * ch, width: cw + 0.4, height: ch + 0.4, fill: colour((val - lo) / (hi - lo)) }, g);
  }));
  v.carpet.forEach((row, i) => row.forEach((_, h) => {
    if (flagged.has(`${days[i]} ${pad(h)}`))
      el("rect", { x: L + i * cw + 0.5, y: T + h * ch + 0.5, width: Math.max(1, cw - 1), height: ch - 1, fill: "none", stroke: C.coral, "stroke-width": 1.6 }, g);
  }));
  [0, 6, 12, 18, 23].forEach((h) => el("text", { x: L - 6, y: T + h * ch + ch - 1, "text-anchor": "end" }, svg, `${pad(h)}h`));
  days.forEach((day, i) => { if (day.endsWith("-01") || day.endsWith("-15")) el("text", { x: L + i * cw, y: H - 6 }, svg, day.slice(5)); });
  svg.onmousemove = (e) => {
    const r = svg.getBoundingClientRect(), sx = W / r.width;
    const i = Math.floor(((e.clientX - r.left) * sx - L) / cw), h = Math.floor(((e.clientY - r.top) * sx - T) / ch);
    if (i < 0 || i >= days.length || h < 0 || h > 23) return hideTip();
    showTip(e, `${v.name}\n${days[i]} ${pad(h)}:00  ${fmt(v.carpet[i][h], 1)} kWh`);
  };
  svg.onmouseleave = hideTip;
  $("#carpetLegend").innerHTML = `<span>${fmt(lo)} kWh</span><span class="ramp" style="background:linear-gradient(90deg,${RAMP.join(",")})"></span>` +
    `<span>${fmt(hi)}+ kWh</span><span><i class="swatch"></i> ${t("kFlags")}</span>`;
}

/* ---------- generic xy chart ---------- */
function frame(svg, xDomain, yDomain, opts = {}) {
  svg.replaceChildren();
  const W = svg.clientWidth || 600, H = svg.clientHeight || 260, M = { l: 48, r: 12, t: 12, b: 28 };
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const x = (v) => M.l + ((v - xDomain[0]) / (xDomain[1] - xDomain[0])) * (W - M.l - M.r);
  const y = (v) => H - M.b - ((v - yDomain[0]) / (yDomain[1] - yDomain[0])) * (H - M.t - M.b);
  const yt = niceTicks(yDomain[0], yDomain[1], 5);
  yt.forEach((v) => { el("line", { class: "gridline", x1: M.l, x2: W - M.r, y1: y(v), y2: y(v) }, svg); el("text", { x: M.l - 6, y: y(v) + 4, "text-anchor": "end" }, svg, fmt(v)); });
  (opts.xTicks || []).forEach(([v, label]) => el("text", { x: x(v), y: H - 8, "text-anchor": "middle" }, svg, label));
  return { x, y, W, H, M };
}
function niceTicks(a, b, n) {
  const step0 = (b - a) / n, mag = 10 ** Math.floor(Math.log10(step0)), r = step0 / mag;
  const step = (r > 5 ? 10 : r > 2 ? 5 : r > 1 ? 2 : 1) * mag, out = [];
  for (let v = Math.ceil(a / step) * step; v <= b + 1e-9; v += step) out.push(v);
  return out;
}
const pathOf = (pts) => pts.map(([px, py], i) => `${i ? "L" : "M"}${px.toFixed(1)},${py.toFixed(1)}`).join("");
function legend(svg, items, f) {
  let xPos = f.M.l + 4;
  items.forEach(([label, color]) => {
    el("rect", { x: xPos, y: f.M.t, width: 10, height: 10, rx: 2, fill: color }, svg);
    const tx = el("text", { x: xPos + 15, y: f.M.t + 9, class: "lbl", style: `fill:${C.text}` }, svg, label);
    xPos += 26 + tx.getComputedTextLength();
  });
}

function renderProfile(v) {
  const svg = $("#profile"), p = v.profile;
  const max = Math.max(...p.workday, ...p.weekend) * 1.12;
  const f = frame(svg, [0, 23], [0, max], { xTicks: [0, 4, 8, 12, 16, 20, 23].map((h) => [h, `${pad(h)}h`]) });
  [["workday", C.amber], ["weekend", C.cyan]].forEach(([k, c]) => {
    el("path", { d: pathOf(p[k].map((val, h) => [f.x(h), f.y(val)])), fill: "none", stroke: c, "stroke-width": 2.6, "stroke-linejoin": "round" }, svg);
  });
  legend(svg, [[t("workday"), C.amber], [t("weekend"), C.cyan]], f);
  svg.onmousemove = (e) => {
    const r = svg.getBoundingClientRect(), h = Math.round(((e.clientX - r.left) * (f.W / r.width) - f.M.l) / (f.W - f.M.l - f.M.r) * 23);
    if (h < 0 || h > 23) return hideTip();
    showTip(e, `${pad(h)}:00\n${t("workday")}: ${fmt(p.workday[h], 1)} kWh\n${t("weekend")}: ${fmt(p.weekend[h], 1)} kWh`);
  };
  svg.onmouseleave = hideTip;
}

function renderScatter(v) {
  const svg = $("#scatter"), { kwh, temp, flags } = v.daily, days = state.data.days;
  const weekend = days.map((d) => [5, 6].includes(new Date(`${d}T12:00:00Z`).getUTCDay()));
  const tx = [Math.floor(Math.min(...temp)) - 0.5, Math.ceil(Math.max(...temp)) + 0.5];
  const f = frame(svg, tx, [Math.min(...kwh) * 0.9, Math.max(...kwh) * 1.08],
    { xTicks: niceTicks(tx[0], tx[1], 5).map((c) => [c, `${fmt(c, 1)}°C`]) });
  // Separate least-squares lines: workdays and weekends sit on different load levels.
  const fit = (want) => {
    const idx = kwh.map((_, i) => i).filter((i) => weekend[i] === want && !flags[i]);
    const xs = idx.map((i) => temp[i]), ys = idx.map((i) => kwh[i]), n = xs.length;
    const mx = xs.reduce((a, b) => a + b, 0) / n, my = ys.reduce((a, b) => a + b, 0) / n;
    const slope = xs.reduce((s2, x, j) => s2 + (x - mx) * (ys[j] - my), 0) / xs.reduce((s2, x) => s2 + (x - mx) ** 2, 0);
    return { slope, at: (x) => my + slope * (x - mx), lo: Math.min(...xs), hi: Math.max(...xs) };
  };
  const groups = [[false, C.amber, t("workday")], [true, C.cyan, t("weekend")]];
  const labels = [];
  groups.forEach(([want, colr, label]) => {
    const g = fit(want);
    el("path", { d: pathOf([g.lo, g.hi].map((x) => [f.x(x), f.y(g.at(x))])), stroke: colr, "stroke-dasharray": "6 4", "stroke-width": 1.6, fill: "none", opacity: 0.8 }, svg);
    labels.push([`${label}: \u200E+${fmt(g.slope)}${f.W < 460 ? "" : " kWh/°C"}`, colr]);
  });
  kwh.forEach((val, i) => {
    const dot = el("circle", { cx: f.x(temp[i]), cy: f.y(val), r: 4.2, fill: weekend[i] ? C.cyan : C.amber, "fill-opacity": 0.7,
      stroke: flags[i] ? C.coral : "#0b1214", "stroke-width": flags[i] ? 2 : 1 }, svg);
    dot.addEventListener("mousemove", (e) => showTip(e, `${days[i]}\n${fmt(temp[i], 1)}°C  ${fmt(val)} kWh${flags[i] ? `\n${flags[i]} × ${t("kFlags")}` : ""}`));
    dot.addEventListener("mouseleave", hideTip);
  });
  legend(svg, labels, f);
}

function renderTrend(v) {
  const svg = $("#trend"), { kwh, flags } = v.daily, days = state.data.days;
  const roll = kwh.map((_, i) => { const s = kwh.slice(Math.max(0, i - 6), i + 1); return s.reduce((a, b) => a + b) / s.length; });
  const ticks = days.map((d, i) => [i, d]).filter(([, d]) => d.endsWith("-01") || d.endsWith("-15")).map(([i, d]) => [i, d.slice(5)]);
  const f = frame(svg, [0, days.length - 1], [Math.min(...kwh) * 0.85, Math.max(...kwh) * 1.08], { xTicks: ticks });
  const area = pathOf(kwh.map((val, i) => [f.x(i), f.y(val)])) + `L${f.x(days.length - 1)},${f.H - f.M.b}L${f.x(0)},${f.H - f.M.b}Z`;
  el("path", { d: area, fill: "rgba(72,194,197,.12)" }, svg);
  el("path", { d: pathOf(kwh.map((val, i) => [f.x(i), f.y(val)])), fill: "none", stroke: C.cyan, "stroke-width": 1.4 }, svg);
  el("path", { d: pathOf(roll.map((val, i) => [f.x(i), f.y(val)])), fill: "none", stroke: C.amber, "stroke-width": 2.6 }, svg);
  kwh.forEach((val, i) => { if (flags[i]) el("circle", { cx: f.x(i), cy: f.y(val), r: 3.6, fill: C.coral }, svg); });
  legend(svg, [[t("daily"), C.cyan], [t("rolling"), C.amber], [t("flagDay"), C.coral]], f);
  svg.onmousemove = (e) => {
    const r = svg.getBoundingClientRect(), i = Math.round(((e.clientX - r.left) * (f.W / r.width) - f.M.l) / (f.W - f.M.l - f.M.r) * (days.length - 1));
    if (i < 0 || i >= days.length) return hideTip();
    showTip(e, `${days[i]}\n${fmt(kwh[i])} kWh · ${t("rolling")} ${fmt(roll[i])}${flags[i] ? `\n${flags[i]} × ${t("kFlags")}` : ""}`);
  };
  svg.onmouseleave = hideTip;
}

/* ---------- drivers + off-hours ---------- */
function renderDrivers() {
  const parts = [["base", C.violet], ["cooling", C.cyan], ["occupied", C.amber]];
  const list = state.site < 0 ? state.data.sites : [state.data.sites[state.site]];
  $("#drivers").innerHTML = `<div class="keys">${parts.map(([k, c]) => `<span><i style="background:${c}"></i>${t(k)}</span>`).join("")}</div>` +
    list.map((s) => `<div class="site"><div class="site-name"><b>${siteName(s.name)}</b><span class="meta">${t("fit")} R² ${fmt(s.drivers.r2, 3)}</span></div>
      <div class="stack" role="img" aria-label="${parts.map(([k]) => `${t(k)} ${s.split_pct[k]}%`).join(", ")}">${parts.map(([k, c]) =>
        `<span style="width:${s.split_pct[k]}%;background:${c}" title="${t(k)} ${s.split_pct[k]}%"></span>`).join("")}</div>
      <div class="meta">${parts.map(([k]) => `${t(k)} ${fmt(s.split_pct[k], 1)}%`).join(" · ")}</div>
      <div class="meta">${t("schedule")(s.schedule)}</div></div>`).join("");
}

function renderOffhours() {
  const sites = [...state.data.sites].sort((a, b) => b.offhours_pct - a.offhours_pct);
  $("#offhours").innerHTML = sites.map((s) => {
    const active = state.site >= 0 && state.data.sites[state.site].name === s.name;
    return `<div class="bar${active ? " active" : ""}"><span>${siteName(s.name)}</span><div class="track"><div class="fill" style="width:${s.offhours_pct}%"></div></div><span class="num">${fmt(s.offhours_pct, 1)}%</span></div>`;
  }).join("") + (state.site >= 0 ? `<p class="eff">${t("effLine")(state.data.sites[state.site].efficiency)}</p>` : "");
}

/* ---------- flags table ---------- */
function renderFlags(v) {
  const cols = t("cols"), keys = ["t", "site", "kwh", "typical", "excess", "injected"];
  $("#ruleText").textContent = t("rule")(state.data.meta.rule.ratio, state.data.meta.rule.min_excess_kwh);
  $("#flags thead").innerHTML = `<tr>${cols.map((c, i) => `<th scope="col" aria-sort="${state.sort.key === i ? (state.sort.asc ? "ascending" : "descending") : "none"}" data-i="${i}"${i >= 2 && i <= 4 ? ' class="n"' : ""}>${c}</th>`).join("")}</tr>`;
  const k = keys[state.sort.key];
  const rows = v.flags.filter((f) => !state.onlyMissed || !f.injected)
    .sort((a, b) => (a[k] > b[k] ? 1 : a[k] < b[k] ? -1 : 0) * (state.sort.asc ? 1 : -1));
  $("#flags tbody").innerHTML = rows.map((f) => `<tr><td class="mono">${f.t}</td><td>${siteName(f.site)}</td><td class="n">${fmt(f.kwh, 1)}</td><td class="n">${fmt(f.typical, 1)}</td><td class="n">+${fmt(f.excess, 1)}</td><td><span class="pill ${f.injected ? "yes" : "no"}">${f.injected ? t("yes") : t("no")}</span></td></tr>`).join("");
  $("#flags thead").onclick = (e) => {
    const i = Number(e.target.dataset.i); if (Number.isNaN(i)) return;
    state.sort = { key: i, asc: state.sort.key === i ? !state.sort.asc : true }; renderFlags(view());
  };
}

/* ---------- shell ---------- */
function renderTabs() {
  const names = [t("all"), ...state.data.sites.map((s) => siteName(s.name))];
  $("#sites").innerHTML = names.map((n, i) => `<button role="tab" aria-selected="${state.site === i - 1}" data-i="${i - 1}">${n}</button>`).join("");
}

function applyLang() {
  const html = document.documentElement;
  html.lang = state.lang; html.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-i18n]").forEach((n) => { const v = t(n.dataset.i18n); if (typeof v === "string") n.textContent = v; });
  $("#lang").textContent = t("switchTo"); $("#lang").setAttribute("aria-label", t("switchLabel"));
  document.title = `${t("title")} | ${state.lang === "ar" ? "أحمد الجابري" : "Ahmed Aljabri"}`;
}

function render() {
  if (!state.data) return;
  const v = view();
  renderTabs(); renderKpis(v); renderCarpet(v); renderProfile(v); renderScatter(v); renderTrend(v);
  renderDrivers(); renderOffhours(); renderFlags(v);
}

function syncUrl() {
  const p = new URLSearchParams(location.search);
  p.set("lang", state.lang); if (state.site >= 0) p.set("site", state.site); else p.delete("site");
  history.replaceState(null, "", `?${p}`);
}

async function init() {
  const p = new URLSearchParams(location.search);
  state.lang = p.get("lang") || localStorage.getItem("bei-lang") || (navigator.language.startsWith("ar") ? "ar" : "en");
  if (!I18N[state.lang]) state.lang = "en";
  applyLang();
  try {
    const res = await fetch("data/dashboard.json", { cache: "no-cache" });
    if (!res.ok) throw new Error(res.status);
    state.data = await res.json();
  } catch (err) {
    const s = $("#state"); s.classList.add("error"); s.textContent = t("loadError"); console.error(err); return;
  }
  const site = p.has("site") ? Number(p.get("site")) : -1;
  state.site = Number.isInteger(site) && site >= 0 && site < state.data.sites.length ? site : -1;
  $("#app").setAttribute("aria-busy", "false");
  render();

  $("#sites").addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    state.site = Number(b.dataset.i); syncUrl(); render();
  });
  $("#sites").addEventListener("keydown", (e) => {
    if (!["ArrowLeft", "ArrowRight"].includes(e.key)) return;
    const dir = (e.key === "ArrowRight") !== (state.lang === "ar") ? 1 : -1, n = state.data.sites.length + 1;
    state.site = ((state.site + 1 + dir + n) % n) - 1; syncUrl(); render();
    $("#sites").querySelector('[aria-selected="true"]').focus();
  });
  $("#lang").addEventListener("click", () => {
    state.lang = state.lang === "en" ? "ar" : "en"; localStorage.setItem("bei-lang", state.lang);
    applyLang(); syncUrl(); render();
  });
  $("#onlyMissed").addEventListener("change", (e) => { state.onlyMissed = e.target.checked; renderFlags(view()); });
  let timer; window.addEventListener("resize", () => { clearTimeout(timer); timer = setTimeout(render, 150); });
}

init();
