// Headless check of a company's Cases & valuation panel before publishing.
// Setup: a folder with qr/cases.js, qr/<x>-engine.js, qr/cases/<ID>.json and this index.html:
//   <!DOCTYPE html><html><head><meta charset="utf-8"></head><body><div id="host"></div>
//   <script src="qr/cases.js"></script><script>window.__qrCases.view({key:'<ID>',t:'<ID>'}, document.getElementById('host'));</script></body></html>
// Serve it (python3 -m http.server 8765, run in the background from that folder), then: node render_check.js <driverKey> <FYxx> <value> [shot.png]
// Prints the headline, the valuation table, the editable drivers, and the headline after one My-base edit.
const { chromium } = require('playwright');
(async () => {
  const [k, fy, val, shot] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1500, height: 1000 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.goto('http://127.0.0.1:8765/index.html'); await p.waitForTimeout(2500);
  console.log('HEADLINE:', await p.$eval('.qc-take', e => e.innerText).catch(() => 'missing'));
  console.log('VALUATION:\n' + (await p.$eval('[data-w="val"]', e => e.innerText).catch(() => 'missing')).replace(/\n(P\/E|P\/FCF|EV\/Sales|P\/B|FY\d\d)\n?/g, ' ').slice(0, 1500));
  await p.click('button[data-show="my_base"]'); await p.waitForTimeout(300);
  console.log('EDITABLE DRIVERS:', [...new Set(await p.$$eval('input.qc-c', a => a.map(x => x.dataset.k)))].join(', '));
  if (k) {
    const inp = await p.$(`[data-w="ann"] input[data-k="${k}"][data-p="${fy}"]`);
    if (!inp) console.log('no editable cell for', k, fy); else { await inp.fill(val); await inp.press('Enter'); await p.waitForTimeout(600); console.log('AFTER EDIT:', await p.$eval('.qc-take', e => e.innerText)); }
  }
  console.log('ERRORS:', errs.length ? errs : 'none');
  if (shot) await p.screenshot({ path: shot });
  await b.close();
})();
