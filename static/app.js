const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const api = async (url, opts) => {
  const r = await fetch(url, opts && {method: opts.method, headers: {"Content-Type": "application/json"}, body: opts.body ? JSON.stringify(opts.body) : undefined});
  const d = await r.json();
  if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : "Please check your input");
  return d;
};
const tag = b => `<span class="tag ${b}">${b}</span>`;
const toast = m => { const t = $("toast"); t.textContent = m; t.classList.add("show"); setTimeout(() => t.classList.remove("show"), 2400); };
const charts = {};
const draw = (id, cfg) => { charts[id]?.destroy(); charts[id] = new Chart($(id), cfg); };
let student = null;

// Theme
const applyTheme = t => document.documentElement.dataset.theme = t;
applyTheme(localStorage.getItem("theme") || (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light"));
$("theme").onclick = () => { const t = document.documentElement.dataset.theme === "dark" ? "light" : "dark"; localStorage.setItem("theme", t); applyTheme(t); };
$("logout").onclick = () => { localStorage.removeItem("sid"); student = null; show("setup"); };

// Navigation
document.querySelectorAll("#tabs button").forEach(b => b.onclick = () => show(b.dataset.t));
function show(t) {
  if (t !== "setup" && !student) { t = "setup"; $("setupMsg").textContent = "Create your profile first."; }
  document.querySelectorAll("main section").forEach(s => s.hidden = s.id !== t);
  document.querySelectorAll("#tabs button").forEach(x => x.classList.toggle("on", x.dataset.t === t));
  ({dashboard: loadDash, marks: loadMarks, analysis: loadAnalysis, resources: loadResources, practice: fillPractice, bank: loadBank})[t]?.();
}
const fillSelect = (sel, items, any) => sel.innerHTML = (any ? `<option value="">${any}</option>` : "") + items.map(i => `<option value="${i.id}">${esc(i.name)}</option>`).join("");
const subjTopics = sel => student.subjects.find(s => s.id == sel.value)?.topics || [];

// Setup
$("sample").onclick = async () => {
  const c = await api("/api/catalog");
  $("subjects").value = Object.entries(c).map(([s, t]) => `${s}: ${t.join(", ")}`).join("\n");
  $("name").value ||= "Student"; $("uni").value ||= "My University"; $("branch").value ||= "CSE"; $("sem").value ||= 5;
};
$("save").onclick = async () => {
  try {
    const subjects = $("subjects").value.split("\n").filter(l => l.trim()).map(l => { const [n, t = ""] = l.split(":"); return {name: n.trim(), topics: t.split(",").map(x => x.trim()).filter(Boolean)}; });
    student = await api("/api/student", {method: "POST", body: {name: $("name").value, university: $("uni").value, branch: $("branch").value, semester: +$("sem").value, subjects}});
    localStorage.setItem("sid", student.id); toast("Profile created 🎉"); show("dashboard");
  } catch (e) { $("setupMsg").textContent = e.message; }
};
async function restore() {
  const sid = localStorage.getItem("sid"); if (!sid) return;
  try { student = await api(`/api/student/${sid}`); show("dashboard"); } catch { localStorage.removeItem("sid"); }
}

// Dashboard
const goalKey = () => `goal:${student.id}`;
$("target").oninput = () => { localStorage.setItem(goalKey(), $("target").value); loadDash(); };
async function loadDash() {
  const s = await api(`/api/student/${student.id}/summary`);
  $("hi").textContent = `Hi ${student.name} 👋`;
  $("focus").textContent = s.focus ? `Focus next: ${s.focus}` : s.tests ? "No weak topics. Keep it up! 🌟" : "Add your first test to unlock insights.";
  const xp = s.tests * 10, lvl = Math.floor(xp / 100) + 1;
  $("lvl").textContent = `Level ${lvl}`; $("xpbar").style.width = (xp % 100) + "%"; $("xptxt").textContent = `${xp % 100}/100 XP`;
  $("ring").style.setProperty("--p", s.overall || 0); $("ringv").textContent = s.overall === null ? "–" : s.overall + "%";
  $("stTests").textContent = s.tests; $("stStreak").textContent = s.streak; $("stWeak").textContent = s.weak;
  const goal = +(localStorage.getItem(goalKey()) || 75); $("target").value = goal;
  const pct = s.overall === null ? 0 : Math.min(100, s.overall / goal * 100);
  $("goalbar").style.width = pct + "%"; $("goalTxt").textContent = s.overall === null ? "" : s.overall >= goal ? "Goal reached! 🏆" : `${(goal - s.overall).toFixed(1)} points to go`;
  draw("lineChart", {type: "line", data: {labels: s.timeline.map(x => x.date), datasets: [{label: "Average %", data: s.timeline.map(x => x.avg), borderColor: "#c2703d", backgroundColor: "rgba(194,112,61,.2)", fill: true, tension: .35, pointRadius: 5}]}, options: {scales: {y: {min: 0, max: 100}}}});
}

// Marks
$("mSub").onchange = () => fillSelect($("mTopic"), subjTopics($("mSub")), "Whole subject");
async function loadMarks() {
  fillSelect($("mSub"), student.subjects); $("mSub").onchange(); $("exp").href = `/api/student/${student.id}/export.csv`;
  const m = await api(`/api/student/${student.id}/marks`);
  $("markList").innerHTML = m.length ? `<table><tr><th>Subject</th><th>Topic</th><th>Test</th><th>%</th><th>Date</th><th></th></tr>${m.map(r => `<tr><td>${esc(r.subject)}</td><td>${esc(r.topic || "-")}</td><td>${esc(r.test)}</td><td>${r.pct}</td><td>${r.date}</td><td><button class="ghost" data-del="${r.id}">🗑</button></td></tr>`).join("")}</table>` : "<p class='msg'>No marks yet.</p>";
  document.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { await api(`/api/marks/${b.dataset.del}?student_id=${student.id}`, {method: "DELETE"}); toast("Deleted"); loadMarks(); });
}
$("addMark").onclick = async () => {
  try {
    await api("/api/marks", {method: "POST", body: {student_id: student.id, subject_id: +$("mSub").value, topic_id: $("mTopic").value ? +$("mTopic").value : null, test_name: $("mTest").value, score: +$("mScore").value, max_score: +$("mMax").value}});
    $("markMsg").textContent = ""; toast("Marks saved ✔"); loadMarks();
  } catch (e) { $("markMsg").textContent = e.message; }
};

// Analysis
async function loadAnalysis() {
  const a = await api(`/api/student/${student.id}/analysis`);
  const rated = a.subjects.filter(s => s.avg !== null), labels = rated.map(s => s.name);
  draw("chart", {type: "bar", data: {labels, datasets: [{label: "Average %", data: rated.map(s => s.avg), backgroundColor: "#8b5a2b", borderRadius: 8}, {label: "Predicted next %", data: rated.map(s => s.predicted), backgroundColor: "#c2703d", borderRadius: 8}]}, options: {scales: {y: {min: 0, max: 100}}}});
  draw("radar", {type: "radar", data: {labels: a.subjects.map(s => s.name), datasets: [{label: "Average %", data: a.subjects.map(s => s.avg || 0), backgroundColor: "rgba(139,90,43,.3)", borderColor: "#8b5a2b"}]}, options: {scales: {r: {min: 0, max: 100}}}});
  $("aOut").innerHTML = `<div class="card"><h3>Subjects</h3><table><tr><th>Subject</th><th>Avg</th><th>Tests</th><th>Trend/test</th><th>Predicted</th><th>Status</th></tr>${a.subjects.map(s => `<tr><td>${esc(s.name)}</td><td>${s.avg ?? "-"}</td><td>${s.tests}</td><td>${s.slope > 0 ? "▲" : s.slope < 0 ? "▼" : "–"} ${s.slope}</td><td>${s.predicted ?? "-"}</td><td>${tag(s.band)}</td></tr>`).join("")}</table></div>
  <div class="card"><h3>Topics (weakest first)</h3><table><tr><th>Subject</th><th>Topic</th><th>Avg</th><th>Attempts</th><th>Status</th></tr>${a.topics.map(t => `<tr><td>${esc(t.subject)}</td><td>${esc(t.topic)}</td><td>${t.avg ?? "-"}</td><td>${t.attempts}</td><td>${tag(t.band)}</td></tr>`).join("")}</table></div>`;
}

// Study plan with progress tracking
$("genPlan").onclick = async () => {
  const p = await api(`/api/student/${student.id}/plan?hours=${+$("hours").value || 14}`);
  if (p.note) { $("pOut").innerHTML = `<p>${esc(p.note)}</p>`; return; }
  const key = (d, s) => `done:${student.id}:${d}:${s.subject}:${s.topic}`;
  const all = Object.entries(p.schedule).flatMap(([d, ss]) => ss.map(s => ({d, s})));
  const refresh = () => {
    const done = all.filter(x => localStorage.getItem(key(x.d, x.s))).reduce((a, x) => a + x.s.hours, 0), total = all.reduce((a, x) => a + x.s.hours, 0);
    $("planProg").hidden = false; $("planbar").style.width = done / total * 100 + "%"; $("planTxt").textContent = `${done}/${total} hours done`;
  };
  $("pOut").innerHTML = Object.entries(p.schedule).filter(([, ss]) => ss.length).map(([d, ss]) => `<div class="card day"><b>${d}</b><div>${ss.map(s => `<label class="task ${localStorage.getItem(key(d, s)) ? "done" : ""}"><input type="checkbox" data-k="${esc(key(d, s))}" ${localStorage.getItem(key(d, s)) ? "checked" : ""}><span>${tag(s.priority)} ${esc(s.subject)} – ${esc(s.topic)} <b>${s.hours}h</b></span></label>`).join("")}</div></div>`).join("");
  document.querySelectorAll("[data-k]").forEach(c => c.onchange = () => {
    c.checked ? localStorage.setItem(c.dataset.k, "1") : localStorage.removeItem(c.dataset.k);
    c.closest(".task").classList.toggle("done", c.checked); refresh();
    if (c.checked) toast("Nice work! 💪");
  });
  refresh();
};

// Resources
async function loadResources() {
  const r = await api(`/api/student/${student.id}/resources`);
  const icon = {video: "▶️", article: "📄", course: "🎓"};
  $("rOut").innerHTML = r.length ? r.map(x => `<div class="card">${tag(x.band)} <b>${esc(x.subject)} – ${esc(x.topic)}</b><div class="grid">${x.links.map(l => `<a class="btn" href="${esc(l.url)}" target="_blank" rel="noopener">${icon[l.kind] || "🔗"} ${esc(l.title)}</a>`).join("")}</div></div>`).join("") : "<p class='msg'>Nothing to recommend yet.</p>";
}

// Practice: one question at a time, with timer
let timer = null;
$("pSub").onchange = () => fillSelect($("pTopic"), subjTopics($("pSub")), "All topics");
const fillPractice = () => { fillSelect($("pSub"), student.subjects); $("pSub").onchange(); };
function confetti() { for (let i = 0; i < 40; i++) { const e = document.createElement("div"); e.className = "confetti"; e.textContent = ["🎉", "✨", "🌟", "🎊"][i % 4]; e.style.left = Math.random() * 100 + "vw"; e.style.animationDelay = Math.random() * .8 + "s"; document.body.appendChild(e); setTimeout(() => e.remove(), 3600); } }
$("startTest").onclick = async () => {
  const qs = await api(`/api/practice/${student.id}/${$("pSub").value}?n=${$("pN").value}${$("pTopic").value ? "&topic_id=" + $("pTopic").value : ""}`);
  if (!qs.length) { $("qOut").innerHTML = "<p class='msg'>No verified questions for this selection yet. Add some in the Question Bank.</p>"; return; }
  let i = 0, secs = 0; const answers = {};
  clearInterval(timer); timer = setInterval(() => { secs++; const t = $("tm"); if (t) t.textContent = `⏱ ${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, "0")}`; }, 1000);
  const render = () => {
    const q = qs[i];
    $("qOut").innerHTML = `<div class="card"><div class="row"><span class="pill">Question ${i + 1}/${qs.length}</span><span class="pill">${esc(q.topic)}</span><span id="tm" class="pill">⏱ 0:00</span></div>
    <div class="bar big"><i style="width:${i / qs.length * 100}%"></i></div><h3>${esc(q.text)}</h3>
    ${Object.entries(q.options).map(([k, v]) => `<label class="opt ${answers[q.id] === k ? "sel" : ""}"><input type="radio" name="o" value="${k}"><b>${k}.</b> ${esc(v)}</label>`).join("")}
    <button id="nx" class="primary">${i === qs.length - 1 ? "Submit ✔" : "Next →"}</button></div>`;
    document.querySelectorAll(".opt").forEach(o => o.onclick = () => { answers[q.id] = o.querySelector("input").value; document.querySelectorAll(".opt").forEach(x => x.classList.remove("sel")); o.classList.add("sel"); });
    $("nx").onclick = async () => {
      if (!answers[q.id]) return toast("Pick an answer first");
      if (i < qs.length - 1) { i++; render(); return; }
      clearInterval(timer);
      const r = await api("/api/practice/submit", {method: "POST", body: {student_id: student.id, subject_id: +$("pSub").value, answers}});
      if (r.score / r.total >= .8) confetti();
      $("qOut").innerHTML = `<div class="card" style="text-align:center"><div class="big-score">${r.score}/${r.total}</div><p>${r.score / r.total >= .8 ? "Excellent! 🎉" : r.score / r.total >= .5 ? "Good effort, keep going 💪" : "Time to revise those topics 📚"} · took ${Math.floor(secs / 60)}m ${secs % 60}s</p><p class="msg">Added to your marks and analysis.</p></div>` +
        r.review.map(x => `<div class="card"><b>${esc(x.text)}</b><div class="${x.is_correct ? "ok" : "bad"}">${x.is_correct ? "✔ Correct" : `✘ Your answer ${esc(x.your)}, correct ${x.correct}`}</div><small>${esc(x.explanation)}</small></div>`).join("");
    };
  };
  render();
};

// Question bank
async function loadBank() {
  fillSelect($("bSub"), student.subjects); $("bSub").onchange = listBank; listBank();
}
async function listBank() {
  const sub = student.subjects.find(s => s.id == $("bSub").value); if (!sub) return;
  const qs = await api(`/api/questions?subject_name=${encodeURIComponent(sub.name)}`);
  $("bList").innerHTML = qs.map(q => `<div class="card row"><span class="tag ${q.verified ? "strong" : "untested"}">${q.verified ? "verified" : "pending"}</span><span class="pill">${esc(q.topic)}</span><span style="flex:1">${esc(q.text)}</span>${q.verified ? "" : `<button class="ghost" data-v="${q.id}">Verify</button>`}</div>`).join("");
  document.querySelectorAll("[data-v]").forEach(b => b.onclick = async () => {
    const key = prompt("Admin key to verify this question:"); if (!key) return;
    try { await api(`/api/questions/${b.dataset.v}/verify?key=${encodeURIComponent(key)}`, {method: "POST"}); toast("Verified ✔"); listBank(); } catch (e) { toast(e.message); }
  });
}
$("addQ").onclick = async () => {
  const sub = student.subjects.find(s => s.id == $("bSub").value);
  try {
    await api("/api/questions", {method: "POST", body: {subject_name: sub.name, topic_name: $("bTopic").value, text: $("bText").value, option_a: $("bA").value, option_b: $("bB").value, option_c: $("bC").value, option_d: $("bD").value, answer: $("bAns").value, explanation: $("bEx").value}});
    $("bMsg").textContent = ""; toast("Submitted for verification"); listBank();
  } catch (e) { $("bMsg").textContent = e.message; }
};
restore();