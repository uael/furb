// Light or dark, as the system has it, until somebody presses the switch at the top. His choice holds on each page, and a press back to what the system has lets it follow the system again
{
  const page = document.documentElement, dark = matchMedia("(prefers-color-scheme: dark)"), kept = (...to) => { try { return to.length ? to[0] ? localStorage.setItem("theme", to[0]) : localStorage.removeItem("theme") : localStorage.getItem("theme") } catch {} }
  const now = () => page.dataset.theme || (dark.matches ? "dark" : "light"), other = () => now() === "dark" ? "light" : "dark"
  const take = one => { if (one === "light" || one === "dark") page.dataset.theme = one; else delete page.dataset.theme }
  take(kept())
  addEventListener("DOMContentLoaded", () => {
    const own = document.querySelector(".theme"), says = () => { own.title = `Switch to ${other()}`; own.setAttribute("aria-label", own.title) }
    own.hidden = false; says()
    own.onclick = () => { const to = other(), system = to === (dark.matches ? "dark" : "light"); kept(system ? "" : to); take(system ? "" : to); says() }
    dark.addEventListener("change", says)
    addEventListener("storage", it => { if (it.key === "theme") { take(it.newValue); says() } })
  })
}
