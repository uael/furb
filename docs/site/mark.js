import { fur } from "./fur.js"
// The mark, in the colors of moss. Where it stands and how large says the style sheet, so that the plain one below it is at the same place. A smaller one gets fewer and wider strands
const scene = document.querySelector(".scene"), canvas = scene.querySelector("canvas"), place = () => Object.fromEntries(["x", "y", "s"].map(k => [k === "s" ? "size" : k, +getComputedStyle(scene).getPropertyValue("--" + k)]))
try {
  const at = place(), count = Math.round(Math.max(80000, Math.min(240000, (Math.min(canvas.clientWidth, canvas.clientHeight) * at.size) ** 2 * .3)))
  const made = fur(canvas, { ...at, root: "#1d3b12", mid: "#3f7a22", tip: "#7fbf3f", tip2: "#d8f07a", sheen: "#eaffc0", band: "#f6ffd0", count, wide: .185 * Math.sqrt(240000 / count) })
  if (made) addEventListener("resize", () => Object.assign(made.options, place()))
} catch (why) { console.warn("The plain logo stays:", why) }
