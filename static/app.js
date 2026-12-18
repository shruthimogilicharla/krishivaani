// KrishiVaani front end: picture-based form + voice conversation.
(function () {
  "use strict";
  const T = window.KV_T, STATES = window.KV_STATES, KW = window.KV_KEYWORDS, LANGS = window.KV_LANGS;
  const $ = (id) => document.getElementById(id);

  const SEASONS = [
    { id: "kharif", ico: "🌧️" }, { id: "rabi", ico: "❄️" }, { id: "zaid", ico: "☀️" },
  ];
  const SOILS = [
    { id: "alluvial", color: "#a98a62" }, { id: "black", color: "#2e2622" }, { id: "red", color: "#a8452c" },
    { id: "laterite", color: "#b8612f" }, { id: "sandy", color: "#e2c48c" }, { id: "mountain", color: "#5d4a33" },
    { id: "unknown", color: null },
  ];
  const WATER = [{ id: "rain", ico: "🌧️" }, { id: "irrigated", ico: "🚰" }];

  const S = {
    lang: localStorage.getItem("kv_lang") || "en",
    state: "", season: "", soil: "", water: "",
    lastSpeech: "", lastResult: null, simulatedMic: false, pendingHear: null, talking: false,
  };

  const t = (key, vars) => {
    let s = (T[key] && (T[key][S.lang] || T[key].en)) || key;
    if (vars) Object.keys(vars).forEach((k) => { s = s.split("{" + k + "}").join(vars[k]); });
    return s;
  };

  // ---------- speech output ----------
  let voices = [];
  function loadVoices() { try { voices = window.speechSynthesis ? speechSynthesis.getVoices() : []; } catch (e) { voices = []; } }
  if (window.speechSynthesis) { loadVoices(); speechSynthesis.onvoiceschanged = loadVoices; }

  function showBubble(text, kind) {
    const b = $("bubble");
    b.hidden = false;
    b.classList.toggle("heard", kind === "heard");
    $("bubbleIcon").textContent = kind === "heard" ? "🗣️" : kind === "listen" ? "👂" : "🔊";
    $("bubbleText").textContent = text;
  }

  function speak(text) {
    S.lastSpeech = text;
    showBubble(text, "speak");
    return new Promise((resolve) => {
      const fallbackMs = Math.max(1800, text.length * 75);
      let done = false;
      const finish = () => { if (!done) { done = true; resolve(); } };
      setTimeout(finish, fallbackMs);
      if (!window.speechSynthesis || !window.SpeechSynthesisUtterance) return;
      try {
        speechSynthesis.cancel();
        const u = new SpeechSynthesisUtterance(text);
        const code = LANGS[S.lang].speech;
        u.lang = code;
        const v = voices.find((x) => x.lang === code) || voices.find((x) => x.lang && x.lang.startsWith(S.lang));
        if (v) u.voice = v;
        u.rate = 0.92;
        u.onend = finish; u.onerror = finish;
        speechSynthesis.speak(u);
      } catch (e) { finish(); }
    });
  }

  // ---------- speech input ----------
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;

  function listen() {
    showBubble(t("listening"), "listen");
    $("talkBtn").classList.add("listening");
    const stop = (r) => { $("talkBtn").classList.remove("listening"); return r; };
    if (S.simulatedMic || !Recognition) {
      // Simulated microphone: used by automated tests and the screen-recorded demo.
      return new Promise((resolve) => {
        S.pendingHear = (txt) => { S.pendingHear = null; resolve(stop(txt)); };
        setTimeout(() => { if (S.pendingHear) { S.pendingHear = null; resolve(stop(null)); } }, 15000);
      });
    }
    return new Promise((resolve) => {
      let settled = false;
      const end = (v) => { if (!settled) { settled = true; resolve(stop(v)); } };
      try {
        const r = new Recognition();
        r.lang = LANGS[S.lang].speech; r.interimResults = false; r.maxAlternatives = 3;
        r.onresult = (e) => {
          const alts = Array.from(e.results[0]).map((a) => a.transcript);
          end(alts.join(" | "));
        };
        r.onerror = () => end(null);
        r.onend = () => end(null);
        r.start();
        setTimeout(() => { try { r.stop(); } catch (e) {} end(null); }, 9000);
      } catch (e) { end(null); }
    });
  }

  // ---------- understanding what was said ----------
  const norm = (s) => (s || "").toLowerCase().replace(/[.,!?।|]/g, " ").replace(/\s+/g, " ").trim();
  function hasWord(text, kw) {
    const k = norm(kw);
    if (!k) return false;
    if (k.length <= 3) return (" " + text + " ").includes(" " + k + " ");
    return text.includes(k);
  }
  function matchKeyword(kind, said) {
    const text = norm(said);
    for (const [id, words] of KW[kind]) if (words.some((w) => hasWord(text, w))) return id;
    return null;
  }
  function matchState(said) {
    const text = norm(said), flat = text.replace(/\s/g, "");
    let best = null, bestLen = 0;
    for (const [id, names] of Object.entries(STATES)) {
      const cands = [names.en, names.hi, names.te, names.bn, id.replace(/_/g, " "), ...(names.alias || [])];
      for (const c of cands) {
        const n = norm(c), nf = n.replace(/\s/g, "");
        const hit = n.length <= 3 ? hasWord(text, n) : flat.includes(nf);
        if (hit && nf.length > bestLen) { best = id; bestLen = nf.length; }
      }
    }
    return best;
  }

  // ---------- rendering ----------
  function optButton(group, id, inner, labelKey) {
    const b = document.createElement("button");
    b.type = "button"; b.className = "opt"; b.dataset.group = group; b.dataset.id = id;
    b.setAttribute("aria-pressed", String(S[group] === id));
    b.innerHTML = inner;
    b.addEventListener("click", () => { choose(group, id); speak(t(labelKey)); });
    return b;
  }

  function render() {
    document.documentElement.lang = S.lang;
    document.querySelectorAll("[data-t]").forEach((el) => { el.textContent = t(el.dataset.t); });

    const langs = $("langs"); langs.innerHTML = "";
    Object.entries(LANGS).forEach(([code, l]) => {
      const b = document.createElement("button");
      b.type = "button"; b.textContent = l.label; b.setAttribute("aria-pressed", String(S.lang === code));
      b.addEventListener("click", () => { S.lang = code; localStorage.setItem("kv_lang", code); render(); if (S.lastResult) renderResults(S.lastResult, false); if (S.lastPlan) renderPlan(S.lastPlan); });
      langs.appendChild(b);
    });

    const sel = $("state"); sel.innerHTML = "";
    const o0 = document.createElement("option"); o0.value = ""; o0.textContent = "📍 " + t("pick_state"); sel.appendChild(o0);
    Object.entries(STATES)
      .sort((a, b) => a[1].en.localeCompare(b[1].en))
      .forEach(([id, n]) => {
        const o = document.createElement("option"); o.value = id;
        o.textContent = S.lang === "en" ? n.en : `${n[S.lang]} · ${n.en}`;
        sel.appendChild(o);
      });
    sel.value = S.state;

    const sc = $("seasonCards"); sc.innerHTML = "";
    SEASONS.forEach((s) => sc.appendChild(optButton("season", s.id,
      `<span class="ico">${s.ico}</span><span><span class="lbl">${t("season_" + s.id)}</span><br><span class="sub">${t("months_" + s.id)}</span></span>`,
      "season_" + s.id)));

    const so = $("soilCards"); so.innerHTML = "";
    SOILS.forEach((s) => so.appendChild(optButton("soil", s.id,
      (s.color ? `<span class="swatch" style="background-color:${s.color}"></span>` : `<span class="ico">❓</span>`) +
      `<span class="lbl">${t("soil_" + s.id)}</span>`, "soil_" + s.id)));

    const wc = $("waterCards"); wc.innerHTML = "";
    WATER.forEach((w) => wc.appendChild(optButton("water", w.id,
      `<span class="ico">${w.ico}</span><span class="lbl">${t("water_" + w.id)}</span>`, "water_" + w.id)));
  }

  function choose(group, id) {
    S[group] = id;
    if (group === "state") $("state").value = id;
    document.querySelectorAll(`.opt[data-group="${group}"]`).forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id)));
    $("formError").hidden = true;
  }

  function cropName(rec) { return rec.names[S.lang] || rec.names.en; }
  function localDays(d) {
    const m = /^(\d+(?:-\d+)?)\s*years?/.exec(d);
    if (m) return `${m[1]} ${t("years")}`;
    return `${d} ${t("days")}`;
  }

  function resultSpeech(res) {
    const r = res.recommendations;
    const names = r.map(cropName);
    let s = t("say_result", { c1: names[0], c2: names[1] || "", c3: names[2] || "", water: t("water_" + r[0].water).toLowerCase() });
    if (r[0].msp) s += t("say_msp", { msp: r[0].msp });
    return s;
  }

  function renderResults(res, speakIt) {
    S.lastResult = res;
    $("results").hidden = false;
    $("modeNote").textContent = res.mode === "expert" ? t("note_expert") : t("note_farmer");
    const box = $("resultCards"); box.innerHTML = "";
    const top = res.recommendations[0] ? res.recommendations[0].match : 1;
    res.recommendations.forEach((r, i) => {
      const card = document.createElement("article");
      card.className = "rc" + (i === 0 ? " first" : "");
      card.dataset.crop = r.crop;
      const width = Math.max(8, Math.round((r.match / top) * 100));
      const checks = ["season", "region", "soil", "water"].map((k) =>
        `<span class="chk ${r.checks[k] ? "" : "no"}">${r.checks[k] ? "✓" : "✗"} ${t("chk_" + k)}</span>`).join("");
      const msp = r.msp ? `<span>🏛️ ${t("msp")}: ₹${r.msp.toLocaleString("en-IN")}${t("per_q")}</span>` : "";
      card.innerHTML = `
        <div class="big">${r.emoji}<span class="rank">${r.rank}</span></div>
        <div>
          <h3>${cropName(r)}</h3>
          ${S.lang !== "en" ? `<div class="en">${r.names.en}</div>` : ""}
          <div class="bar" aria-hidden="true"><span style="width:${width}%"></span></div>
          <div class="matchtxt">${r.match}% ${t("match")}</div>
          <div class="checks">${checks}</div>
          <div class="facts"><span>💧 ${t("water_" + r.water)}</span><span>⏱️ ${localDays(r.days)}</span>${msp}</div>
          <p class="tip">💡 ${t("tip")}: ${r.tip}</p>
          <button type="button" class="plan-btn" data-crop="${r.crop}">📅 ${t("open_plan")}</button>
        </div>`;
      card.querySelector(".plan-btn").addEventListener("click", () => openPlan(r.crop));
      box.appendChild(card);
    });
    $("mspNote").textContent = res.msp_note + (res.warnings.length ? " ⚠️ " + res.warnings.join(" ") : "");
    if (speakIt) {
      $("results").scrollIntoView({ behavior: "smooth", block: "start" });
      return speak(resultSpeech(res));
    }
    return Promise.resolve();
  }

  function collect() {
    const payload = { state: S.state || null, season: S.season || null, soil: S.soil || "unknown", irrigated: S.water === "irrigated" };
    new FormData($("form")).forEach((v, k) => { if (v !== "" && k !== "state") payload[k] = Number(v); });
    return payload;
  }

  async function submit() {
    const p = collect();
    const hasAll = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"].every((k) => typeof p[k] === "number");
    if (!hasAll && (!p.state || !p.season)) {
      $("formError").textContent = t("need_more"); $("formError").hidden = false;
      speak(t("need_more"));
      return;
    }
    $("goBtn").disabled = true;
    try {
      const resp = await fetch("/api/recommend", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(p) });
      const data = await resp.json();
      if (!resp.ok) throw new Error(data.detail || "error");
      await renderResults(data, true);
    } catch (e) {
      $("formError").textContent = t("error") + (e && e.message && e.message !== "error" ? " (" + e.message + ")" : "");
      $("formError").hidden = false;
      speak(t("error"));
    } finally { $("goBtn").disabled = false; }
  }

  // ---------- voice conversation ----------
  async function ask(stepId, qKey, parse) {
    document.querySelectorAll(".step").forEach((s) => s.classList.toggle("active", s.id === stepId));
    $(stepId).scrollIntoView({ behavior: "smooth", block: "center" });
    for (let attempt = 0; attempt < 2; attempt++) {
      await speak(t(attempt ? "not_heard" : qKey));
      if (attempt) await speak(t(qKey));
      const said = await listen();
      if (said) {
        showBubble(`${t("heard")}: “${said.split(" | ")[0]}”`, "heard");
        const v = parse(said);
        if (v) { await new Promise((r) => setTimeout(r, 900)); return v; }
      }
    }
    return null;
  }

  async function talk() {
    if (S.talking) return;
    S.talking = true;
    try {
      if (!Recognition && !S.simulatedMic) { await speak(t("no_voice_input")); return; }
      const st = await ask("step-state", "q_state", matchState); if (!st) return; choose("state", st);
      await speak(STATES[st][S.lang] || STATES[st].en);
      const se = await ask("step-season", "q_season", (x) => matchKeyword("season", x)); if (!se) return; choose("season", se);
      await speak(t("season_" + se));
      const so = await ask("step-soil", "q_soil", (x) => matchKeyword("soil", x)); if (!so) return; choose("soil", so);
      await speak(t("soil_" + so));
      const wa = await ask("step-water", "q_water", (x) => matchKeyword("water", x)); if (!wa) return; choose("water", wa);
      await speak(t("water_" + wa));
      document.querySelectorAll(".step").forEach((s) => s.classList.remove("active"));
      await submit();
    } finally { S.talking = false; }
  }

  // ---------- GPS: nearest state centre ----------
  const CENTRES = {
    andhra_pradesh: [15.9, 79.7], arunachal_pradesh: [28.2, 94.7], assam: [26.2, 92.9], bihar: [25.1, 85.3],
    chhattisgarh: [21.3, 81.9], delhi: [28.65, 77.15], goa: [15.35, 74.05], gujarat: [22.3, 71.2], haryana: [29.1, 76.1],
    himachal_pradesh: [31.8, 77.2], jammu_kashmir: [33.5, 75.0], jharkhand: [23.6, 85.3], karnataka: [15.3, 75.7],
    kerala: [10.5, 76.3], madhya_pradesh: [23.5, 78.7], maharashtra: [19.6, 75.6], manipur: [24.7, 93.9],
    meghalaya: [25.5, 91.4], mizoram: [23.2, 92.9], nagaland: [26.2, 94.6], odisha: [20.5, 84.4], punjab: [31.1, 75.3],
    rajasthan: [26.9, 73.8], sikkim: [27.5, 88.5], tamil_nadu: [11.1, 78.7], telangana: [17.9, 79.0], tripura: [23.9, 91.9],
    uttar_pradesh: [26.8, 80.9], uttarakhand: [30.1, 79.0], west_bengal: [23.0, 87.9],
  };
  function nearestState(lat, lon) {
    let best = null, bd = Infinity;
    for (const [id, [a, b]] of Object.entries(CENTRES)) {
      const d = (lat - a) ** 2 + ((lon - b) * Math.cos((lat * Math.PI) / 180)) ** 2;
      if (d < bd) { bd = d; best = id; }
    }
    return bd < 40 ? best : null; // ~6 degrees: outside India -> no guess
  }
  function findState() {
    const fail = () => { $("gpsNote").textContent = t("gps_fail"); $("gpsNote").hidden = false; speak(t("gps_fail")); };
    if (!navigator.geolocation) return fail();
    navigator.geolocation.getCurrentPosition((pos) => {
      const st = nearestState(pos.coords.latitude, pos.coords.longitude);
      if (!st) return fail();
      choose("state", st);
      $("gpsNote").textContent = `📍 ${t("gps_found")}: ${STATES[st][S.lang] || STATES[st].en}`;
      $("gpsNote").hidden = false;
      speak(STATES[st][S.lang] || STATES[st].en);
    }, fail, { timeout: 10000, maximumAge: 600000 });
  }

  // ---------- soil photo: colour -> nearest soil type ----------
  function toLab([r, g, b]) {
    const f = (c) => { c /= 255; return c > 0.04045 ? ((c + 0.055) / 1.055) ** 2.4 : c / 12.92; };
    const [R, G, B] = [f(r), f(g), f(b)];
    let x = (R * 0.4124 + G * 0.3576 + B * 0.1805) / 0.95047, y = R * 0.2126 + G * 0.7152 + B * 0.0722, z = (R * 0.0193 + G * 0.1192 + B * 0.9505) / 1.08883;
    const h = (v) => (v > 0.008856 ? Math.cbrt(v) : 7.787 * v + 16 / 116);
    [x, y, z] = [h(x), h(y), h(z)];
    return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
  }
  const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  function soilFromRGB(rgb) {
    const lab = toLab(rgb);
    let best = null, bd = Infinity;
    SOILS.filter((s) => s.color).forEach((s) => {
      const L = toLab(hex(s.color));
      const d = (lab[0] - L[0]) ** 2 * 0.6 + (lab[1] - L[1]) ** 2 + (lab[2] - L[2]) ** 2;
      if (d < bd) { bd = d; best = s.id; }
    });
    return best;
  }
  function medianColour(img) {
    const c = document.createElement("canvas"); c.width = c.height = 64;
    const ctx = c.getContext("2d");
    // centre crop: ignore edges where sky, feet or plants often appear
    const side = Math.min(img.width, img.height) * 0.6;
    ctx.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, 64, 64);
    const d = ctx.getImageData(0, 0, 64, 64).data, ch = [[], [], []];
    for (let i = 0; i < d.length; i += 4) for (let k = 0; k < 3; k++) ch[k].push(d[i + k]);
    return ch.map((a) => a.sort((x, y) => x - y)[a.length >> 1]);
  }
  function readSoilPhoto(file) {
    if (!file) return;
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      try {
        const soil = soilFromRGB(medianColour(img));
        choose("soil", soil);
        $("photoPreview").src = url;
        $("photoText").textContent = `${t("photo_says")}: ${t("soil_" + soil)}`;
        $("photoResult").hidden = false;
        speak(`${t("photo_says")}: ${t("soil_" + soil)}`);
      } catch (e) { speak(t("photo_fail")); }
    };
    img.onerror = () => speak(t("photo_fail"));
    img.src = url;
  }

  // ---------- share ----------
  function share() {
    if (!S.lastResult) return;
    const lines = S.lastResult.recommendations.map((r) => `${r.rank}. ${r.emoji} ${cropName(r)} (${r.match}%)`);
    const text = `🌱 ${t("title")} – ${t("results_title")}\n${lines.join("\n")}\n\n${resultSpeech(S.lastResult)}`;
    if (navigator.share) { navigator.share({ text }).catch(() => {}); return; }
    window.open("https://wa.me/?text=" + encodeURIComponent(text), "_blank", "noopener");
  }


  // ---------- crop plan ----------
  const STG = window.KV_STAGES;
  const stageName = (k) => (STG[k] && (STG[k][S.lang] || STG[k].en)) || k;
  function fmtDate(iso) {
    const d = new Date(iso + "T00:00:00");
    const loc = { en: "en-IN", hi: "hi-IN", te: "te-IN", bn: "bn-IN" }[S.lang];
    try { return d.toLocaleDateString(loc, { day: "numeric", month: "short", year: "numeric" }); } catch (e) { return iso; }
  }
  function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }

  async function openPlan(crop, keepScroll) {
    S.planCrop = crop;
    const sow = $("sowDate").value || new Date().toISOString().slice(0, 10);
    $("sowDate").value = sow;
    const body = { crop, state: S.state || null, season: S.season || null, irrigated: S.water === "irrigated", sowing_date: sow };
    try {
      const resp = await fetch("/api/plan", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const plan = await resp.json();
      if (!resp.ok) throw new Error(plan.detail || "error");
      renderPlan(plan);
      if (!keepScroll) { $("plan").scrollIntoView({ behavior: "smooth", block: "start" }); speak(planSpeech(plan)); }
    } catch (e) { speak(t("error")); }
  }

  function planSpeech(p) {
    let s = t("say_plan", { crop: p.names[S.lang] || p.names.en, variety: p.variety.name, h1: fmtDate(p.harvest.from), h2: fmtDate(p.harvest.to) });
    if (p.pests[0]) s += t("say_pest", { pest: p.pests[0].name, d: fmtDate(p.pests[0].watch_from) });
    return s;
  }

  function renderPlan(p) {
    S.lastPlan = p;
    $("plan").hidden = false;
    $("planTitle").textContent = `${p.emoji} ${p.names[S.lang] || p.names.en} · ${t("plan_title")}`;
    // variety
    const vc = $("varietyCard"); vc.innerHTML = "";
    vc.appendChild(el("h4", "", "🌰 " + t("variety_title")));
    vc.appendChild(el("div", "vname", p.variety.name));
    const why = el("div", "why"); p.variety.why.forEach((w) => why.appendChild(el("span", "", "✓ " + w))); vc.appendChild(why);
    if (p.alternatives.length) vc.appendChild(el("div", "hint", `${t("also_good")}: ${p.alternatives.map((a) => a.name).join(" · ")}`));
    vc.appendChild(el("div", "fine", p.note));
    // timeline
    const tl = $("timeline"); tl.innerHTML = "";
    const today = new Date().toISOString().slice(0, 10);
    p.stages.forEach((st) => {
      const li = el("li", st.current ? "cur" : (st.end < today ? "past" : ""));
      li.dataset.stage = st.key;
      const head = el("div", "tl-head");
      head.appendChild(el("span", "", `${(STG[st.key] || {}).ico || "•"} ${stageName(st.key)}`));
      head.appendChild(el("span", "tl-date", `${fmtDate(st.start)} – ${fmtDate(st.end)}`));
      if (st.current) head.appendChild(el("span", "tl-now", t("now")));
      li.appendChild(head); li.appendChild(el("div", "tl-task", st.task));
      tl.appendChild(li);
    });
    // pests
    const pc = $("pestCards"); pc.innerHTML = "";
    p.pests.forEach((x) => {
      const c = el("article", "pest");
      c.appendChild(el("h4", "", `${x.kind === "insect" ? "🐛" : "🍂"} ${x.name}`));
      c.appendChild(el("div", "when", `👁️ ${t("watch")}: ${fmtDate(x.watch_from)} – ${fmtDate(x.watch_to)} (${x.stages.map(stageName).join(", ")})`));
      c.appendChild(el("p", "", `${t("signs")}: ${x.signs}`));
      c.appendChild(el("p", "ipm", `🌿 ${t("natural_first")}: ${x.ipm}`));
      c.appendChild(el("p", "chem", `🧪 ${t("only_if")}: ${x.chemical}`));
      pc.appendChild(c);
    });
    // harvest
    const hc = $("harvestCard"); hc.innerHTML = "";
    hc.appendChild(el("h4", "", "🧺 " + t("harvest_title")));
    hc.appendChild(el("div", "hd", `${t("harvest_between")}: ${fmtDate(p.harvest.from)} – ${fmtDate(p.harvest.to)}`));
    hc.appendChild(el("p", "", `${t("signs")}: ${p.harvest.signs}`));
    // safety
    const sl = $("safetyList"); sl.innerHTML = ""; p.safety.forEach((x) => sl.appendChild(el("li", "", x)));
    // variety suggestions for the report form
    const dl = $("varietyList"); dl.innerHTML = "";
    [p.variety, ...p.alternatives].forEach((v) => { const o = document.createElement("option"); o.value = v.name; dl.appendChild(o); });
    renderFarmerResults(p.farmer_results);
  }

  function renderFarmerResults(fr) {
    const box = $("farmerResults"); box.innerHTML = "";
    if (!S.state) { box.appendChild(el("p", "hint", t("need_more"))); return; }
    if (!fr || !fr.count) { box.appendChild(el("p", "hint", t("fr_none"))); return; }
    const sum = el("div", "fr-sum");
    sum.appendChild(el("span", "", `📋 ${fr.count} ${t("fr_reports")}`));
    sum.appendChild(el("span", "", `🌾 ${t("fr_avg")}: ${fr.avg_yield} ${t("q_acre")}`));
    sum.appendChild(el("span", "", `${"★".repeat(Math.round(fr.avg_rating))}`));
    box.appendChild(sum);
    fr.recent.forEach((r) => {
      const row = el("div", "fr-row");
      const left = el("span", "", `🌰 ${r.variety}${r.pesticide ? " · 🧪 " + r.pesticide : ""}`);
      if (r.demo) left.appendChild(el("span", "badge", t("demo_badge")));
      row.appendChild(left);
      row.appendChild(el("span", "", `${r.yield_q_acre} ${t("q_acre")} · ${"★".repeat(r.rating)}`));
      box.appendChild(row);
    });
  }

  const FACES = ["😞", "😕", "😐", "🙂", "😄"];
  function renderFaces() {
    const f = document.querySelector("#ratingBox .faces"); f.innerHTML = "";
    FACES.forEach((face, i) => {
      const b = el("button", "", face); b.type = "button"; b.dataset.rating = String(i + 1);
      b.setAttribute("aria-pressed", String(S.rating === i + 1));
      b.addEventListener("click", () => { S.rating = i + 1; renderFaces(); });
      f.appendChild(b);
    });
  }

  async function submitReport(e) {
    e.preventDefault();
    if (!S.state || !S.planCrop) { speak(t("need_more")); return; }
    const fd = new FormData($("reportForm"));
    const body = { state: S.state, crop: S.planCrop, season: S.season || null, variety: fd.get("variety"),
      pesticide: fd.get("pesticide") || null, yield_q_acre: Number(fd.get("yield_q_acre")), rating: S.rating || 3, demo: !!S.demoReports };
    try {
      const resp = await fetch("/api/reports", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
      const data = await resp.json();
      if (!resp.ok) throw new Error("bad");
      renderFarmerResults(data.summary);
      $("reportForm").reset(); S.rating = 0; renderFaces();
      $("reportMsg").textContent = t("f_thanks"); $("reportMsg").hidden = false;
      speak(t("f_thanks"));
    } catch (err) { $("reportMsg").textContent = t("error"); $("reportMsg").hidden = false; }
  }

  // ---------- wiring ----------
  $("sowDate").addEventListener("change", () => { if (S.planCrop) openPlan(S.planCrop, true); });
  $("planListen").addEventListener("click", () => { if (S.lastPlan) speak(planSpeech(S.lastPlan)); });
  $("reportForm").addEventListener("submit", submitReport);
  $("gpsBtn").addEventListener("click", findState);
  $("soilPhoto").addEventListener("change", (e) => readSoilPhoto(e.target.files[0]));
  $("shareBtn").addEventListener("click", share);
  $("state").addEventListener("change", (e) => { choose("state", e.target.value); if (e.target.value) speak(STATES[e.target.value][S.lang] || STATES[e.target.value].en); });
  $("form").addEventListener("submit", (e) => { e.preventDefault(); submit(); });
  $("talkBtn").addEventListener("click", talk);
  $("listenBtn").addEventListener("click", () => { if (S.lastResult) speak(resultSpeech(S.lastResult)); });
  $("againBtn").addEventListener("click", () => {
    S.state = S.season = S.soil = S.water = ""; S.lastResult = null; $("form").reset();
    $("results").hidden = true; $("plan").hidden = true; S.lastPlan = null; S.planCrop = null; $("bubble").hidden = true; $("photoResult").hidden = true; $("gpsNote").hidden = true; render(); window.scrollTo({ top: 0, behavior: "smooth" });
  });
  render();
  renderFaces();

  // Language gate: first screen, big buttons, then the app starts in that language.
  const gl = $("gateLangs");
  Object.entries(LANGS).forEach(([code, l]) => {
    const b = document.createElement("button");
    b.type = "button"; b.lang = code; b.dataset.lang = code;
    b.innerHTML = `${l.label}<small>${l.sub}</small>`;
    b.addEventListener("click", () => {
      S.lang = code; localStorage.setItem("kv_lang", code); render();
      $("langGate").hidden = true;
      speak(t("welcome"));
    });
    gl.appendChild(b);
  });

  // Small API for automated tests and the recorded demo (no microphone in a headless browser).
  window.KV = {
    useSimulatedMic(on) { S.simulatedMic = !!on; },
    hear(text) { if (S.pendingHear) { S.pendingHear(text); return true; } return false; },
    isListening() { return !!S.pendingHear; },
    matchState, matchKeyword, nearestState, soilFromRGB, state: S,
    demoReports(on) { S.demoReports = !!on; },
  };
})();
