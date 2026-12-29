// Each task is a row with a mark for each agent. An empty mark lost the task.
const chart = document.getElementById("chart"), tip = chart.querySelector(".tip"), MEASURES = {
  usd: { at: 0, says: v => "$" + v.toFixed(2), about: "Cost of each task at list price" },
  calls: { at: 1, says: (v, whole) => whole ? String(v) : v.toFixed(0), about: "Replies from the model for each task" },
  output: { at: 2, says: v => v.toFixed(1) + "k", about: "Tokens that the model wrote for each task" },
}
const parts = task => { const [, repo, work] = task.match(/^(obsidian-linter|psd-tools|happy-dom|[a-z]+)-(.+)$/); return [repo, work.replaceAll("-", " ")] }
const mean = values => values.reduce((sum, one) => sum + one, 0) / values.length
const mark = (who, more = "") => `<i class="mk ${who}${more}"></i>`
let open_ = null
function tells(row) {
  open_?.classList.remove("on-it"); open_ = row
  if (!row) return tip.hidden = true
  row.classList.add("on-it")
  const { who, tasks } = RUNS[picked("model")], [repo, work] = parts(row.dataset.task)
  tip.innerHTML = `<b>${repo}</b> ${work}<table><tr><th></th><th>cost</th><th>replies</th><th>written</th><th>tests passed</th></tr>${who.map(one => { const [usd, calls, output, solved, passed, all] = tasks[row.dataset.task][one]; return `<tr class="${one}"><th>${mark(one, solved ? "" : " lost")}${NAMES[one]}</th><td>$${usd.toFixed(2)}</td><td>${calls}</td><td>${output.toFixed(1)}k</td><td>${passed} of ${all}${solved ? "" : ", lost"}</td></tr>` }).join("")}</table>`
  tip.hidden = false
  const below = row.offsetTop + row.offsetHeight + 4
  tip.style.top = (row.getBoundingClientRect().bottom + tip.offsetHeight + 12 > innerHeight ? row.offsetTop - tip.offsetHeight - 4 : below) + "px"
}
const picked = name => chart.querySelector(`input[name=${name}]:checked`).value
function draws() {
  const { who, tasks, title } = RUNS[picked("model")], { at, says, about } = MEASURES[picked("measure")]
  const names = Object.keys(tasks).sort((a, b) => tasks[b].furb[at] - tasks[a].furb[at]), most = Math.max(...names.flatMap(task => who.map(one => tasks[task][one][at])))
  const step = [.2, .5, 1, 2, 5, 10, 20, 50].find(one => most / one <= 6), end = Math.ceil(most / step) * step, ticks = Array.from({ length: Math.round(end / step) + 1 }, (_, n) => n * step)
  chart.querySelector(".who").innerHTML = who.map(one => { const runs = names.map(task => tasks[task][one]); return `<div class="${one}">${mark(one)}${NAMES[one]}<b>${says(mean(runs.map(run => run[at])))}</b><span>${runs.filter(run => run[3]).length} of 10 solved</span></div>` }).join("")
  chart.querySelector(".about").textContent = `${about}, with ${title}. The large numbers are averages. An empty mark means that the task was lost.`
  chart.querySelector(".axis").innerHTML = ticks.map(v => `<span style="left:${v / end * 100}%">${v ? says(v, true).replace(".0k", "k") : 0}</span>`).join("")
  const rows = chart.querySelector(".tasks"), old = Object.fromEntries([...rows.children].map(row => [row.dataset.task, row]))
  names.forEach((task, n) => {
    const row = old[task] ?? Object.assign(document.createElement("button"), { type: "button" }), [repo, work] = parts(task)
    if (!old[task]) { row.dataset.task = task; row.innerHTML = `<span class="name"><b>${repo}</b> ${work}</span><span class="track"></span>` }
    row.tabIndex = n ? -1 : 0
    row.setAttribute("aria-label", `${repo}, ${work}: ` + who.map(one => `${NAMES[one]} ${says(tasks[task][one][at])}${tasks[task][one][3] ? "" : ", lost"}`).join("; "))
    const track = row.lastChild
    track.style.setProperty("--step", 100 / (ticks.length - 1) + "%")
    if (track.dataset.who !== who.join()) { track.innerHTML = who.map(one => mark(one)).reverse().join(""); track.dataset.who = who.join() }
    who.forEach((one, lane) => { const own = track.querySelector("." + one); own.style.left = tasks[task][one][at] / end * 100 + "%"; own.style.top = `calc(50% + ${(lane - (who.length - 1) / 2) * 8}px)`; own.classList.toggle("lost", !tasks[task][one][3]) })
    rows.append(row)
  })
  tells(null)
}
const tasks_ = chart.querySelector(".tasks")
chart.addEventListener("change", draws)
tasks_.addEventListener("pointerover", it => it.pointerType === "mouse" && tells(it.target.closest("button")))
tasks_.addEventListener("pointerleave", it => it.pointerType === "mouse" && !tasks_.contains(document.activeElement) && tells(null))
tasks_.addEventListener("click", it => tells(it.target.closest("button")))
tasks_.addEventListener("focusin", it => it.target.matches(":focus-visible") && tells(it.target))
tasks_.addEventListener("focusout", it => tasks_.contains(it.relatedTarget) || tells(null))
tasks_.addEventListener("keydown", it => {
  const next = { ArrowDown: "nextElementSibling", ArrowUp: "previousElementSibling" }[it.key]
  if (it.key === "Escape") tells(null)
  if (next) { it.preventDefault(); it.target[next]?.focus() }
})
chart.hidden = false
draws()
