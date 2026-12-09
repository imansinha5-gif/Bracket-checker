(function () {
  const COLORS = { push: "#16a34a", pop: "#2563eb", skip: "#9ca3af", error: "#dc2626", done: "#16a34a", start: "#6b7280" };
  const $ = (id) => document.getElementById(id);
  const el = {
    text: $("text"), example: $("example"), speed: $("speed"), speedVal: $("speedVal"),
    result: $("result"), caret: $("caret"), step: $("step"), stepVal: $("stepVal"), play: $("play"),
    view: $("text-view"), message: $("message"), stack: $("stack"), trace: $("trace").querySelector("tbody"),
  };

  let text = "", steps = [], playing = false, timer = null, reqId = 0;

  function esc(s) {
    return String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  function renderText(step) {
    const cur = step.index;
    let html = "";
    [...text].forEach((ch, i) => {
      const c = ch === " " ? "&nbsp;" : esc(ch);
      if (cur !== null && i === cur) html += `<span class="cur" style="background:${COLORS[step.action]}">${c}</span>`;
      else if (cur !== null && i < cur) html += `<span class="done">${c}</span>`;
      else html += `<span class="todo">${c}</span>`;
    });
    el.view.innerHTML = html;
  }

  function renderStack(stack) {
    if (!stack.length) { el.stack.innerHTML = '<div class="empty">(empty)</div>'; return; }
    el.stack.innerHTML = stack.slice().reverse().map(([b, idx], k) =>
      `<div class="item">${esc(b)}<small> (idx ${idx})</small>${k === 0 ? ' <span class="top">&larr; top</span>' : ""}</div>`
    ).join("");
  }

  function show(k) {
    const s = steps[k], n = steps.length - 1;
    renderText(s);
    renderStack(s.stack);
    const cls = s.action === "error" ? "bad" : s.action === "done" ? "ok" : "info";
    el.message.className = "banner " + cls;
    el.message.innerHTML = `<strong>Step ${k} of ${n}: ${esc(s.action.toUpperCase())}</strong>\n\n${esc(s.message)}`;
    el.step.value = k;
    el.stepVal.textContent = k;
  }

  function renderTable() {
    el.trace.innerHTML = steps.map((s, k) =>
      `<tr><td>${k}</td><td>${s.index === null ? "" : s.index}</td><td class="mono">${esc(s.char || "")}</td>` +
      `<td>${esc(s.action.toUpperCase())}</td><td class="mono">${esc(s.stack.map((x) => x[0]).join("") || "(empty)")}</td>` +
      `<td>${esc(s.message)}</td></tr>`
    ).join("");
  }

  function stop() {
    playing = false;
    clearTimeout(timer);
    el.play.textContent = "▶ Play animation";
  }

  async function run() {
    stop();
    text = el.text.value;
    const mine = ++reqId;
    let data;
    try {
      const res = await fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text }),
      });
      data = await res.json();
      if (!res.ok) throw new Error(data.error || "Request failed");
    } catch (err) {
      if (mine !== reqId) return;
      el.result.className = "banner bad";
      el.result.textContent = "⚠️ " + err.message;
      el.caret.hidden = true;
      return;
    }
    if (mine !== reqId) return; // a newer request superseded this one

    steps = data.steps;
    if (data.balanced) {
      el.result.className = "banner ok";
      el.result.textContent = "✅ BALANCED: every bracket is matched in the correct order.";
      el.caret.hidden = true;
    } else {
      el.result.className = "banner bad";
      el.result.textContent = "❌ NOT BALANCED: " + data.reason;
      el.caret.textContent = text + "\n" + " ".repeat(data.error_index) + "^";
      el.caret.hidden = false;
    }
    const n = steps.length - 1;
    el.step.max = n;
    el.step.disabled = n === 0;
    el.play.disabled = n === 0;
    renderTable();
    show(n);
  }

  function play() {
    if (playing) { stop(); return; }
    playing = true;
    el.play.textContent = "⏹ Stop";
    let k = 0;
    const tick = () => {
      if (!playing) return;
      show(k);
      if (k >= steps.length - 1) { stop(); return; }
      k++;
      timer = setTimeout(tick, parseFloat(el.speed.value) * 1000);
    };
    tick();
  }

  let debounce;
  el.text.addEventListener("input", () => { el.example.value = ""; clearTimeout(debounce); debounce = setTimeout(run, 200); });
  el.example.addEventListener("change", () => { el.text.value = el.example.value || el.text.value; run(); });
  el.step.addEventListener("input", () => { stop(); show(parseInt(el.step.value, 10)); });
  el.speed.addEventListener("input", () => { el.speedVal.textContent = el.speed.value; });
  el.play.addEventListener("click", play);

  run();
})();
