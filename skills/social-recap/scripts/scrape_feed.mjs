// Scroll one public profile in ego-browser and save every API response and inline JSON
// that holds posts, until the newest scroll only brings posts older than the start date.
// ego-browser scripts get no argv or env, so run.sh replaces __CONFIG__ with a JSON object.
const fs = await import("node:fs/promises");
const config = __CONFIG__; // { site, url, rawDir, startEpoch, maxScrolls }

const QUIET_SCROLLS_BEFORE_STOP = 8;
const POST_PATTERN = /"taken_at":\s*(\d{9,})/g;

await fs.mkdir(config.rawDir, { recursive: true });
const task = await taskSpace(`social-recap ${config.site}`);
const page = task.page("p1");
await page.cdp("Network.enable", { maxResourceBufferSize: 50000000, maxTotalBufferSize: 200000000 });
await page.events();
await page.goto(config.url, { timeout: 30000 });
await page.waitForTimeout(4000);

const pageState = await page.evaluate(() => ({
  url: location.href,
  loginWall: !!document.querySelector("input[name='password']"),
  notFound: /not found|isn.t available|無法使用/i.test(document.title + document.body.innerText.slice(0, 400)),
}));
if (pageState.loginWall || pageState.notFound) {
  throw new Error(`${config.site}: ${pageState.loginWall ? "login wall, sign in to this site in ego-browser first" : "profile not found or not public"} (${pageState.url})`);
}

const inlineScripts = await page.evaluate(() =>
  [...document.querySelectorAll("script[type='application/json']")].map((s) => s.textContent).filter((t) => t.includes("taken_at")));
let fileCount = 0;
for (const text of inlineScripts) await fs.writeFile(`${config.rawDir}/inline-${++fileCount}.json`, text);

const seenRequestIds = new Set();
let quietScrolls = 0;
let scrolls = 0;
let reachedStart = false;
while (scrolls < config.maxScrolls && quietScrolls < QUIET_SCROLLS_BEFORE_STOP && !reachedStart) {
  await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
  await page.waitForTimeout(2500);
  scrolls++;
  const batchDates = [];
  for (const event of await page.events()) {
    if (event.method !== "Network.responseReceived" || !/graphql/.test(event.params.response.url)) continue;
    if (seenRequestIds.has(event.params.requestId)) continue;
    seenRequestIds.add(event.params.requestId);
    const response = await page.cdp("Network.getResponseBody", { requestId: event.params.requestId }).catch(() => null);
    if (!response || !response.body.includes("taken_at")) continue;
    await fs.writeFile(`${config.rawDir}/api-${++fileCount}.json`, response.body);
    for (const match of response.body.matchAll(POST_PATTERN)) batchDates.push(Number(match[1]));
  }
  quietScrolls = batchDates.length ? 0 : quietScrolls + 1;
  reachedStart = batchDates.length > 0 && Math.max(...batchDates) < config.startEpoch;
}
console.log(JSON.stringify({ ok: true, site: config.site, files: fileCount, scrolls, reachedStart }));
