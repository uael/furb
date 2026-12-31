// As the page opens, the recorded run plays from where the model writes the last program, which stands there faint from the first moment on. Its button plays all of it. Its end stands in the page itself, so it is there with no script and with reduced motion
const wall = document.querySelector(".wall"), told = document.querySelector(".told span"), clock = document.querySelector(".clock"), again = document.querySelector(".again")
const prog = document.querySelector(".prog"), whole = prog.innerHTML, narrow = matchMedia("(max-width: 1079.98px)")
const end = document.querySelector(".ending p"), renamed = document.querySelector(".renamed"), all = [...wall.children], names = all.map(one => one.lastElementChild.innerHTML), words = told.innerHTML
const inked = (codes, count) => codes.forEach((one, n) => one.classList.toggle("yet", n >= count))
const rest = () => {
  all.forEach((one, n) => { one.className = ""; one.style.height = ""; one.lastElementChild.innerHTML = names[n] })
  prog.innerHTML = whole; prog.style.height = ""; end.classList.remove("yet"); renamed.classList.remove("yet"); told.innerHTML = words; told.className = ""; clock.hidden = true; again.hidden = false; told.parentElement.style.height = ""; document.documentElement.classList.remove("plays")
}
async function play(patience) {
  const asked = performance.now(), run = await (await fetch("play/wall.json")).json()
  await document.fonts.ready  // or the names are measured in the letters that stand in for ours
  if (patience && performance.now() - asked > patience) return rest()
  const last = run.programs.length - 1, from = patience ? run.steps.find(one => one[1] == last)[0] - 500 : 0, long = run.fast.reduce((sum, [one, other]) => sum + (other - one) * 7, run.over)
  all.map(one => one.offsetHeight).forEach((high, n) => { all[n].style.height = high ? high + "px" : "" })  // so nothing below moves when the names come
  all.forEach(one => { one.className = "was"; one.lastElementChild.innerHTML = one.dataset.old.replace(/\S+/g, "<i>$&</i>") })  // a line breaks between words, and never in a date
  prog.style.height = prog.offsetHeight + "px"; prog.innerHTML = from ? whole : "<code class=c>Thinking</code>"; inked(prog.querySelectorAll("code"), from ? 0 : 1); end.classList.add("yet"); renamed.classList.add("yet")
  again.hidden = false; told.parentElement.style.height = told.parentElement.offsetHeight + "px"  // as high as with the button of its end
  if (narrow.matches) { told.innerHTML = ""; told.className = "line-now" }  // beside the pictures there is room for the program itself
  clock.hidden = false; again.hidden = true; document.documentElement.classList.remove("plays")
  const begun = performance.now() - from, wide = innerWidth
  let next = 0, step = 0
  const draw = () => {
    const at = performance.now() - begun
    if (at >= run.over + 200 || innerWidth != wide) return rest()  // each height above was measured in this width
    let real = at, fast = false
    for (const [from, to] of run.fast) { real += Math.max(0, Math.min(at, to) - from) * 7; fast ||= at > from && at < to }
    all.forEach((one, n) => {
      const [begins, ends] = run.looked[n], is = at >= run.named[n] ? "new" : at >= run.wrote[n] ? "wrote" : at >= begins && at < ends ? "looks" : "was"
      if (one.className == is) return
      one.className = is
      if (is == "new") one.lastElementChild.innerHTML = names[n]
    })
    const before = next
    while (next < run.lines.length && run.lines[next][0] <= at) next++
    if (next > before && narrow.matches) told.innerHTML = run.lines[next - 1][1]
    const had = step
    while (step < run.steps.length && run.steps[step][0] <= at) step++
    if (step > had) { const [, which, count] = run.steps[step - 1]; 
      if (which < last) { if (!from) prog.innerHTML = run.programs[which].slice(0, count).join("") }
      else {
        if (!prog.querySelector(".fold")) prog.innerHTML = whole
        const fold = prog.querySelector(".fold"), codes = [...prog.querySelectorAll("code:not(.fold)")]
        inked(codes, count); fold.classList.toggle("yet", codes[codes.findIndex(one => one.closest(".folded")) + prog.querySelectorAll(".folded code").length - 1].classList.contains("yet"))
      }
    }
    clock.textContent = `${fast ? "8x speed  " : ""}${Math.floor(real / 1000)} of ${Math.round(long / 1000)} s`
    requestAnimationFrame(draw)
  }
  draw()
}
for (const both of document.querySelectorAll(".both")) {  // twelve pictures and the program without most of its names, and all with no script
  const more = both.parentElement.querySelector(".more")
  both.classList.add("cut"); more.hidden = false
  more.onclick = () => { both.classList.remove("cut"); more.hidden = true }
}
const both = document.querySelector(".both")
both.onpointerover = both.onpointerleave = event => {  // a picture and the line that names it light together
  for (const old of both.querySelectorAll(".at")) old.classList.remove("at")
  const one = event.target.closest(".wall li, .prog [data-n]"), n = one && (one.dataset.n ?? all.indexOf(one))
  if (!one) return
  const line = prog.querySelector(`[data-n="${n}"]`)
  for (const it of [all[n], line?.offsetParent ? line : prog.querySelector(".fold")]) it?.classList.add("at")
}
again.onclick = () => play().catch(rest)
if (document.documentElement.classList.contains("plays") && !document.hidden) play(1200).catch(rest)
else rest()
