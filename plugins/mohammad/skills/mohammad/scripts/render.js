// Renders the filled template to JPEG frames. Usage: node render.js <page.html> <outDir> [full|preview]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [, , html, outDir, mode = 'full'] = process.argv;
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message)); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('file://' + path.resolve(html)); await p.waitForFunction(() => window.render);
  await p.evaluate(() => render(0)); await p.waitForTimeout(300);
  const times = mode === 'preview'
    ? [0.1, 1.5, 3.2, 4.6, 5.8, 7.2, 8.3, 9.8, 10.5, 11.6, 12.6, 13.1, 14.6, 15.3, 16.6, 17.7, 19.4, 21.0, 22.5]
    : [...Array(690).keys()].map(i => i / 30);
  for (let i = 0; i < times.length; i++) {
    await p.evaluate(t => render(t), times[i]);
    await p.screenshot({ path: `${outDir}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: mode === 'preview' ? 80 : 95 });
  }
  if (errs.length) { console.error('page errors:', errs.slice(0, 5)); process.exit(1); }
  await b.close();
})();
