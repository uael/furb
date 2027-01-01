const still = matchMedia("(prefers-reduced-motion: reduce)").matches, all = (at, from = document) => [...from.querySelectorAll(at)], one = (at, from = document) => from.querySelector(at)

// Plays what really happened at its own pace while somebody sees it, and begins again after a rest. draw(null) shows the end
function play(box, { end, draw, rest = 5, next }) {
  let at = 0, last = 0, seen = false, on = false
  const go = now => {
    if (!seen || document.hidden) return on = false
    at += last ? Math.min(.1, (now - last) / 1000) : 0; last = now
    if (at < end()) draw(at)
    else if (at < end() + rest) { if (on !== "rests") { on = "rests"; draw(null) } }
    else { at = 0; on = true; next?.() }
    requestAnimationFrame(go)
  }
  const begin = () => { if (seen && !on) { on = true; last = 0; requestAnimationFrame(go) } }
  draw(null)
  if (!still) { new IntersectionObserver(now => { seen = now.at(-1).isIntersecting; begin() }, { rootMargin: "-25% 0px -25% 0px" }).observe(box); document.addEventListener("visibilitychange", begin) }
  return { again() { at = 0; last = 0; on &&= true; if (still) draw(null) } }
}

// The two runs of upgrade(): the lane, the line of the code, and each package
{
  const box = one(".runs"), runs = JSON.parse(one("#runs").textContent), lines = all(".live .code code", box), packs = all(".packs li", box)
  let now = "second"
  const lane = name => one(`.race[data-run=${name}]`, box), whole = Math.max(runs.first.end, runs.second.end), put = (at, text) => { if (at.textContent !== text) at.textContent = text }
  const draw = at => {
    const run = runs[now], own = lane(now), plays = at !== null, time = plays ? at : run.end, lit = run.lines.findLast(([from]) => from <= time)?.[2] ?? []
    box.classList.toggle("playing", plays)
    for (const name in runs) { const mine = lane(name), its = name === now && plays; mine.classList.toggle("playing", its); const to = (its ? time : runs[name].end) / whole * 100 + "%"; mine.style.setProperty("--at", to); one(".head", mine).style.left = to; put(one(".secs", mine), Math.round(its ? time : runs[name].end) + "") }
    put(one(".calls", lane("first")), (now === "first" && plays ? run.model.filter(([from]) => from <= time).length : 10) + "")
    lines.forEach((line, n) => line.classList.toggle("on", plays && lit.includes(n)))
    for (const row of packs) {
      const its = run.packs[row.dataset.pack]; let state = "off", told = ""
      if (its) { const { from, ask, done } = its; [state, told] = time < from ? ["wait", ""] : time >= done ? ask ? ["fixed", "code changed, passed"] : ["done", "passed"] : !ask || time < ask[0] ? ["going", "testing"] : time < ask[1] ? ["asks", "the model writes"] : ["going", "testing again"] }
      row.className = state; put(row.lastElementChild, told)
    }
    for (const pick of all(".pick button", box)) { pick.classList.toggle("on", pick.dataset.run === now); pick.ariaPressed = pick.dataset.run === now }
  }
  const film = play(box, { end: () => runs[now].end, draw, rest: 4, next() { now = now === "first" ? "second" : "first" } })
  box.addEventListener("click", it => { const to = it.target.closest("[data-run]"); if (to) { now = to.dataset.run; film.again(); if (still) draw(null) } })
}

// The skill by tests, step by step
{
  const box = one(".tdd"), steps = all(".steps li", box), secs = one(".wish .secs", box), end = +steps.at(-1).dataset.to
  play(one(".steps", box), { end: () => end, rest: 7, draw(at) {
    box.classList.toggle("playing", at !== null)
    for (const step of steps) { const from = +step.dataset.from, to = +step.dataset.to; step.classList.toggle("on", at !== null && at >= from && at < to); step.classList.toggle("past", at === null || at >= to); step.style.setProperty("--p", Math.max(0, Math.min(1, ((at ?? end) - from) / (to - from)))) }
    const text = Math.round(at ?? 27) + ""; if (secs.textContent !== text) secs.textContent = text
  } })
}

// What a terminal said, line by line, then the prompt waits
for (const box of all(".own .panel:has(.said)")) {
  const rows = all(".said code > span", box); for (const { lastChild: end } of rows) if (end.data) end.data = end.data.replace(/\n$/, "")
  play(box, { end: () => rows.length * .5, rest: 14, draw(at) { const last = at === null ? rows.length - 1 : Math.floor(at / .5); rows.forEach((row, n) => { row.classList.toggle("hid", n > last); row.classList.toggle("here", n === last) }) } })
}

// The page in Notion, line by line in the 3 seconds that it took
{
  const box = one(".desk"), parts = all(".sheet h3, .sheet li, .at", box)
  play(box, { end: () => 3, rest: 9, draw(at) { box.classList.toggle("writing", at !== null); parts.forEach((part, n) => part.classList.toggle("hid", at !== null && at < .5 + n * 2.2 / parts.length)) } })
}

// Ten tasks for each agent: who pays less is done sooner. One task under the pointer shows what each agent paid for it
{
  const box = one(".chart"), rows = all(".row", box).map(row => ({ sum: one("strong", row), boxes: all("i", row), costs: all("i", row).map(it => +it.dataset.cost) })), told = one(".told", box), plain = told.innerHTML, pace = 3.4
  const end = Math.max(...rows.map(row => row.costs.reduce((a, b) => a + b))) / pace
  play(box, { end: () => end, rest: 1e9, draw(at) { for (const row of rows) { let left = at === null ? 1e9 : at * pace; row.boxes.forEach((it, n) => { const part = Math.max(0, Math.min(1, left / row.costs[n])); left -= row.costs[n]; it.style.setProperty("--f", part.toFixed(3)) }); } } })
  const show = it => {
    const task = it?.dataset.task, set = it?.closest(".set")
    for (const each of all(".boxes i", box)) each.classList.toggle("look", !!task && each.dataset.task === task && each.closest(".set") === set)
    told.innerHTML = task ? `<b>${task}</b> ${all(".row", set).map(row => `${one("b", row).textContent} <b>$${one(`[data-task="${task}"]`, row).dataset.cost}</b>`).join(", ")}` : plain
  }
  box.addEventListener("pointerover", it => show(it.target.closest(".boxes i"))); box.addEventListener("pointerleave", () => show()); box.addEventListener("click", it => show(it.target.closest(".boxes i")))
}
