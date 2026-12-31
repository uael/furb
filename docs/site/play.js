// The recorded session plays once as the page opens, and again by its button. Its end stands in the page itself, so it is there with no script and with reduced motion
const run = document.querySelector(".run"), told = document.querySelector(".told span"), again = document.querySelector(".again"), words = told.textContent
const rest = () => { document.documentElement.classList.remove("plays"); again.style.visibility = "" }
again.hidden = false; again.style.visibility = "hidden"  // it keeps its place, so nothing below it moves
async function play(patience = Infinity) {
  const asked = performance.now(), pre = [...run.children].find(one => one.offsetWidth), end = pre.innerHTML
  const { rows, frames, fast, over } = await (await fetch(`play/${pre.classList[1]}-${pre.classList[2]}.json`)).json()
  if (performance.now() - asked > patience) return rest()
  const begun = performance.now()
  let next = 0
  again.style.visibility = "hidden"
  pre.style.height = pre.offsetHeight + "px"
  const draw = () => {
    const at = performance.now() - begun, before = next
    if (at >= over) { pre.innerHTML = end; pre.style.height = ""; told.textContent = words; return rest() }
    while (next < frames.length && frames[next][0] <= at) next++
    if (next > before) pre.innerHTML = frames[next - 1][1].map(n => rows[n]).join("\n")
    told.textContent = at > fast[0] && at < fast[1] ? "8 times as fast while GitHub runs the tests" : words
    document.documentElement.classList.remove("plays")
    requestAnimationFrame(draw)
  }
  draw()
}
again.onclick = () => play().catch(rest)
if (document.documentElement.classList.contains("plays") && !document.hidden) play(1200).catch(rest)
else rest()
