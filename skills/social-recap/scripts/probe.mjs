// Check which sources exist for one person before the scrape: the Instagram profile, its story
// highlights, and the Threads profile. It only opens the pages and saves nothing.
// ego-browser scripts get no argv or env, so probe.sh replaces __CONFIG__ with a JSON object.
const config = __CONFIG__; // { ig: handle|null, threads: handle|null }

const task = await taskSpace("social-recap probe");
const page = task.page("p1");

async function openProfile(url) {
  await page.goto(url, { timeout: 30000 });
  await page.waitForTimeout(4000);
  return page.evaluate(() => ({
    loginWall: !!document.querySelector("input[name='password']"),
    notFound: /not found|isn.t available|無法使用/i.test(document.title + document.body.innerText.slice(0, 400)),
    highlights: new Set([...document.querySelectorAll("a[href*='/stories/highlights/']")].map((a) => a.href)).size,
  }));
}

const status = (state) => (state.loginWall ? "login_wall" : state.notFound ? "not_found" : "found");
const result = {};
if (config.ig) {
  const state = await openProfile(`https://www.instagram.com/${config.ig}/`);
  result.ig = { handle: config.ig, status: status(state), highlights: state.highlights };
}
const threadsHandle = config.threads || config.ig;
if (threadsHandle) {
  const state = await openProfile(`https://www.threads.com/@${threadsHandle}`);
  result.threads = { handle: threadsHandle, status: status(state), guessed: !config.threads };
}
console.log(JSON.stringify(result));
