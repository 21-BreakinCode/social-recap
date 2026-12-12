// Draw the word cloud from #wcloud-data: rows of {word, n, ig, highlight, threads}, most used first.
// Bigger and darker means more uses. Each word walks an Archimedean spiral out from the center until it fits.
window.addEventListener("load", () => document.fonts.ready.then(() => {
  const WIDTH = 1000, HEIGHT = 470, MIN_FONT = 15, MAX_FONT = 74, GAP = 3;
  const INK_STEPS = ["#5a77cf", "#2350c8", "#1b3a96", "#17233d"];
  const words = JSON.parse(document.getElementById("wcloud-data").textContent);
  const svg = document.getElementById("wcloud-svg");
  const tip = document.getElementById("wcloud-tip");
  if (!words.length) return;
  const maxCount = words[0].n, minCount = words[words.length - 1].n;
  const share = (n) => maxCount === minCount ? 1 : Math.sqrt((n - minCount) / (maxCount - minCount));
  const describe = (row) => `${row.word} · ${row.n}  (IG ${row.ig} · Highlights ${row.highlight} · Threads ${row.threads})`;
  const placed = [];
  const overlaps = (box) => box.x < 0 || box.y < 0 || box.x + box.w > WIDTH || box.y + box.h > HEIGHT
    || placed.some((p) => box.x < p.x + p.w + GAP && p.x < box.x + box.w + GAP && box.y < p.y + p.h + GAP && p.y < box.y + box.h + GAP);

  words.forEach((row) => {
    const text = document.createElementNS("http://www.w3.org/2000/svg", "text");
    text.textContent = row.word;
    text.setAttribute("font-size", (MIN_FONT + share(row.n) * (MAX_FONT - MIN_FONT)).toFixed(1));
    text.setAttribute("fill", INK_STEPS[Math.min(INK_STEPS.length - 1, Math.floor(share(row.n) * INK_STEPS.length))]);
    svg.appendChild(text);
    const size = text.getBBox();
    for (let step = 0; step < 4000; step++) {
      const angle = step * 0.18, radius = 2.2 * angle;
      const box = { x: WIDTH / 2 + radius * Math.cos(angle) * 2 - size.width / 2, y: HEIGHT / 2 + radius * Math.sin(angle) - size.height / 2, w: size.width, h: size.height };
      if (overlaps(box)) continue;
      placed.push(box);
      text.setAttribute("x", box.x);
      text.setAttribute("y", box.y - size.y);
      text.addEventListener("pointerenter", () => { text.classList.add("on"); tip.textContent = describe(row); tip.hidden = false; });
      text.addEventListener("pointermove", (event) => {
        const frame = svg.parentElement.getBoundingClientRect();
        tip.style.left = `${event.clientX - frame.left + 14}px`;
        tip.style.top = `${event.clientY - frame.top + 14}px`;
      });
      text.addEventListener("pointerleave", () => { text.classList.remove("on"); tip.hidden = true; });
      return;
    }
    text.remove();
  });
  svg.dataset.placed = String(placed.length);
}));
