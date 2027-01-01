// Snake above the message box: the game that furb wrote, by the rules of its file, in the recorded window. It plays itself until somebody clicks
{
  const part = document.querySelector(".game"), box = part.querySelector(".snake"), start = part.querySelector(".start"), pad = part.querySelector(".pad")
  const WAYS = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] }, still = matchMedia("(prefers-reduced-motion: reduce)").matches, touch = matchMedia("(pointer: coarse)").matches
  let pre, rows, top, w, h, room, game, best = 0, playing = false, seen = false, timer
  const same = (a, b) => a && b && a[0] === b[0] && a[1] === b[1], within = ([x, y]) => x >= 0 && y >= 0 && x < w && y < h
  const feed = () => { const free = []; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (!game.body.some(one => same(one, [x, y]))) free.push([x, y]); game.food = free[Math.floor(Math.random() * free.length)] }
  const begin = () => { const x = w >> 1, y = h >> 1; game = { body: [[x, y], [x - 1, y], [x - 2, y]], way: "right", turns: [], food: [Math.min(w - 1, x + 4), y], over: 0 } }
  const fit = () => {
    const shown = [...box.querySelectorAll(".w")].find(one => one.offsetWidth)
    if (shown === pre) return
    pre = shown; rows = pre.innerHTML.split("\n"); top = rows.findIndex(one => one.includes("╭"))
    w = rows[top].match(/─/g).length / 2; h = rows.findIndex(one => one.includes("╰")) - top - 1
    room = new DOMParser().parseFromString(rows[top - 1], "text/html").body.textContent.trim().length; begin()
  }
  const turn = way => {
    if (game.over) { if (performance.now() - game.over > 800) begin(); else return }
    const last = game.turns.at(-1) ?? game.way
    if (way !== last && !same([0, 0], WAYS[way].map((one, n) => one + WAYS[last][n])) && game.turns.length < 3) game.turns.push(way)
  }
  const step = () => {
    if (game.turns.length) game.way = game.turns.shift()
    const head = game.body[0].map((one, n) => one + WAYS[game.way][n]), eats = same(head, game.food), rest = eats ? game.body : game.body.slice(0, -1)
    if (!within(head) || rest.some(one => same(one, head))) return game.over = performance.now()
    game.body = [head, ...rest]
    if (eats) { feed(); best = Math.max(best, game.body.length - 3) }
  }
  const near = at => Object.entries(WAYS).map(([way, by]) => [way, at.map((one, n) => one + by[n])]).filter(([, to]) => within(to) && !game.body.slice(0, -1).some(one => same(one, to)))
  const steer = () => {  // the shortest way to the food, else where the most room is
    const reach = from => { const been = new Map([["" + from, 0]]), line = [from]; for (const at of line) for (const [, to] of near(at)) if (!been.has("" + to)) { been.set("" + to, been.get("" + at) + 1); line.push(to) } return been }
    const ways = near(game.body[0]).map(([way, to]) => { const all = reach(to); return [way, all.get("" + game.food) ?? 1e6 - all.size, all.size] })
    const safe = ways.filter(one => one[2] >= game.body.length); return (safe.length ? safe : ways).sort((a, b) => a[1] - b[1])[0]?.[0] ?? game.way
  }
  const draw = () => {
    const score = `${game.body.length - 3}`, told = playing ? game.over ? [["game over, an arrow starts again", "game over"], "x639"] : [["arrows steer, esc pauses", "arrows steer"], "x580"] : [[touch ? "tap to play" : "click to play"], "x446"]
    const wide = room - 7 - score.length - `  best ${best}   `.length - 8, says = (told[0].find(one => one.length <= wide) ?? "").padEnd(wide)
    const lead = rows[top].match(/^ */)[0], out = [...rows]
    out[top - 1] = `${lead}<b>Snake  </b><i class=x446>${score}</i><i class=x447>  best ${best}   </i><i class=${told[1]}>${says}</i> <i class=x447>close ✕</i>`
    for (let y = 0; y < h; y++) {
      const look = Array(w).fill("")
      game.body.forEach((one, n) => { if (one[1] === y) look[one[0]] = n ? "x641" : "x640" })
      if (game.food?.[1] === y) look[game.food[0]] = "x639"
      out[top + 1 + y] = `${lead}<i class=x447>│</i>${look.map(one => one === "x639" ? "<i class=x639>◆ </i>" : one ? `<i class="cell ${one}">  </i>` : "  ").join("")}<i class=x447>│</i>`
    }
    pre.innerHTML = out.join("\n")
  }
  const tick = () => {
    clearTimeout(timer); fit()
    if (!game.over && (playing || seen && !still)) { if (!playing) game.way = steer(); step() }
    draw()
    if (!playing && game.over) return timer = setTimeout(() => { begin(); tick() }, 1500)
    if (playing || seen && !still) timer = setTimeout(tick, playing ? 200 : 130)
  }
  const takes = () => { box.focus({ preventScroll: true }); if (playing) return; playing = true; fit(); begin(); pad.hidden = !touch; start.textContent = "Pause"; if (!pad.hidden) pad.scrollIntoView({ block: "nearest" }); draw(); clearTimeout(timer); timer = setTimeout(tick, 600) }
  const leaves = () => { if (!playing) return; playing = false; pad.hidden = true; start.textContent = "Play"; box.blur(); tick() }
  box.tabIndex = 0; box.setAttribute("role", "application"); box.setAttribute("aria-label", "Snake. Press Enter to play, arrow keys to steer, Escape to pause")
  box.onclick = takes
  box.onkeydown = event => {
    const way = event.key.replace("Arrow", "").toLowerCase()
    if (event.key === "Enter" && !playing) takes()
    else if (event.key === "Escape") leaves()
    else if (playing && WAYS[way]) { event.preventDefault(); turn(way) }
  }
  start.hidden = false; start.onmousedown = event => event.preventDefault(); start.onclick = () => playing ? leaves() : takes()
  pad.onclick = event => { const way = event.target.dataset.way; if (way) turn(way) }
  addEventListener("pointerdown", event => { if (!event.target.closest(".game figure")) leaves() })
  addEventListener("resize", () => { const was = pre; fit(); if (pre !== was) draw() })
  fit()
  for (let n = 0; n < 600 && game.body.length < 14 && !game.over; n++) { game.way = steer(); step() }  // who comes by meets a game that is under way
  draw()
  new IntersectionObserver(all => { seen = all.at(-1).isIntersecting; if (!seen) leaves(); if (seen) tick(); else clearTimeout(timer) }, { threshold: .3 }).observe(box)
}
