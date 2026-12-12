// Print an HTML file to a landscape-letter PDF with a footer line and page numbers (Playwright/Chromium).
// Usage: node render_pdf.js <in.html> <out.pdf> "<footer text>"
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [inp, out, footer] = process.argv.slice(2);
  const esc = s => (s || '').replace(/[&<>]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.setContent(fs.readFileSync(inp, 'utf8'), { waitUntil: 'load' });
  await p.pdf({ path: out, format: 'Letter', landscape: true, printBackground: true, displayHeaderFooter: true,
    headerTemplate: '<span></span>',
    footerTemplate: `<div style="font-size:6px;color:#666;width:100%;padding:0 0.28in;display:flex;justify-content:space-between;font-family:Arial"><span>${esc(footer)}</span><span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span></div>`,
    margin: { top: '0.32in', bottom: '0.42in', left: '0.28in', right: '0.28in' } });
  await b.close();
})();
