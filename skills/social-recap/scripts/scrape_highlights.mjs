// Open each IG story highlight of one profile in ego-browser and save the responses that hold its frames.
// The tray has no dates, so every highlight is opened; parse.py drops frames outside the date range.
const fs = await import("node:fs/promises");
const config = __CONFIG__; // { handle, rawDir, startEpoch }

const MAX_HIGHLIGHTS = 40;

await fs.mkdir(config.rawDir, { recursive: true });
const task = await taskSpace("social-recap highlights");
const page = task.page("p1");
await page.cdp("Network.enable", { maxResourceBufferSize: 50000000, maxTotalBufferSize: 200000000 });

async function collectBodies(matchText) {
  const bodies = [];
  for (const event of await page.events()) {
    if (event.method !== "Network.responseReceived" || !/graphql/.test(event.params.response.url)) continue;
    const response = await page.cdp("Network.getResponseBody", { requestId: event.params.requestId }).catch(() => null);
    if (response && response.body.includes(matchText)) bodies.push(response.body);
  }
  return bodies;
}

await page.events();
await page.goto(`https://www.instagram.com/${config.handle}/`, { timeout: 30000 });
await page.waitForTimeout(5000);
const trayText = (await collectBodies("highlight:")).join("\n");
const domIds = await page.evaluate(() =>
  [...document.querySelectorAll("a[href*='/stories/highlights/']")].map((a) => a.href.match(/highlights\/(\d+)/)?.[1]).filter(Boolean));
const highlightIds = [...new Set([...domIds, ...[...trayText.matchAll(/highlight:(\d+)/g)].map((m) => m[1])])].slice(0, MAX_HIGHLIGHTS);
await fs.writeFile(`${config.rawDir}/tray.json`, JSON.stringify({ ids: highlightIds, trayText }));

let saved = 0;
for (const highlightId of highlightIds) {
  await page.events();
  await page.goto(`https://www.instagram.com/stories/highlights/${highlightId}/`, { timeout: 30000 });
  await page.waitForTimeout(4000);
  const inline = await page.evaluate(() =>
    [...document.querySelectorAll("script[type='application/json']")].map((s) => s.textContent).filter((t) => t.includes("reels_media")));
  const bodies = [...inline, ...(await collectBodies("taken_at"))];
  if (bodies.length) {
    await fs.writeFile(`${config.rawDir}/highlight-${highlightId}.json`, JSON.stringify({ highlightId, bodies }));
    saved++;
  }
  await page.waitForTimeout(1500);
}
await page.goto(`https://www.instagram.com/${config.handle}/`, { timeout: 30000 });
console.log(JSON.stringify({ ok: true, site: "highlights", highlights: highlightIds.length, saved }));
