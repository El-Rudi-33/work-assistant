const { chromium } = require('playwright');
(async () => {
  const out = process.argv[2];
  const b = await chromium.launch();
  for (const [hash, n] of [['flow', 1], ['files', 2]]) {
    const ctx = await b.newContext({ viewport: { width: 1280, height: 800 }, recordVideo: { dir: out + '/' + hash, size: { width: 1280, height: 800 } } });
    const p = await ctx.newPage();
    await p.goto('file:///home/user/work-assistant/projects/shipbroker/demo/index.html#' + hash);
    // show only the stage, full frame
    await p.addStyleTag({ content: 'main{max-width:none;padding:0}h1,.lead,.bar,.note{display:none!important}.wrap{border:0;border-radius:0}' });
    await p.evaluate(() => window.dispatchEvent(new Event('resize')));
    const t0 = Date.now();
    await p.waitForFunction(n => window.__done === n, n, { timeout: 120000 });
    console.log(hash, 'duration s', (Date.now() - t0) / 1000);
    if (n === 1) await p.screenshot({ path: out + '/s1-end.png' });
    await p.waitForTimeout(3500);
    await ctx.close();
  }
  await b.close();
})();
