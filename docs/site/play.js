// A recorded session of the window plays by its button, and that of the game once when a reader comes to it. Its end stands in the page itself, so it is there with no script and with reduced motion
for (const part of document.querySelectorAll(".run, .game")) {
  const game = part.classList.contains("game"), clock = part.querySelector(".clock"), again = part.querySelector(".again")
  const prog = part.querySelector(".prog")
  const inked = count => prog.querySelectorAll("code").forEach((one, n) => one.classList.toggle("yet", n >= count))  // what the model has not written yet stands there faint
  const seen = margin => new Promise(done => new IntersectionObserver((all, one) => { if (all.some(it => it.isIntersecting)) { one.disconnect(); done() } }, { rootMargin: margin }).observe(part.querySelector(".window")))
  let turn = 0
  async function play(begins) {
    const mine = ++turn, pre = [...part.querySelectorAll(".w")].find(one => one.offsetWidth), end = pre.end ??= pre.innerHTML  // a press while it waits finds the first frame there
    const rest = () => { pre.innerHTML = end; pre.style.height = prog.style.height = ""; if (!game) { inked(1e9); clock.hidden = true } again.hidden = false }
    try {
      const { rows, frames, speed, fast, over } = await (await fetch(`play/${game ? "game-" : ""}${pre.classList[1]}-${pre.classList[2]}.json`)).json(), loop = game || await (await fetch("play/loop.json")).json()
      if (mine !== turn) return  // pressed again while the file was on its way
      const show = n => { pre.innerHTML = frames[n][1].map(row => rows[row]).join("\n") }
      pre.style.height = pre.offsetHeight + "px"; if (!game) { prog.style.height = prog.offsetHeight + "px"; inked(0) } show(0)
      await begins
      if (mine !== turn) return
      again.hidden = true
      if (!game) clock.hidden = false
      const begun = performance.now()
      let next = 1, written = 0
      const draw = () => {
        const at = performance.now() - begun, before = next
        if (at >= over || !pre.offsetWidth) return rest()  // closed by the way back, or another width shows another window
        while (next < frames.length && frames[next][0] <= at) next++
        if (next > before) show(next - 1)
        requestAnimationFrame(draw)
        if (game) return
        const real = at + Math.max(0, at - fast) * (speed - 1), had = written
        while (written < loop.steps.length && loop.steps[written][0] <= real) written++
        if (written > had) inked(loop.steps[written - 1][1])
        clock.textContent = `${at > fast ? `${speed}x speed  ` : ""}${Math.floor(real / 1000)} s`
      }
      draw()
    } catch { rest() }
  }
  if (game) {
    const both = part.querySelector(".both"), more = part.querySelector(".more")
    both.classList.add("cut"); more.hidden = false
    more.onclick = () => { both.classList.remove("cut"); more.hidden = true }
  }
  again.hidden = false
  again.onclick = () => play()
  if (!game) {  // the card at the top opens into the whole session by its address, so its end is there with no script
    const frame = part.closest(".frame"), start = frame.querySelector(".brief button")
    start.onclick = () => { location.hash = frame.id; play() }
    start.hidden = false
    continue
  }
  if (!matchMedia("(prefers-reduced-motion: reduce)").matches) seen("100% 0px").then(() => play(seen("-35% 0px")))
}
