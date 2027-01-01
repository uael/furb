// The color sets that one can try on each page. The choice holds from page to page, and ?colors=NAME in an address shows one
{
  const SETS = {"moss": "Moss", "lilac": "Lilac", "dusk": "Dusk", "blueberry": "Blueberry", "flamingo": "Flamingo", "fox": "Fox", "ink": "Ink"}, PICK = "lilac", page = document.documentElement
  const kept = to => { try { return to ? localStorage.setItem("colors", to) : localStorage.getItem("colors") } catch {} }
  const asked = new URLSearchParams(location.search).get("colors")
  if (asked in SETS) kept(asked)
  page.dataset.colors = [asked, kept()].find(one => one in SETS) ?? Object.keys(SETS)[0]
  addEventListener("DOMContentLoaded", () => {
    const box = document.createElement("div"); box.className = "sets"; box.setAttribute("role", "group"); box.setAttribute("aria-label", "Colors of this site")
    box.innerHTML = `<b aria-live="polite"></b>` + Object.entries(SETS).map(([one, name]) => `<button type="button" data-colors="${one}" title="${name}${one === PICK ? ", our pick" : ""}" aria-label="${name}"><i></i></button>`).join("") + `<button type="button" class="day" title="Light or dark" aria-label="Light or dark">${document.querySelector(".theme").innerHTML}</button>`
    let rests
    const says = () => { const now = page.dataset.colors; box.style.setProperty("--nth", Object.keys(SETS).indexOf(now)); box.firstChild.innerHTML = SETS[now] + (now === PICK ? "<small>our pick</small>" : ""); for (const it of box.querySelectorAll("[data-colors]")) it.ariaPressed = it.dataset.colors === now }
    box.onclick = it => { const to = it.target.closest("button"); if (!to) return; if (to.dataset.colors) { page.dataset.colors = to.dataset.colors; kept(to.dataset.colors); says(); box.classList.add("names"); clearTimeout(rests); rests = setTimeout(() => box.classList.remove("names"), 2500) } else document.querySelector(".theme").click() }
    addEventListener("storage", it => { if (it.key === "colors" && it.newValue in SETS) { page.dataset.colors = it.newValue; says() } })
    says(); document.body.append(box)
  })
}
