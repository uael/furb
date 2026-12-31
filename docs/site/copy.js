document.addEventListener("click", async it => {
  const own = it.target.closest(".copy")
  if (!own) return
  const line = own.closest(".install")?.querySelector("code"), says = own.querySelector("span") ?? own
  try { await navigator.clipboard.writeText(own.dataset.line ?? line.textContent); says.textContent = "Copied" }
  catch { getSelection().selectAllChildren(line ?? own.querySelector("code") ?? own.closest("table")); says.textContent = /Mac|iP/.test(navigator.platform) ? "Press ⌘C" : "Press Ctrl+C" }
  setTimeout(() => says.textContent = "Copy", 2000)
})
// A long address breaks behind a slash and not inside a word
for (const line of document.querySelectorAll(".line code, main.doc pre code")) line.innerHTML = line.innerHTML.replace(/(\w)\//g, "$1/<wbr>")
const find = document.getElementById("find")
if (find) find.oninput = () => {
  const words = find.value.toLowerCase().split(/\s+/)
  let any = false
  for (const list of document.querySelectorAll(".kits")) {
    for (const kit of list.children) kit.hidden = !words.every(word => kit.textContent.toLowerCase().includes(word))
    const some = [...list.children].some(kit => !kit.hidden)
    list.hidden = list.previousElementSibling.hidden = !some
    any ||= some
  }
  document.getElementById("none").hidden = any
}
