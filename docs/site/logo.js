// The logo at the first start, as it moved in the recorded window: its glow cell by cell, and its dots at even distances, which letters cannot give. The glyphs below it stay for a page with no script
{
  const FRAMES = 97, ROUND = 9700, part = document.querySelector(".hello .frame"), still = matchMedia("(prefers-reduced-motion: reduce)")
  const sheets = {}
  let stop = () => {}
  const canvas = (width, height) => Object.assign(document.createElement("canvas"), { width, height })
  async function lay() {
    stop()
    let on = true, seen = false
    stop = () => { on = false }
    const pre = [...part.querySelectorAll(".w")].find(one => one.offsetWidth)
    if (!pre) return
    const name = `${pre.classList[1]}-${pre.classList[2]}`, sheet = sheets[name] ??= Object.assign(new Image(), { src: `play/logo-${name}.webp` })
    try { await sheet.decode() } catch { part.classList.add("plain"); return delete sheets[name] }
    if (!on) return
    const wide = sheet.width, high = sheet.height / FRAMES / 4, look = getComputedStyle(pre)
    const cell = parseFloat(look.fontSize) * .6, row = parseFloat(look.lineHeight), scale = Math.max(devicePixelRatio, 1)
    const shown = canvas(Math.round(wide * cell * scale), Math.round(high * row * scale)), { width, height } = shown
    const mask = canvas(width, height), inked = canvas(width, height), dot = mask.getContext("2d"), ink = inked.getContext("2d"), pen = shown.getContext("2d")
    const across = width / wide / 2, down = height / high / 4
    const read = canvas(wide, sheet.height).getContext("2d", { willReadFrequently: true })
    read.drawImage(sheet, 0, 0)
    const forms = Array.from({ length: FRAMES }, (_, n) => read.getImageData(0, (4 * n + 3) * high, wide, high).data)
    const places = [[0, 0], [0, 1], [0, 2], [1, 0], [1, 1], [1, 2], [0, 3], [1, 3]], size = Math.min(across, down) * .41
    // A dot that comes or goes between two frames grows or shrinks
    const same = forms.map((one, n) => one.every((bits, at) => bits === forms[(n + 1) % FRAMES][at]))
    let drawn = false  // most of the time it does not turn, and its dots stay
    const dots = at => {
      if (same[Math.floor(at)] && drawn) return
      drawn = same[Math.floor(at)]
      const now = forms[Math.floor(at)], then = forms[(Math.floor(at) + 1) % FRAMES], part = at % 1
      dot.clearRect(0, 0, width, height)
      dot.beginPath()
      for (let n = 0; n < wide * high; n++) if (now[4 * n] | then[4 * n]) places.forEach(([dx, dy], bit) => {
        const much = (now[4 * n] >> bit & 1) * (1 - part) + (then[4 * n] >> bit & 1) * part
        if (!much) return
        const x = (2 * (n % wide) + dx + .5) * across, y = (4 * Math.floor(n / wide) + dy + .5) * down
        dot.moveTo(x + size * much, y)
        dot.arc(x, y, size * much, 0, 7)
      })
      dot.fill()
    }
    pen.imageSmoothingEnabled = ink.imageSmoothingEnabled = false
    const both = (to, from, rows, at) => [[Math.floor(at), 1], [(Math.floor(at) + 1) % FRAMES, at % 1]].forEach(([n, much]) => {
      to.globalAlpha = much
      to.drawImage(sheet, 0, (4 * n * high) + from, wide, rows, 0, 0, width, height)
      to.globalAlpha = 1
    })
    const draw = at => {
      dots(at)
      both(pen, 0, 2 * high, at)
      ink.globalCompositeOperation = "source-over"
      both(ink, 2 * high, high, at)
      ink.globalCompositeOperation = "destination-in"
      ink.drawImage(mask, 0, 0)
      pen.drawImage(inked, 0, 0)
    }
    draw(0)
    Object.assign(shown.style, { width: `${wide * cell}px`, height: `${high * row}px` })
    part.querySelectorAll("canvas").forEach(one => one.remove())
    pre.prepend(shown)
    part.classList.add("live")
    if (still.matches) return
    const eye = new IntersectionObserver(all => { const was = seen; seen = all.at(-1).isIntersecting; if (seen && !was) requestAnimationFrame(go) })
    let last = 0, begun = 0
    const go = now => {
      if (!on || !seen) return
      if (now - last > 32) { last = now; begun ||= now; draw((now - begun) % ROUND / ROUND * FRAMES) }
      requestAnimationFrame(go)
    }
    eye.observe(shown)
    stop = () => { on = false; eye.disconnect() }
  }
  new IntersectionObserver((all, one) => {
    if (!all.some(it => it.isIntersecting)) return
    one.disconnect(); lay()
    let late
    addEventListener("resize", () => { clearTimeout(late); late = setTimeout(lay, 150) })
    for (const it of [still, matchMedia("(prefers-color-scheme: dark)")]) it.addEventListener("change", lay)
  }, { rootMargin: "100% 0px" }).observe(part)
}
