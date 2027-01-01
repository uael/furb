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

// Both runs begin together, once they are loaded and seen. Until then, and with no script, each picture shows its end
if (!still) {
  const films = all("[data-film]"), loaded = Promise.all(films.map(async it => URL.createObjectURL(await (await fetch(it.dataset.film)).blob())))
  new IntersectionObserver(async (now, eye) => { if (now.at(-1).isIntersecting) { eye.disconnect(); (await loaded).forEach((film, n) => films[n].src = film) } }, { rootMargin: "0px 0px -35% 0px" }).observe(films[0])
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
