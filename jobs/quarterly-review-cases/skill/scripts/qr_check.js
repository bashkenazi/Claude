// Headless check of a company's Quarterly review and its PDF, with the guidance doc loaded.
// Setup: a folder with qr/cases.js, qr/<x>-engine.js, qr/cases/<ID>.json, qr_model.json (the qr_model/<ID> doc) and this index.html:
//   <!DOCTYPE html><html><head><meta charset="utf-8"></head><body><div id="host"></div><script>
//   const QM = fetch('qr_model.json').then(r => r.json()), store = {};
//   window.__qcTestDb = { collection: c => ({ doc: id => ({ get: async () => { if (c === 'qr_model') { const d = await QM; return { exists: true, data: () => d }; }
//     const v = store[c + '/' + id]; return { exists: !!v, data: () => v }; }, set: async v => { store[c + '/' + id] = v; } }) }) };
//   </script><script src="qr/cases.js"></script><script>window.__qrCases.view({key:'<ID>',t:'<ID>'}, document.getElementById('host'));</script></body></html>
// Serve it (python3 -m http.server 8766, in the background), then: node qr_check.js <out.pdf> [shot.png]
// Prints the column headers, rows taller than 40px (text that should be shortened) and page errors; writes the PDF.
// Rasterize page 1 to look at it: pdftoppm -r 110 -f 1 -l 1 -png <out.pdf> p
const { chromium } = require('playwright'); const fs = require('fs');
(async () => {
  const [pdf, shot] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1600, height: 1000 } });
  const errs = []; p.on('pageerror', e => errs.push(String(e))); p.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await p.addInitScript(() => { window.__qcTestDl = async blob => { const u = new Uint8Array(await blob.arrayBuffer()); let s = ''; for (const x of u) s += String.fromCharCode(x); window.__pdf = btoa(s); }; });
  await p.goto('http://127.0.0.1:8766/index.html'); await p.waitForTimeout(3000);
  console.log('COLUMNS:', (await p.$eval('.qc-qr thead', e => e.innerText)).replace(/\s+/g, ' '));
  const tall = await p.$$eval('.qc-qr table.qc-t tr', rs => rs.filter(r => r.offsetHeight > 40).map(r => r.offsetHeight + 'px ' + ((r.cells[0] || {}).innerText || '').replace('×', '')));
  console.log('TALL ROWS:', tall.length ? '\n  ' + tall.join('\n  ') : 'none');
  if (shot) { const q = await p.$('.qc-qr'); await q.screenshot({ path: shot }); }
  if (pdf) { await p.click('.qc-qr button[data-a="pdf"]'); await p.waitForFunction(() => window.__pdf, null, { timeout: 30000 }).catch(e => errs.push('no PDF: ' + e.message));
    const d = await p.evaluate(() => window.__pdf); if (d) { fs.writeFileSync(pdf, Buffer.from(d, 'base64')); console.log('PDF:', pdf); } }
  console.log('ERRORS:', errs.length ? errs : 'none'); await b.close();
})();
