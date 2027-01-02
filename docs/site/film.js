// A recorded window, played as text: each row that changed is set anew. It opens on its result for a moment, since its first rows are an empty window, then plays from the start. A press on a step goes there. With calm motion the moment of data-still stands, and with no script its end
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches
for (const box of document.querySelectorAll("[data-film-text]")) {
  const pre = box.querySelector("pre"), steps = [...box.querySelectorAll(".step")], clock = box.querySelector(".clock"), halt = box.querySelector(".halt")
  const slim = matchMedia("(max-width: 700px)")  // the same run in a narrow window, for a phone
  let film, lines, shown = [], n = 0, at = 0, last = 0, rest = 2.5, seen = false, on = false, held = calm
  const starts = () => film.steps.reduce((all, [from, to, speed, hold]) => [...all, all.at(-1) + (to - from) / speed + hold], [0])
  const still = () => { const t = +box.dataset.still, k = film.steps.findIndex(([from, to]) => from <= t && t <= to); return k < 0 ? film.begun.at(-1) - .01 : film.begun[k] + (t - film.steps[k][0]) / film.steps[k][2] }  // data-still is the second of the take that stands for all of it, else its end
  const draw = () => {
    const begun = film.begun, k = Math.min(film.steps.length - 1, begun.findLastIndex(it => it <= at)), [from, to, speed] = film.steps[k], t = Math.min(to, from + (at - begun[k]) * speed)
    if (n && film.frames[n - 1][0] > t) { n = 0; shown = [] }
    const next = [...shown], [col, of] = film.steps[k][4] ?? [0, film.columns]; if (pre.dataset.cut !== `${col} ${of}`) { pre.dataset.cut = `${col} ${of}`; pre.style.setProperty("--from", col); pre.style.setProperty("--of", of) }
    while (n < film.frames.length && film.frames[n][0] <= t) for (const [y, row] of film.frames[n++][1]) next[y] = row
    next.forEach((row, y) => { if (row !== shown[y]) lines[y].innerHTML = film.rows[row] }); shown = next
    steps.forEach((it, i) => { it.style.setProperty("--p", Math.max(0, Math.min(1, (at - begun[i]) / (begun[i + 1] - begun[i])))); it.toggleAttribute("aria-current", i === k) })
    box.dataset.step = k
    const sent = film.steps[0][1], text = `${Math.max(0, Math.round(Math.min(t, film.steps.at(-1)[0]) - sent))} s`; if (clock && clock.textContent !== text) clock.textContent = text
  }
  const go = now => {
    if (!seen || held || document.hidden) return on = false
    const past = last ? Math.min(.1, (now - last) / 1000) : 0; last = now
    if (rest > 0) { if ((rest -= past) <= 0) at = 0 } else at += past
    if (at > film.begun.at(-1)) at = 0
    draw(); requestAnimationFrame(go)
  }
  const begin = () => { if (film && seen && !held && !on) { on = true; last = 0; requestAnimationFrame(go) } }
  const load = async () => {
    const from = slim.matches && box.dataset.phone || box.dataset.filmText
    if (film?.from !== from) { film = { ...await (await fetch(from)).json(), from }; film.begun = starts(); lines = undefined; shown = []; n = 0; at = 0 }
    if (!lines) { const high = Math.max(...film.frames.flatMap(it => it[1].map(one => one[0]))) + 1; pre.replaceChildren(...Array.from({ length: high }, () => document.createElement("div"))); lines = [...pre.children]; at = calm || rest > 0 ? still() : 0; draw() }
  }
  steps.forEach((it, i) => it.addEventListener("click", async () => { await load(); rest = 0; at = film.begun[i] + (calm ? film.begun[i + 1] - film.begun[i] - .01 : 0); held = calm; halt?.setAttribute("aria-pressed", held); draw(); begin() }))
  halt?.addEventListener("click", () => { held = !held; halt.setAttribute("aria-pressed", held); begin() })
  halt?.setAttribute("aria-pressed", held)
  new IntersectionObserver(async (now, eye) => { if (now.at(-1).isIntersecting) { eye.disconnect(); await load(); begin() } }, { rootMargin: "100% 0px" }).observe(box)  // a screen ahead, so that nobody sees the picture change
  new IntersectionObserver(now => { seen = now.at(-1).isIntersecting; begin() }, { rootMargin: "-25% 0px -25% 0px" }).observe(box)
  slim.addEventListener("change", async () => { if (film) { await load(); begin() } })
  document.addEventListener("visibilitychange", begin)
}
