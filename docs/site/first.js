const still = matchMedia("(prefers-reduced-motion: reduce)").matches, all = (at, from = document) => [...from.querySelectorAll(at)], one = (at, from = document) => from.querySelector(at)

// Plays what really happened at its own pace while somebody sees it, and begins again after a rest. draw(null) shows the end
function play(box, { end, rest, draw }) {
  let at = 0, last = 0, seen = false, on = false
  const go = now => {
    if (!seen || document.hidden) return on = false
    at += last ? Math.min(.1, (now - last) / 1000) : 0; last = now
    if (at < end) draw(at)
    else if (at < end + rest) { if (on !== "rests") { on = "rests"; draw(null) } }
    else { at = 0; on = true }
    requestAnimationFrame(go)
  }
  const begin = () => { if (seen && !on) { on = true; last = 0; requestAnimationFrame(go) } }
  draw(null)
  if (!still) { new IntersectionObserver(now => { seen = now.at(-1).isIntersecting; begin() }, { rootMargin: "-25% 0px -25% 0px" }).observe(box); document.addEventListener("visibilitychange", begin) }
}

// The skill by tests and one reply, step by step. data-slow plays what is over too fast to see that many times slower
for (const table of all(".steps")) {
  const box = table.closest("section"), steps = all("li", table), secs = one(".wish .secs", box), end = +steps.at(-1).dataset.to, slow = +(table.dataset.slow ?? 1)
  play(table, { end: end * slow, rest: 7, draw(now) {
    const at = now === null ? null : now / slow
    box.classList.toggle("playing", at !== null)
    for (const step of steps) { const from = +step.dataset.from, to = +step.dataset.to; step.classList.toggle("on", at !== null && at >= from && at < to); step.classList.toggle("past", at === null || at >= to); step.style.setProperty("--p", Math.max(0, Math.min(1, ((at ?? end) - from) / (to - from)))) }
    const text = Math.round(at ?? end) + ""; if (secs && secs.textContent !== text) secs.textContent = text
  } })
}

// The tries of each agent: who pays less is done sooner. One task under the pointer shows what each agent paid for each try of it
{
  const box = one(".chart"), rows = all(".row", box).map(row => ({ sum: one("strong", row), boxes: all("i", row), costs: all("i", row).map(it => +it.dataset.cost) })), told = one(".told", box), plain = told.innerHTML, pace = 6.8
  const end = Math.max(...rows.map(row => row.costs.reduce((a, b) => a + b))) / pace
  play(box, { end, rest: 1e9, draw(at) { for (const row of rows) { let left = at === null ? 1e9 : at * pace; row.boxes.forEach((it, n) => { const part = Math.max(0, Math.min(1, left / row.costs[n])); left -= row.costs[n]; it.style.setProperty("--f", part.toFixed(3)) }); } } })
  const show = it => {
    const task = it?.dataset.task, set = it?.closest(".set")
    for (const each of all(".boxes i", box)) each.classList.toggle("look", !!task && each.dataset.task === task && each.closest(".set") === set)
    told.innerHTML = task ? `<b>${task}</b> ${all(".row", set).map(row => `${one("b", row).textContent} ${all(`[data-task="${task}"]`, row).map(it => `<b>$${it.dataset.cost}</b>`).join(" and ")}`).join(", ")}` : plain
  }
  box.addEventListener("pointerover", it => show(it.target.closest(".boxes i"))); box.addEventListener("pointerleave", () => show()); box.addEventListener("click", it => show(it.target.closest(".boxes i")))
}
