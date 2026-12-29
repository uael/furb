document.addEventListener("click", async it => {
  const own = it.target.closest(".copy")
  if (!own) return
  const line = own.closest(".install")?.querySelector("code"), says = own.querySelector("span") ?? own
  try { await navigator.clipboard.writeText(own.dataset.line ?? line.textContent); says.textContent = "Copied" }
  catch { getSelection().selectAllChildren(line ?? own.querySelector("code")); says.textContent = /Mac|iP/.test(navigator.platform) ? "Press ⌘C" : "Press Ctrl+C" }
  setTimeout(() => says.textContent = "Copy", 2000)
})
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
for (const line of document.querySelectorAll(".install code")) line.innerHTML = line.innerHTML.replace("releases/", "<wbr>releases/")  // where a phone breaks it. In the page itself it stays a line that a program can run
const box = document.querySelector(".box"), swap = document.querySelector(".install a")
if (box) swap.onclick = it => {  // the line for a container takes the place of the other one, and back
  it.preventDefault()
  const bar = swap.parentElement, now = [bar.querySelector("code"), bar.nextElementSibling]
  now.forEach((one, n) => [one.innerHTML, box.content.children[n].innerHTML] = [box.content.children[n].innerHTML, one.innerHTML])
  swap.textContent = bar.classList.toggle("boxed") ? "On my machine" : "Try in a container"
}
