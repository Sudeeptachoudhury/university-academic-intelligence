const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const token = () => localStorage.getItem("token");
const api = async (url, o) => {
  const headers = {"Content-Type": "application/json"}; if (token()) headers.Authorization = "Bearer " + token();
  const r = await fetch(url, o ? {method: o.method, headers, body: o.body && JSON.stringify(o.body)} : {headers});
  const d = await r.json().catch(() => ({}));
  if (r.status === 401 && !url.startsWith("/api/auth/")) { logout(); throw new Error("Please log in again"); }
  if (!r.ok) throw new Error(typeof d.detail === "string" ? d.detail : Array.isArray(d.detail) ? "Please check your input (email format, password of 8+ characters)" : "Please check your input");
  return d;
};
const toast = m => { const t = $("toast"); t.textContent = m; t.classList.add("show"); setTimeout(() => t.classList.remove("show"), 2600); };
const confetti = () => { for (let i = 0; i < 45; i++) { const e = document.createElement("div"); e.className = "conf"; e.textContent = "🎉✨🎓⭐🔥"[i % 5 * 2] ? ["🎉","✨","🎓","⭐","🔥"][i % 5] : "🎉"; e.style.left = Math.random() * 100 + "vw"; e.style.animationDelay = Math.random() * .8 + "s"; document.body.append(e); setTimeout(() => e.remove(), 3500); } };
window.addEventListener("unhandledrejection", e => toast("Something went wrong: " + (e.reason?.message || e.reason)));
window.addEventListener("error", e => toast("Page error: " + e.message));
let student = null, charts = {}, me = null, signingUp = false;
let syllabusSubjects = [], popularSubjects = null;
const ICON = {weak: "▲", moderate: "◆", strong: "✔", untested: "○", review: "↻"};
const tag = b => `<span class="tag ${b}">${ICON[b] || ""} ${b}</span>`;
const ring = (p, col = "#ec4899") => { const v = p ?? 0, c = 2 * Math.PI * 40; return `<svg class="ring" viewBox="0 0 100 100"><circle cx="50" cy="50" r="40" fill="none" stroke="var(--bd)" stroke-width="10"/><circle cx="50" cy="50" r="40" fill="none" stroke="${col}" stroke-width="10" stroke-linecap="round" stroke-dasharray="${c * v / 100} ${c}" transform="rotate(-90 50 50)"/><text x="50" y="56" text-anchor="middle" font-size="20" font-weight="800" fill="var(--ink)">${p == null ? "–" : Math.round(p) + "%"}</text></svg>`; };
const draw = (id, cfg) => { charts[id]?.destroy(); charts[id] = new Chart($(id), cfg); };

// theme + nav
const setTheme = t => { document.documentElement.dataset.theme = t; localStorage.setItem("theme", t); };
setTheme(localStorage.getItem("theme") || (matchMedia("(prefers-color-scheme:dark)").matches ? "dark" : "light"));
$("theme").onclick = () => setTheme(document.documentElement.dataset.theme === "dark" ? "light" : "dark");
document.querySelectorAll("#tabs button").forEach(b => b.onclick = () => show(b.dataset.t));
function show(t) {
  if (t !== "setup" && !student) t = "setup";
  document.querySelectorAll("main section").forEach(s => s.hidden = s.id !== t);
  document.querySelectorAll("#tabs button").forEach(x => { x.classList.toggle("on", x.dataset.t === t); x.setAttribute("aria-current", x.dataset.t === t ? "page" : "false"); });
  ({dash: loadDash, marks: loadMarks, analysis: async () => { await loadAnalysis(); loadModel(); }, review: loadReview, exam: fillExam, insights: loadInsights, weak: loadWeak, resources: loadResources, practice: fillPractice, cards: fillCards, setup: loadSetup})[t]?.();
}
const fill = (sel, items, any) => sel.innerHTML = (any ? `<option value="">${any}</option>` : "") + items.map(i => `<option value="${i.id}">${esc(i.name)}</option>`).join("");
const topicsOf = sel => student.subjects.find(s => s.id == sel.value)?.topics || [];

// profiles
async function refreshSwitcher() {
  const list = await api("/api/students");
  $("switcher").innerHTML = list.map(s => `<option value="${s.id}" ${student && s.id === student.id ? "selected" : ""}>${esc(s.name)} · Sem ${s.semester}</option>`).join("") + `<option value="new">＋ New profile</option>`;
}
$("switcher").onchange = async e => {
  if (e.target.value === "new") { student = null; localStorage.removeItem("sid"); show("setup"); return; }
  student = await api(`/api/student/${e.target.value}`); localStorage.setItem("sid", student.id); show("dash");
};
// ---- adding subjects: syllabus picker, popular CSE picker, existing profile ----
function parseSubjectsText(text) {
  const out = [], byName = new Map();
  for (const line of text.split("\n")) {
    if (!line.trim()) continue;
    const i = line.indexOf(":");
    const name = (i < 0 ? line : line.slice(0, i)).trim();
    if (!name) continue;
    const topics = (i < 0 ? "" : line.slice(i + 1)).split(",").map(x => x.trim()).filter(Boolean);
    const key = name.toLowerCase();
    if (!byName.has(key)) { byName.set(key, {name, topics: []}); out.push(byName.get(key)); }
    const have = new Set(byName.get(key).topics.map(t => t.toLowerCase()));
    for (const t of topics) if (!have.has(t.toLowerCase())) { byName.get(key).topics.push(t); have.add(t.toLowerCase()); }
  }
  return out;
}
function mergeIntoTextarea(list) {
  const current = parseSubjectsText($("subjects").value);
  const byName = new Map(current.map(s => [s.name.toLowerCase(), s]));
  let addedSubjects = 0, addedTopics = 0, skippedTopics = 0;
  for (const sub of list) {
    const name = (sub.name || "").trim(); if (!name) continue;
    let target = byName.get(name.toLowerCase());
    if (!target) { target = {name, topics: []}; current.push(target); byName.set(name.toLowerCase(), target); addedSubjects++; }
    const have = new Set(target.topics.map(t => t.toLowerCase()));
    for (const raw of sub.topics || []) {
      const t = raw.trim(); if (!t) continue;
      if (have.has(t.toLowerCase())) skippedTopics++;
      else { target.topics.push(t); have.add(t.toLowerCase()); addedTopics++; }
    }
  }
  $("subjects").value = current.map(s => `${s.name}: ${s.topics.join(", ")}`).join("\n");
  return {addedSubjects, addedTopics, skippedTopics};
}
const addSummary = (aS, aT, skipped, where) =>
  `Added ${aS} subject(s) and ${aT} topic(s) ${where}${skipped ? `; ${skipped} topic(s) already present` : ""}.`;
async function addSubjects(list, msgEl) {
  if (!list.length) { msgEl.textContent = "Select at least one subject first."; return; }
  try {
    if (student) {
      const r = await api(`/api/student/${student.id}/subjects`, {method: "POST", body: {subjects: list}});
      student = r.student; renderCurrentSubjects(); renderPopularList();
      msgEl.textContent = addSummary(r.added_subject_count, r.added_topics, r.skipped_topics, `to ${student.name}'s profile`);
      toast("Subjects added ✔");
    } else {
      const r = mergeIntoTextarea(list);
      msgEl.textContent = addSummary(r.addedSubjects, r.addedTopics, r.skippedTopics, "to the list above") + " Create your profile to save them.";
      toast("Subjects added to the list ✔");
    }
  } catch (e) { msgEl.textContent = e.message; }
}
function renderCurrentSubjects() {
  if (!student) return;
  $("currentSubjects").innerHTML = student.subjects.length
    ? student.subjects.map(s => `<div><b>${esc(s.name)}</b> <small class="msg">${s.topics.length} topic(s): ${esc(s.topics.map(t => t.name).join(", ") || "none yet")}</small></div>`).join("")
    : "<p class='msg'>No subjects yet — add some below.</p>";
}
function loadSetup() {
  const existing = !!student;
  $("existingProfile").hidden = !existing;
  $("createProfile").hidden = existing;
  $("setupTitle").textContent = existing ? "Your subjects" : "Create your academic profile";
  $("profileState").textContent = existing
    ? `Adding subjects to ${student.name}'s profile (${student.branch}, semester ${student.semester}).`
    : "No profile yet — subjects you add below go into the list, then create your profile to save them.";
  if (existing) renderCurrentSubjects();
  loadPopularSubjects();
}
const pickCard = (cls, i, s, checked) => `<label class="pick"><input type="checkbox" class="${cls}" data-i="${i}" ${checked ? "checked" : ""}><b>${esc(s.name)}</b>${s.has_questions ? "<span class='q-badge'>🎯 Practice questions</span>" : ""}<small>${(s.topics || []).length} topic(s): ${esc((s.topics || []).join(", "))}</small></label>`;
function renderPopularList() {
  if (!popularSubjects) return;
  const checked = new Set([...document.querySelectorAll(".pop-pick:checked")].map(c => +c.dataset.i));
  const have = new Set((student ? student.subjects.map(s => s.name) : parseSubjectsText($("subjects").value).map(s => s.name)).map(n => n.toLowerCase()));
  $("popList").innerHTML = popularSubjects.map((s, i) =>
    pickCard("pop-pick", i, s, checked.has(i)).replace("</b>", `</b>${have.has(s.name.toLowerCase()) ? "<span class='chip'>already added</span>" : ""}`)).join("");
}
async function loadPopularSubjects() {
  if (popularSubjects) { renderPopularList(); return; }
  try {
    popularSubjects = (await api("/api/popular-subjects")).subjects;
    renderPopularList();
  } catch (e) {
    $("popList").innerHTML = `<p class="msg">Couldn't load popular subjects (${esc(e.message)}). <button type="button" id="popRetry">Retry</button></p>`;
    $("popRetry").onclick = () => { popularSubjects = null; loadPopularSubjects(); };
  }
}
$("popAddSelected").onclick = () => {
  const list = [...document.querySelectorAll(".pop-pick:checked")].map(c => popularSubjects[+c.dataset.i]);
  addSubjects(list, $("popMsg"));
};
function renderSyllabusPicker() {
  $("sylPicker").hidden = !syllabusSubjects.length;
  $("sylList").innerHTML = syllabusSubjects.map((s, i) => pickCard("syl-pick", i, s, true)).join("");
}
$("sylAddSelected").onclick = () => {
  const list = [...document.querySelectorAll(".syl-pick:checked")].map(c => syllabusSubjects[+c.dataset.i]);
  addSubjects(list, $("sylMsg"));
};
$("sylAddAll").onclick = () => addSubjects(syllabusSubjects, $("sylMsg"));
$("sample").onclick = async () => {
  const c = await api("/api/catalog");
  const r = mergeIntoTextarea(Object.entries(c).map(([name, topics]) => ({name, topics})));
  $("name").value ||= "Student"; $("uni").value ||= "My University"; $("branch").value ||= "CSE"; $("sem").value ||= 5;
  toast(addSummary(r.addedSubjects, r.addedTopics, r.skippedTopics, "from the CSE sample"));
};
$("save").onclick = async () => {
  try {
    const subjects = parseSubjectsText($("subjects").value);
    student = await api("/api/student", {method: "POST", body: {name: $("name").value, university: $("uni").value, branch: $("branch").value, semester: +$("sem").value, target_pct: +$("target").value || 75, exam_date: $("exam").value || null, subjects}});
    localStorage.setItem("sid", student.id); await refreshSwitcher(); toast("Profile created 🎉"); show("marks");
  } catch (e) { toast(e.message); }
};

// dashboard
async function loadDash() {
  const d = await api(`/api/student/${student.id}/dashboard`);
  const hr = new Date().getHours(), greet = hr < 12 ? "Good morning" : hr < 18 ? "Good afternoon" : "Good evening";
  $("dash").innerHTML = `<div class="hero"><h2>${greet}, ${esc(student.name)} 👋</h2><p>${esc(student.branch)} · ${esc(student.university)} · Semester ${student.semester}</p>
   <p><b>Next step:</b> ${esc(d.next.text)}</p><button id="goNext">Let's go →</button></div>
   <div class="stats">
    <div class="card stat">${ring(d.overall)}<div><b>Overall</b></div><small>${d.gap == null ? "Add marks to begin" : d.gap > 0 ? `${d.gap}% to reach your ${d.target}% goal` : `Goal of ${d.target}% reached! 🏆`}</small></div>
    <div class="card stat"><div class="v">🔥 ${d.streak}</div><b>Day streak</b><br><small>Log marks or study daily</small></div>
    <div class="card stat"><div class="v">⭐ Lv ${d.level}</div><b>${d.xp} XP</b><div class="bar"><i style="width:${d.xp_into}%"></i></div><small>${100 - d.xp_into} XP to next level</small></div>
    <div class="card stat"><div class="v">${d.days_left == null ? "–" : Math.max(d.days_left, 0)}</div><b>Days to exam</b><br><small>${d.hours_week}h studied this week</small></div></div>
   <h3>Badges</h3><div class="badges">${d.badges.map(b => `<span class="badge ${b.earned ? "" : "off"}">${b.icon} ${b.label}</span>`).join("")}</div>
   <h3>Goal</h3><div class="card"><div class="grid"><input id="gT" type="number" min="1" max="100" value="${student.target_pct}"><input id="gD" type="date" value="${student.exam_date || ""}"></div><button id="saveGoal">Update goal</button></div>`;
  $("goNext").onclick = () => show(d.next.go);
  showReminders();
  $("saveGoal").onclick = async () => { await api(`/api/student/${student.id}/goal`, {method: "PUT", body: {target_pct: +$("gT").value, exam_date: $("gD").value || null}}); student = await api(`/api/student/${student.id}`); toast("Goal saved ✔"); loadDash(); };
}

// marks
$("mSub").onchange = () => fill($("mTopic"), topicsOf($("mSub")), "Whole subject");
async function loadMarks() {
  fill($("mSub"), student.subjects); $("mSub").onchange(); $("exportLink").href = "#"; $("exportLink").onclick = async e => { e.preventDefault(); const r = await fetch(`/api/student/${student.id}/export.csv`, {headers: {Authorization: "Bearer " + token()}}); const a = document.createElement("a"); a.href = URL.createObjectURL(await r.blob()); a.download = "marks.csv"; a.click(); };
  const m = await api(`/api/student/${student.id}/marks`);
  $("markList").innerHTML = m.length ? `<table><tr><th>Subject</th><th>Topic</th><th>Test</th><th>%</th><th>Date</th><th></th></tr>${m.map(r => `<tr><td>${esc(r.subject)}</td><td>${esc(r.topic || "-")}</td><td>${esc(r.test)}</td><td>${r.pct}</td><td>${r.date}</td><td><button data-del="${r.id}" title="Delete">🗑</button></td></tr>`).join("")}</table>` : "<p class='msg'>No marks yet. Add your first test above!</p>";
  document.querySelectorAll("[data-del]").forEach(b => b.onclick = async () => { await api(`/api/marks/${b.dataset.del}?student_id=${student.id}`, {method: "DELETE"}); toast("Deleted"); loadMarks(); });
}
$("addMark").onclick = async () => {
  try {
    await api("/api/marks", {method: "POST", body: {student_id: student.id, subject_id: +$("mSub").value, topic_id: $("mTopic").value ? +$("mTopic").value : null, test_name: $("mTest").value, score: +$("mScore").value, max_score: +$("mMax").value}});
    toast("+10 XP · Marks saved ✔"); loadMarks();
  } catch (e) { toast(e.message); }
};

// analysis
async function loadAnalysis() {
  const a = await api(`/api/student/${student.id}/analysis`), rated = a.subjects.filter(s => s.avg !== null);
  draw("radar", {type: "radar", data: {labels: a.subjects.map(s => s.name), datasets: [{label: "Average %", data: a.subjects.map(s => s.avg ?? 0), backgroundColor: "#7c3aed44", borderColor: "#7c3aed"}, {label: "Predicted next %", data: a.subjects.map(s => s.predicted ?? 0), backgroundColor: "#ec489933", borderColor: "#ec4899"}]}, options: {scales: {r: {min: 0, max: 100}}}});
  const pal = ["#7c3aed", "#ec4899", "#06b6d4", "#f59e0b", "#10b981"], len = Math.max(1, ...rated.map(s => s.history.length));
  draw("trend", {type: "line", data: {labels: Array.from({length: len}, (_, i) => `Test ${i + 1}`), datasets: rated.map((s, i) => ({label: s.name, data: s.history, borderColor: pal[i % 5], tension: .3}))}, options: {scales: {y: {min: 0, max: 100}}}});
  $("heat").innerHTML = a.topics.map(t => `<div class="tile ${t.band}" role="listitem" aria-label="${esc(t.topic)}: ${t.band}"><b>${t.avg ?? "–"}${t.avg != null ? "%" : ""}</b>${esc(t.topic)}<br><small>${ICON[t.band]} ${t.band} · ${esc(t.subject)}</small></div>`).join("");
  $("aOut").innerHTML = `<h3>Subjects</h3><div class="card"><table><tr><th>Subject</th><th>Avg</th><th>Tests</th><th>Trend</th><th>Predicted</th><th>Status</th></tr>${a.subjects.map(s => `<tr><td>${esc(s.name)}</td><td>${s.avg ?? "-"}</td><td>${s.tests}</td><td>${s.slope > 0 ? "▲" : s.slope < 0 ? "▼" : "–"} ${s.slope}</td><td>${s.predicted ?? "-"}</td><td>${tag(s.band)}</td></tr>`).join("")}</table></div>`;
}

// plan
$("genPlan").onclick = async () => {
  const p = await api(`/api/student/${student.id}/plan?hours=${+$("hours").value || 14}`);
  $("pOut").innerHTML = p.note ? `<p>${esc(p.note)}</p>` : Object.entries(p.schedule).map(([d, ss]) => ss.length ? `<div class="card"><b>${d}</b>${ss.map(s => `<div class="step">${tag(s.priority)}<span style="flex:1">${esc(s.subject)}: ${esc(s.topic)} <b>${s.hours}h</b> <small class="msg">${esc(s.note || "")}</small></span>${s.subject === "All" ? "" : `<button data-s="${esc(s.subject)}" data-t="${esc(s.topic)}" data-h="${s.hours}">✔ Done</button>`}</div>`).join("")}</div>` : "").join("");
  document.querySelectorAll("#pOut [data-s]").forEach(b => b.onclick = async () => { await api("/api/study", {method: "POST", body: {student_id: student.id, subject_name: b.dataset.s, topic_name: b.dataset.t, hours: +b.dataset.h}}); b.disabled = true; b.textContent = "✔ Logged"; toast(`+${Math.round(b.dataset.h * 20)} XP · Study logged 🔥`); });
};

// resources
let rMode = "now";
document.querySelectorAll(".seg button").forEach(b => b.onclick = () => { rMode = b.dataset.r; document.querySelectorAll(".seg button").forEach(x => x.classList.toggle("on", x === b)); loadResources(); });
async function loadResources() {
  const r = await api(`/api/student/${student.id}/resources`);
  const link = s => s.url === "#practice" ? `<a href="#" data-go="practice">${esc(s.title)}</a>` : `<a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a>`;
  $("rOut").innerHTML = rMode === "now"
    ? (r.topics.length ? r.topics.map(x => `<div class="card">${tag(x.band)} <b>${esc(x.subject)}: ${esc(x.topic)}</b>${x.steps.map(s => `<div class="step"><div class="n">${s.n}</div><div>${link(s)}<span class="best">best pick</span><small>${s.action} · ~${s.mins} min</small></div></div>`).join("")}<small class="msg">Stuck? <a href="${esc(x.backup.url)}" target="_blank" rel="noopener">${esc(x.backup.title)}</a></small></div>`).join("") : "<p class='msg'>Nothing to fix yet. Add marks and we'll pick your next steps.</p>")
    : r.paths.map(p => `<div class="card"><b>🧭 ${esc(p.subject)}</b>${p.path.map(s => `<div class="step"><div class="n">${s.order}</div><div><a href="${esc(s.url)}" target="_blank" rel="noopener">${esc(s.title)}</a><small>${s.kind} · ${esc(s.time)}</small></div></div>`).join("")}</div>`).join("");
  document.querySelectorAll("[data-go]").forEach(a => a.onclick = e => { e.preventDefault(); show(a.dataset.go); });
}

const bindGo = () => document.querySelectorAll("[data-go]").forEach(a => a.onclick = e => { e.preventDefault(); show(a.dataset.go); });
const stClass = s => ({"needs work": "weak", improving: "moderate", recovered: "strong", mastered: "strong"}[s]);

// weak topics
async function loadWeak() {
  const w = await api(`/api/student/${student.id}/weak`);
  const spark = h => h.length < 2 ? "" : `<svg width="130" height="32"><polyline points="${h.map((v, i) => `${i * 126 / (h.length - 1) + 2},${30 - v * 28 / 100}`).join(" ")}" fill="none" stroke="#7c3aed" stroke-width="2.5" stroke-linejoin="round"/></svg>`;
  $("wOut").innerHTML = w.items.length ? w.items.map(i => `<div class="card"><div class="row"><b>${esc(i.subject)}: ${esc(i.topic)}</b><span><span class="tag ${stClass(i.status)}">${i.status}</span> ${spark(i.history)}</span></div>
    <div class="bar big"><i style="width:${i.progress}%"></i></div>
    <small class="msg">${i.baseline}% when flagged → ${i.latest}% recent form → goal ${i.target}% · <b>${i.progress}%</b> of the way · first weak ${i.first_weak_on}${i.resolved_on ? " · recovered " + i.resolved_on : ""}${i.skill ? " · question level " + i.skill + "/5" : ""}</small>
    <div class="road">${i.roadmap.map(r => `<div class="rs ${r.state}"><b>${r.stage}</b>${r.tasks.map(t => `<a href="#" data-go="${t[1]}">• ${esc(t[0])}</a>`).join("")}</div>`).join("")}</div></div>`).join("")
    : "<div class='card'>🎉 No weak topics so far. Record tests or take practice tests and we'll track anything that needs work.</div>";
  const h = w.history;
  draw("hist", {type: "line", data: {labels: h.map(x => x.date), datasets: [{label: "Overall %", data: h.map(x => x.overall), borderColor: "#7c3aed", tension: .3}, {label: "Weak topics", data: h.map(x => x.weak_count), borderColor: "#ef4444", yAxisID: "y2", tension: .3}]}, options: {scales: {y: {min: 0, max: 100}, y2: {position: "right", min: 0, ticks: {stepSize: 1}, grid: {display: false}}}}});
  $("hList").innerHTML = h.length ? `<details class="card"><summary><b>Look back: weak topics by day</b></summary><table><tr><th>Date</th><th>Overall</th><th>Weak topics then</th></tr>${[...h].reverse().map(x => `<tr><td>${x.date}</td><td>${x.overall}%</td><td>${x.weak.length ? x.weak.map(esc).join("<br>") : "None 🎉"}</td></tr>`).join("")}</table></details>` : "";
  bindGo();
}

// flashcards
let deck = [], di = 0, got = 0;
function fillCards() { fill($("cSub"), student.subjects, "All subjects"); $("cSub").onchange = () => fill($("cTopic"), topicsOf($("cSub")), "All topics"); $("cSub").onchange(); $("cOut").innerHTML = ""; }
$("startCards").onclick = async () => {
  const r = await api(`/api/flashcards/${student.id}?n=${$("cN").value}${$("cSub").value ? "&subject_id=" + $("cSub").value : ""}${$("cTopic").value ? "&topic_id=" + $("cTopic").value : ""}`);
  deck = r.cards; di = 0; got = 0;
  if (!deck.length) { $("cOut").innerHTML = `<div class="card">🎉 Nothing due right now. ${r.mastered}/${r.total} cards mastered. Come back tomorrow!</div>`; return; }
  showCard();
};
function showCard() {
  if (di >= deck.length) { $("cOut").innerHTML = `<div class="hero"><h2>Deck done! ${got}/${deck.length} remembered ${got / deck.length >= .8 ? "🏆" : "💪"}</h2><p>Cards you missed will come back sooner. +${deck.length * 3} XP</p></div>`; if (got / deck.length >= .8) confetti(); return; }
  const c = deck[di];
  $("cOut").innerHTML = `<div class="bar"><i style="width:${100 * di / deck.length}%"></i></div><p class="msg">Card ${di + 1}/${deck.length} · ${tag(c.band)} ${esc(c.topic)} · box ${c.box}/5</p><div class="flash" id="fl">${esc(c.front)}</div><div id="fa"><button id="rev" class="primary">Show answer</button></div>`;
  $("fl").onclick = $("rev").onclick = () => {
    $("fl").classList.add("back"); $("fl").textContent = c.back + (c.why ? "\n\n" + c.why : "");
    $("fa").innerHTML = `<button id="again">🔁 Again</button> <button id="knew" class="primary">✅ Got it</button>`;
    const done = async k => { await api("/api/flashcards/review", {method: "POST", body: {student_id: student.id, question_id: c.id, knew: k}}); got += k; di++; showCard(); };
    $("again").onclick = () => done(false); $("knew").onclick = () => done(true);
  };
}

// practice (MCQ, fill in the blank, match the following; adaptive difficulty)
$("pSub").onchange = () => fill($("pTopic"), topicsOf($("pSub")), "All topics");
function fillPractice() { fill($("pSub"), student.subjects); $("pSub").onchange(); }
const stars = d => "★".repeat(d) + "☆".repeat(5 - d);
const qBody = q => q.type === "mcq" ? Object.entries(q.options).map(([k, v]) => `<label><input type="radio" name="q${q.id}" value="${k}">${k}. ${esc(v)}</label>`).join("")
  : q.type === "blank" ? `<input class="ans" placeholder="Type your answer">`
  : q.left.map(l => `<div class="mrow"><span>${esc(l)}</span><select class="ms" data-l="${esc(l)}"><option value="">Choose…</option>${q.right.map(r => `<option value="${esc(r)}">${esc(r)}</option>`).join("")}</select></div>`).join("");
const kind = t => ({mcq: "Multiple choice", blank: "Fill in the blank", match: "Match the following"}[t]);
$("startTest").onclick = async () => {
  $("qOut").innerHTML = "<p class='msg'>Preparing your questions…</p>";
  let r;
  try { r = await api(`/api/practice/${student.id}/${$("pSub").value}?n=${$("pN").value}${$("pTopic").value ? "&topic_id=" + $("pTopic").value : ""}`); } catch (e) { $("qOut").innerHTML = `<p class="bad">Could not load the test: ${esc(e.message)}</p>`; return; }
  const qs = r.questions || [];
  if (!qs.length) { $("qOut").innerHTML = "<p class='msg'>No verified questions for this subject or topic yet. The built-in bank covers the sample subjects (Profile, then Load CSE sample), or add your own with import_questions.py.</p>"; return; }
  const info = Object.entries(r.plan).map(([t, p]) => `<span class="chip">${esc(t)}: ${p.mode === "general" ? "general difficulty (your first test)" : "tailored to you · " + p.level}</span>`).join("");
  $("qOut").innerHTML = `<div class="bar"><i id="prog" style="width:0"></i></div><p>${info}</p>` + qs.map((q, i) => `<div class="card q" data-id="${q.id}" data-type="${q.type}"><b>${i + 1}. ${esc(q.text)}</b><br><span class="chip">${kind(q.type)}</span><span class="chip">${stars(q.difficulty)} ${q.label}</span><small class="msg">${esc(q.topic)}</small>${qBody(q)}</div>`).join("") + `<button id="submitTest" class="primary">Submit</button>`;
  const upd = () => $("prog").style.width = 100 * [...document.querySelectorAll(".q")].filter(c => c.querySelector("input:checked") || c.querySelector(".ans")?.value || [...c.querySelectorAll(".ms")].some(s => s.value)).length / qs.length + "%";
  $("qOut").onchange = $("qOut").oninput = upd;
  $("submitTest").onclick = async () => {
    const answers = {};
    document.querySelectorAll(".q").forEach(c => { const t = c.dataset.type; answers[c.dataset.id] = t === "mcq" ? (c.querySelector("input:checked")?.value || "") : t === "blank" ? c.querySelector(".ans").value : Object.fromEntries([...c.querySelectorAll(".ms")].map(s => [s.dataset.l, s.value])); });
    const x = await api("/api/practice/submit", {method: "POST", body: {student_id: student.id, subject_id: +$("pSub").value, answers}});
    if (x.total && x.score / x.total >= .8) confetti();
    $("qOut").innerHTML = `<div class="hero"><h2>Score: ${x.score}/${x.total} ${x.score / x.total >= .8 ? "🏆" : "💪"}</h2><p>Added to your analysis. +${x.total * 15} XP</p>${Object.entries(x.levels).map(([t, l]) => `<span class="chip" style="color:#1e1b3a">${esc(t)}: ${l.before} → <b>${l.after}</b></span>`).join("")}<p>Your next test on these topics will be tailored to your level.</p></div>` +
      x.review.map(v => `<div class="card"><b>${esc(v.text)}</b> <span class="chip">${stars(v.difficulty)}</span><div class="${v.is_correct ? "ok" : v.frac > 0 ? "warn" : "bad"}">${v.is_correct ? "✔ Correct" : v.frac > 0 ? `◐ Partly right (${Math.round(v.frac * 100)}%)` : "✘ Not quite"}</div><div class="ans-line ${v.is_correct ? "ok" : v.frac > 0 ? "warn" : "bad"}"><b>Your answer:</b> ${esc(v.your_answer || "Not answered")}</div><div class="ans-line ok"><b>Correct answer:</b> ${esc(v.correct)}</div><small class="msg">${esc(v.explanation)}</small><br>${explainBtn(v.id, v.your_answer)}${noteBox(v.id, v.my_note)}</div>`).join("");
  };
};

// accessibility: label every field
function labelFields() {
  const L = {name: "Name", uni: "University", branch: "Branch", sem: "Semester", target: "Target percent", exam: "Exam date", subjects: "Subjects and topics", mSub: "Subject", mTopic: "Topic", mTest: "Test name", mScore: "Score", mMax: "Maximum score", pSub: "Subject", pTopic: "Topic", pN: "Number of questions", cSub: "Subject", cTopic: "Topic", cN: "Cards in deck", eSub: "Subject", eN: "Number of questions", eMin: "Time limit", eNeg: "Negative marking", hours: "Hours per week", switcher: "Switch profile", aEmail: "Email", aPass: "Password", syl: "Syllabus text"};
  Object.entries(L).forEach(([id, t]) => { const e = $(id); if (e && !e.getAttribute("aria-label")) e.setAttribute("aria-label", t); });
  $("toast").setAttribute("role", "status"); $("toast").setAttribute("aria-live", "polite");
}

// Explain helper: AI when the server has a key, built-in tutor explanation otherwise
const explainAnswers = {};
const explainBtn = (id, yourAnswer) => {
  if (yourAnswer != null) explainAnswers[id] = String(yourAnswer).slice(0, 300);
  return `<button class="ex-btn" data-explain="${id}">🤖 Explain this</button><div class="expl" hidden></div>`;
};
document.addEventListener("click", async e => {
  const b = e.target.closest("[data-explain]"); if (!b) return;
  const box = b.nextElementSibling; b.disabled = true; box.hidden = false; box.textContent = "Thinking…";
  try {
    const r = await api("/api/explain", {method: "POST", body: {question_id: +b.dataset.explain, your_answer: explainAnswers[b.dataset.explain] || ""}});
    box.innerHTML = `<b>${r.source === "ai" ? "🤖 AI explanation" : "📘 Built-in explanation (offline)"}</b><br>${esc(r.explanation).replace(/\n/g, "<br>")}`;
  } catch (er) { box.textContent = er.message; b.disabled = false; }
});

// My notes: one private note per question, only visible to the signed-in user
const NOTE_MAX = 5000;
const noteBox = (id, myNote) => `
  <div class="note-box" data-note-for="${id}">
    <label>📝 My note <span class="msg">(only you can see this)</span></label>
    <textarea class="note-text" rows="3" maxlength="${NOTE_MAX}" aria-label="My note for this question"
      placeholder="Write it in your own words — a trick, example or warning to future you…">${esc(myNote || "")}</textarea>
    <div class="note-row">
      <button class="note-save">Save note</button>
      <button class="note-clear" ${myNote ? "" : "hidden"}>Delete note</button>
      <small class="msg note-count">${(myNote || "").length}/${NOTE_MAX}</small>
      <small class="msg note-status" role="status"></small>
    </div>
  </div>`;
document.addEventListener("input", e => {
  const box = e.target.closest?.(".note-box"); if (!box || !e.target.classList.contains("note-text")) return;
  box.querySelector(".note-count").textContent = `${e.target.value.length}/${NOTE_MAX}`;
  box.querySelector(".note-status").textContent = "";
});
document.addEventListener("click", async e => {
  const save = e.target.closest(".note-save"), clear = e.target.closest(".note-clear");
  if (!save && !clear) return;
  const box = (save || clear).closest(".note-box"), qid = box.dataset.noteFor;
  const area = box.querySelector(".note-text"), status = box.querySelector(".note-status");
  (save || clear).disabled = true;
  try {
    if (save) {
      const r = await api(`/api/questions/${qid}/note`, {method: "PUT", body: {text: area.value}});
      area.value = r.note || "";
      box.querySelector(".note-clear").hidden = !r.note;
      status.textContent = r.note ? "Saved ✔" : "Note cleared";
      toast(r.note ? "Note saved 📝" : "Note cleared");
    } else {
      if (!confirm("Delete your note on this question?")) return;
      await api(`/api/questions/${qid}/note`, {method: "DELETE"});
      area.value = ""; clear.hidden = true; status.textContent = "Deleted";
      toast("Note deleted");
    }
    box.querySelector(".note-count").textContent = `${area.value.length}/${NOTE_MAX}`;
  } catch (er) { status.textContent = er.message; }
  finally { (save || clear).disabled = false; }
});

// reminders (browser notifications + dashboard card; email would need a mail server)
async function showReminders() {
  if (!student) return;
  const r = await api(`/api/student/${student.id}/reminders`), d = $("dash"); if (!d || $("remBox")) return;
  const items = [r.due_cards ? `🃏 ${r.due_cards} flashcards due` : "", ...r.today.map(s => `🗓️ ${esc(s.topic)} (${s.hours}h)`), r.studied_today ? "" : "🔥 Study today to keep your streak"].filter(Boolean);
  d.insertAdjacentHTML("afterbegin", `<div class="card rem" id="remBox"><b>🔔 Today</b><div>${items.map(i => `<div>${i}</div>`).join("") || "All caught up 🎉"}</div>${"Notification" in window && Notification.permission === "default" ? `<button id="enableNotif">Turn on browser reminders</button>` : ""}</div>`);
  if ($("enableNotif")) $("enableNotif").onclick = async () => { await Notification.requestPermission(); toast("Reminders on while this tab is open"); $("remBox").remove(); showReminders(); };
}
async function startReminders() {
  const tick = async () => {
    if (!student || !("Notification" in window) || Notification.permission !== "granted") return;
    const r = await api(`/api/student/${student.id}/reminders`), key = "notified" + student.id;
    if (localStorage.getItem(key) === new Date().toDateString() || (!r.due_cards && r.studied_today)) return;
    new Notification("Time to study 🎓", {body: `${r.due_cards} flashcards due${r.today[0] ? " · Today: " + r.today[0].topic : ""}`}); localStorage.setItem(key, new Date().toDateString());
  };
  tick().catch(() => {}); setInterval(() => tick().catch(() => {}), 30 * 60 * 1000);
}

// syllabus import
$("sylFile").onchange = () => {
  const f = $("sylFile").files[0];
  $("sylChosen").hidden = !f;
  if (f) { $("sylFileName").textContent = "📄 " + f.name; $("sylMsg").textContent = `Selected ${f.name}. "Suggest topics" will read this file instead of the pasted text.`; }
};
$("sylRemove").onclick = () => {
  $("sylFile").value = "";  // clearing also lets the same file be chosen again later
  $("sylChosen").hidden = true; $("sylFileName").textContent = "";
  $("sylMsg").textContent = "File removed. Paste syllabus text above, or choose another file.";
  $("sylFile").focus();
};
$("sylGo").onclick = async () => {
  try {
    const f = $("sylFile").files[0]; let r;
    if (f) { const fd = new FormData(); fd.append("file", f); const x = await fetch("/api/syllabus/upload", {method: "POST", headers: {Authorization: "Bearer " + token()}, body: fd}); const d = await x.json(); if (!x.ok) throw new Error(d.detail || "Upload failed"); r = d; }
    else r = await api("/api/syllabus/parse", {method: "POST", body: {text: $("syl").value}});
    if (!r.subjects.length) { syllabusSubjects = []; renderSyllabusPicker(); $("sylMsg").textContent = "Couldn't find subjects in that text. Try 'Subject: topic, topic' lines."; return; }
    syllabusSubjects = r.subjects; renderSyllabusPicker();
    $("sylMsg").textContent = `Found ${r.subjects.length} subject(s), ${r.topics_total} topics (${r.topics_with_questions} topic(s) have built-in practice questions). Tick the ones you want, then "Add selected subjects" — they merge with your existing subjects, nothing is overwritten.`;
  } catch (e) { $("sylMsg").textContent = e.message; }
};

// exam simulator
let examTimer = null;
function fillExam() { fill($("eSub"), student.subjects); $("exCfg").hidden = false; $("exOut").innerHTML = ""; }
$("exStart").onclick = async () => {
  let e; try { e = await api("/api/exam/start", {method: "POST", body: {student_id: student.id, subject_id: +$("eSub").value, n: +$("eN").value, minutes: +$("eMin").value, negative: +$("eNeg").value}}); } catch (er) { toast(er.message); return; }
  $("exCfg").hidden = true; let left = e.seconds_left; const fmt = s => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  $("exOut").innerHTML = `<div class="timer" id="tm" role="timer"><span>⏱️ <span id="tl">${fmt(left)}</span></span><span>${e.questions.length} questions · ${e.negative ? "-" + e.negative + " per wrong" : "no negative marking"}</span></div>` +
    e.questions.map((q, i) => `<div class="card q" data-id="${q.id}" data-type="${q.type}"><b>${i + 1}. ${esc(q.text)}</b><br><span class="chip">${kind(q.type)}</span><small class="msg">${esc(q.topic)}</small>${qBody(q)}</div>`).join("") + `<button id="exSubmit" class="primary">Submit exam</button>`;
  let done = false;
  const finish = async () => {
    if (done) return; done = true; clearInterval(examTimer);
    const answers = {}; document.querySelectorAll("#exOut .q").forEach(c => { const t = c.dataset.type; answers[c.dataset.id] = t === "mcq" ? (c.querySelector("input:checked")?.value || "") : t === "blank" ? c.querySelector(".ans").value : Object.fromEntries([...c.querySelectorAll(".ms")].map(s => [s.dataset.l, s.value])); });
    const r = await api(`/api/exam/${e.exam_id}/submit`, {method: "POST", body: {answers}});
    if (r.percent >= 80) confetti();
    $("exOut").innerHTML = `<div class="hero"><h2>${r.score} / ${r.max} (${r.percent}%)</h2><p>Time used ${Math.floor(r.seconds_used / 60)}m ${r.seconds_used % 60}s${r.late ? " · submitted after the time limit" : ""} · saved to your marks</p></div>
     <div class="card"><b>Topic-wise report</b><table><tr><th>Topic</th><th>Correct</th><th>Wrong</th><th>Skipped</th><th>Marks</th></tr>${Object.entries(r.topics).map(([t, v]) => `<tr><td>${esc(t)}</td><td>${v.correct}${v.partial ? " (+" + v.partial + " partly)" : ""}</td><td>${v.wrong}</td><td>${v.skipped}</td><td>${v.marks} / ${v.n}</td></tr>`).join("")}</table></div>` +
     r.review.map(v => `<div class="card"><b>${esc(v.text)}</b> <span class="chip">${v.status} · ${v.marks > 0 ? "+" : ""}${v.marks}</span><div class="ans-line ${v.status === "correct" ? "ok" : v.status === "partial" ? "warn" : "bad"}"><b>Your answer:</b> ${esc(v.your_answer || "Not answered")}</div><div class="ans-line ok"><b>Correct answer:</b> ${esc(v.correct)}</div><small class="msg">${esc(v.explanation)}</small><br>${explainBtn(v.id, v.your_answer)}${noteBox(v.id, v.my_note)}</div>`).join("") + `<button id="exAgain" class="primary">New exam</button>`;
    $("exAgain").onclick = fillExam;
  };
  $("exSubmit").onclick = finish;
  examTimer = setInterval(() => { left--; $("tl").textContent = fmt(Math.max(left, 0)); if (left <= 60) $("tm").classList.add("low"); if (left <= 0) { toast("Time's up. Submitting…"); finish(); } }, 1000);
};

// insights
async function loadInsights() {
  const i = await api(`/api/student/${student.id}/insights`);
  const grp = (title, o) => Object.keys(o).length ? `<div class="card"><b>${title}</b>${Object.entries(o).map(([k, v]) => `<div style="margin-top:8px">${esc(k)} <small class="msg">${v.pct}% correct · ${v.n} answers</small><div class="bar"><i style="width:${v.pct}%"></i></div></div>`).join("")}</div>` : "";
  $("inOut").innerHTML = i.attempts < 10 ? `<div class="card">Answer at least 10 practice questions to unlock insights. So far: ${i.attempts}.</div>` :
    (i.tips.length ? `<div class="card"><b>What we noticed</b>${i.tips.map(t => `<div>• ${esc(t)}</div>`).join("")}</div>` : "") + `<div class="two">${grp("By question type", i.by_type)}${grp("By difficulty (1 easy to 5 expert)", i.by_difficulty)}${grp("By time of day", i.by_time_of_day)}${grp("By weekday", i.by_weekday)}</div>` +
    (i.repeated_mistakes.length ? `<div class="card"><b>Questions you keep missing</b>${i.repeated_mistakes.map(m => `<div class="step"><div class="n">${m.misses}×</div><div>${esc(m.text)}<small>${esc(m.topic)}</small>${explainBtn(m.question_id)}${noteBox(m.question_id, m.my_note)}</div></div>`).join("")}</div>` : "");
}

// flashcard keyboard shortcuts
document.addEventListener("keydown", e => {
  if ($("cards").hidden || ["INPUT", "SELECT", "TEXTAREA"].includes(e.target.tagName)) return;
  if (e.key === " " || e.key === "Enter") { const r = $("rev"); if (r) { e.preventDefault(); r.click(); } }
  else if ((e.key === "1" || e.key === "ArrowLeft") && $("again")) $("again").click();
  else if ((e.key === "2" || e.key === "ArrowRight") && $("knew")) $("knew").click();
});

// readiness + honest model metrics
async function loadModel() {
  const m = await api(`/api/student/${student.id}/model`);
  $("aOut").insertAdjacentHTML("beforeend", `<h3>Readiness prediction</h3><div class="card"><div class="row"><b>Predicted score on a mixed test: ${m.readiness == null ? "take a practice test to unlock" : m.readiness + "%"}</b></div>
   <small class="msg">${m.attempts ? `Model check on ${m.attempts} answered questions: right call ${m.accuracy}% of the time · Brier score ${m.brier} (0.25 = coin flip, lower is better). More attempts make this more reliable.` : "No answers yet, so no accuracy to report."}</small>
   ${m.topics.map(t => `<div style="margin-top:8px">${esc(t.topic)} <small class="msg">${t.tests ? t.level : "not tested yet"}</small><div class="bar"><i style="width:${t.tests ? t.p : 0}%"></i></div></div>`).join("")}</div>`);
}

// admin review
async function loadReview() {
  loadPins();
  const r = await api("/api/admin/questions/pending");
  $("approveDrafts").hidden = !r.some(q => q.draft);
  $("rvOut").innerHTML = r.length ? r.map(q => `<div class="card rv"><b>${esc(q.text)}</b> ${q.draft ? '<span class="draft">assistant draft: check the answer</span>' : ""}<br><span class="chip">${esc(q.subject)} · ${esc(q.topic)}</span><span class="chip">${q.type} · difficulty ${q.difficulty}</span>
    <div>${q.options ? q.options.map((o, i) => `<div>${"ABCD"[i]}. ${esc(o)}${q.answer === "ABCD"[i] ? " ✔" : ""}</div>`).join("") : `<small>${esc(q.extra)}</small>`}</div><small class="msg">${esc(q.explanation || "")}</small><br>
    <button class="ok-btn" data-ok="${q.id}">Approve</button> <button class="no-btn" data-no="${q.id}">Reject</button></div>`).join("") : "<div class='card'>Nothing waiting for review 🎉</div>";
  document.querySelectorAll("[data-ok]").forEach(b => b.onclick = async () => { await api(`/api/questions/${b.dataset.ok}/verify`, {method: "POST"}); toast("Approved ✔"); loadReview(); });
  document.querySelectorAll("[data-no]").forEach(b => b.onclick = async () => { await api(`/api/admin/questions/${b.dataset.no}`, {method: "DELETE"}); toast("Rejected"); loadReview(); });
}

$("approveDrafts").onclick = async () => { if (!confirm("Approve every assistant draft? Skim a few first: each has an answer key you should trust.")) return; const r = await api("/api/admin/questions/approve-drafts", {method: "POST"}); toast(`Approved ${r.approved} questions ✔`); loadReview(); };
async function loadPins() {
  const p = await api("/api/admin/pins");
  $("pnList").innerHTML = p.map(x => `<div class="step"><div><b>${esc(x.kind)}</b>: ${esc(x.subject)} / ${esc(x.topic)}<small><a href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.title)}</a></small></div><button data-pin="${x.id}" aria-label="Remove pin">🗑</button></div>`).join("");
  document.querySelectorAll("[data-pin]").forEach(b => b.onclick = async () => { await api(`/api/admin/pins/${b.dataset.pin}`, {method: "DELETE"}); loadPins(); });
}
$("pnAdd").onclick = async () => { try { await api("/api/admin/pins", {method: "POST", body: {subject_name: $("pnSub").value, topic_name: $("pnTopic").value, kind: $("pnKind").value, title: $("pnTitle").value, url: $("pnUrl").value}}); toast("Pinned ✔"); loadPins(); } catch (e) { toast(e.message); } };

// login / signup
async function showAuth() {
  $("auth").hidden = false;
  try { if (!(await api("/api/auth/status")).has_users && !signingUp) $("aSwap").click(); } catch {}
}
function logout() { localStorage.removeItem("token"); localStorage.removeItem("sid"); student = null; me = null; location.reload(); }
$("logout").onclick = logout;
$("aSwap").onclick = e => { e.preventDefault(); signingUp = !signingUp; $("authTitle").textContent = signingUp ? "Create your account" : "Welcome back"; $("aGo").textContent = signingUp ? "Sign up" : "Log in"; $("aSwap").textContent = signingUp ? "Have an account? Log in" : "New here? Create an account"; $("aMsg").textContent = ""; };
$("aGo").onclick = async () => {
  try {
    const r = await api(`/api/auth/${signingUp ? "signup" : "login"}`, {method: "POST", body: {email: $("aEmail").value, password: $("aPass").value}});
    localStorage.setItem("token", r.token); await enterApp();
  } catch (e) { $("aMsg").textContent = e.message; }
};
$("aPass").onkeydown = e => { if (e.key === "Enter") $("aGo").click(); };
async function enterApp() {
  me = await api("/api/auth/me"); $("auth").hidden = true; labelFields(); $("meEmail").textContent = me.email; $("reviewTab").hidden = !me.is_admin;
  await refreshSwitcher(); const sid = localStorage.getItem("sid");
  try { if (sid) { student = await api(`/api/student/${sid}`); $("switcher").value = sid; } } catch { localStorage.removeItem("sid"); }
  if (!student) { const l = await api("/api/students"); if (l.length) { student = await api(`/api/student/${l[0].id}`); localStorage.setItem("sid", student.id); $("switcher").value = student.id; } }
  show(student ? "dash" : "setup");
  if (student) startReminders();
}
(async () => { if (!token()) return showAuth(); try { await enterApp(); } catch { showAuth(); } })();
