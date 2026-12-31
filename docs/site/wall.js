// The Desktop stands at the end of the recorded run, with the new names, and the button plays it from its start. That end stands in the page itself, so it is there with no script
const part = document.querySelector(".shots"), all = [...part.querySelector(".wall").children], clock = part.querySelector(".clock"), again = part.querySelector(".again")
const prog = part.querySelector(".prog"), whole = prog.innerHTML
const rest = () => { all.forEach(one => { one.className = "" }); prog.innerHTML = whole; prog.style.height = ""; clock.hidden = true; again.hidden = false }
async function play() {
  const run = await (await fetch("play/wall.json")).json()
  const last = run.programs.length - 1, long = run.fast.reduce((sum, [one, other]) => sum + (other - one) * 7, run.over)
  prog.style.height = prog.offsetHeight + "px"; prog.innerHTML = "<code class=c>Thinking</code>"  // so nothing below moves while it is written
  clock.hidden = false; again.hidden = true
  const begun = performance.now(), wide = innerWidth
  let step = 0
  const draw = () => {
    const at = performance.now() - begun
    if (at >= run.over + 200 || innerWidth != wide) return rest()  // the height above was measured in this width
    let real = at, fast = false
    for (const [from, to] of run.fast) { real += Math.max(0, Math.min(at, to) - from) * 7; fast ||= at > from && at < to }
    all.forEach((one, n) => {
      const [begins, ends] = run.looked[n]
      one.className = at >= run.named[n] ? "" : at >= run.wrote[n] ? "wrote" : at >= begins && at < ends ? "looks" : "was"
    })
    const had = step
    while (step < run.steps.length && run.steps[step][0] <= at) step++
    if (step > had) {
      const [, which, count] = run.steps[step - 1]
      if (which < last) prog.innerHTML = run.programs[which].slice(0, count).join("")
      else {
        if (!prog.querySelector(".fold")) prog.innerHTML = whole
        const fold = prog.querySelector(".fold"), codes = [...prog.querySelectorAll("code:not(.fold)")]
        codes.forEach((one, n) => one.classList.toggle("yet", n >= count))  // what is not written yet stands there faint
        fold.classList.toggle("yet", codes[codes.findIndex(one => one.closest(".folded")) + prog.querySelectorAll(".folded code").length - 1].classList.contains("yet"))
      }
    }
    clock.textContent = `${fast ? "8x speed  " : ""}${Math.floor(real / 1000)} of ${Math.round(long / 1000)} s`
    requestAnimationFrame(draw)
  }
  draw()
}
const both = part.querySelector(".both"), more = both.parentElement.querySelector(".more")
both.classList.add("cut"); more.hidden = false
more.onclick = () => { both.classList.remove("cut"); prog.style.height = ""; more.hidden = true; both.parentElement.classList.add("open"); both.parentElement.scrollIntoView() }
both.onpointerover = both.onpointerleave = event => {  // a picture and the line that names it light together
  for (const old of both.querySelectorAll(".at")) old.classList.remove("at")
  const one = event.target.closest(".wall li, .prog [data-n]"), n = one && (one.dataset.n ?? all.indexOf(one))
  if (!one) return
  const line = prog.querySelector(`[data-n="${n}"]`)
  for (const it of [all[n], line?.offsetParent ? line : prog.querySelector(".fold")]) it?.classList.add("at")
}
again.onclick = () => play().catch(rest)
again.hidden = false
