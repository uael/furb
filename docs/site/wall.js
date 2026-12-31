// The recorded run plays once as the page opens, and again by its button. Its end stands in the page itself, so it is there with no script and with reduced motion
const wall = document.querySelector(".wall"), told = document.querySelector(".told span"), clock = document.querySelector(".clock"), again = document.querySelector(".again")
const prog = document.querySelector(".prog"), whole = prog.innerHTML, narrow = matchMedia("(max-width: 1079.98px)")
const end = document.querySelector(".ending p"), renamed = document.querySelector(".renamed"), all = [...wall.children], names = all.map(one => one.lastElementChild.innerHTML), words = told.innerHTML
const rest = () => {
  all.forEach((one, n) => { one.className = ""; one.style.height = ""; one.lastElementChild.innerHTML = names[n] })
  prog.innerHTML = whole; prog.style.height = end.style.visibility = renamed.style.visibility = ""; told.innerHTML = words; told.className = ""; clock.hidden = true; again.hidden = false; told.parentElement.style.height = ""; document.documentElement.classList.remove("plays")
}
async function play(patience = Infinity) {
  const asked = performance.now(), run = await (await fetch("play/wall.json")).json()
  await document.fonts.ready  // or the names are measured in the letters that stand in for ours
  if (performance.now() - asked > patience) return rest()
  all.map(one => one.offsetHeight).forEach((high, n) => { all[n].style.height = high ? high + "px" : "" })  // so nothing below moves when the names come
  all.forEach(one => { one.className = "was"; one.lastElementChild.innerHTML = one.dataset.old.replace(/\S+/g, "<i>$&</i>") })  // a line breaks between words, and never in a date
  prog.style.height = prog.offsetHeight + "px"; prog.innerHTML = ""; end.style.visibility = renamed.style.visibility = "hidden"
  again.hidden = false; told.parentElement.style.height = told.parentElement.offsetHeight + "px"  // as high as with the button of its end
  if (narrow.matches) { told.innerHTML = ""; told.className = "line-now" }  // beside the pictures there is room for the program itself
  clock.hidden = false; again.hidden = true; document.documentElement.classList.remove("plays")
  const begun = performance.now(), wide = innerWidth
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
    if (step > had) { const [, which, count] = run.steps[step - 1]; prog.innerHTML = run.programs[which].slice(0, count).join(""); prog.scrollTop = prog.scrollHeight }
    clock.textContent = `${fast ? "8x speed  " : ""}${Math.floor(real / 1000)} s`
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
