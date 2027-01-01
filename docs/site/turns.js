// The logo out of dots, as it stands in the window of furb: a light goes round its ring, and every nine seconds it turns once
{
  const shown = document.querySelector(".turns"), pen = shown.getContext("2d"), still = matchMedia("(prefers-reduced-motion: reduce)"), S = 480
  const mask = lines => { const c = Object.assign(document.createElement("canvas"), { width: S, height: S }), p = c.getContext("2d"); p.setTransform(S / 240, 0, 0, S / 240, S / 2, S / 2); p.lineWidth = 25; p.lineCap = "round"; lines.forEach(one => p.stroke(new Path2D(one))); return p.getImageData(0, 0, S, S).data }
  const ring = mask(["M100 0A100 100 0 1 1 -100 0A100 100 0 1 1 100 0"]), arms = mask(["M-99.7 -7.3A47.5 47.5 0 0 1 -8 -20.9L8 20.9A47.5 47.5 0 0 0 99.7 7.3M0 0L-27 46.8"])
  const at = (from, x, y) => { const i = Math.round(S / 2 + x * S / 240), j = Math.round(S / 2 + y * S / 240); return i < 0 || j < 0 || i >= S || j >= S ? 0 : from[4 * (j * S + i) + 3] / 255 }
  const ease = t => t < .5 ? 8 * t ** 4 : 1 - (-2 * t + 2) ** 4 / 2
  let wide, high
  const fit = () => { const scale = devicePixelRatio || 1, box = shown.getBoundingClientRect(); wide = box.width; high = box.height; shown.width = Math.round(wide * scale); shown.height = Math.round(high * scale); pen.setTransform(scale, 0, 0, scale, 0, 0) }
  const draw = now => {
    const half = Math.min(wide * .38, high * .37), N = 62, step = 2 * half / N, size = 225 / N, round = now / 9000 % 1, turn = round > .78 ? ease((round - .78) / .22) * Math.PI : 0, thin = Math.cos(turn), light = now / 9000 * 2 * Math.PI - 2.2
    pen.clearRect(0, 0, wide, high)
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const sx = (i - N / 2 + .5) * size, y = (j - N / 2 + .5) * size, x = Math.abs(thin) < .04 ? 999 : sx / Math.abs(thin)
      const a = at(arms, x, y), r = at(ring, x, y); const full = Math.min(1, Math.max(0, (a + r - .6) / .3)); if (!full) continue
      const lit = .5 + .5 * Math.cos(Math.atan2(y, x) - light), much = a > .5 && r < .5 ? .62 + .38 * lit : .34 + .66 * lit ** 1.6
      pen.globalAlpha = much; pen.fillStyle = a > .5 && r < .5 ? "#8ec5e6" : "#eef3f6"
      pen.beginPath(); pen.arc(wide / 2 + (i - N / 2 + .5) * step, high * .5 + (j - N / 2 + .5) * step, step * .33 * full, 0, 7); pen.fill()
    }
  }
  let seen = false, last = 0
  const go = now => { if (!seen) return; if (now - last > 30) { last = now; draw(now) } requestAnimationFrame(go) }
  fit(); draw(0); addEventListener("resize", () => { fit(); draw(still.matches ? 0 : last) })
  if (!still.matches) new IntersectionObserver(all => { const was = seen; seen = all.at(-1).isIntersecting; if (seen && !was) requestAnimationFrame(go) }).observe(shown)
}
