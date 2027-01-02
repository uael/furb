import { fur } from "./fur.js"
// The mark, in the colors of colors.css. Where it stands and how large says the style sheet, so that its picture below is at the same place. A smaller one gets fewer and wider strands
await new Promise(done => requestAnimationFrame(() => setTimeout(done)))  // the words and the picture stand before the strands are made, which keeps the page busy
const scene = document.querySelector(".scene"), canvas = scene.querySelector("canvas"), place = () => Object.fromEntries(["x", "y", "s"].map(k => [k === "s" ? "size" : k, +getComputedStyle(scene).getPropertyValue("--" + k)]))
const inks = () => { const own = document.createElement("i"); scene.append(own); const all = Object.fromEntries(["root", "mid", "tip", "tip2", "sheen", "band"].map(k => { own.style.color = `var(--fur-${k})`; return [k, "#" + getComputedStyle(own).color.match(/\d+/g).slice(0, 3).map(n => (+n).toString(16).padStart(2, "0")).join("")] })); own.remove(); return all }
try {
  const at = place(), count = Math.round(Math.max(80000, Math.min(240000, (Math.min(canvas.clientWidth, canvas.clientHeight) * at.size) ** 2 * .3)))
  const made = !matchMedia("(prefers-reduced-motion: reduce)").matches && fur(canvas, { ...at, ...inks(), count, wide: .185 * Math.sqrt(240000 / count) })
  if (made) {
    addEventListener("resize", () => Object.assign(made.options, place()))
    const wears = () => made.inks(inks())
    new MutationObserver(wears).observe(document.documentElement, { attributeFilter: ["data-theme"] }); matchMedia("(prefers-color-scheme: dark)").addEventListener("change", wears)
  }
} catch (why) { console.warn("The picture of the logo stays:", why) }
