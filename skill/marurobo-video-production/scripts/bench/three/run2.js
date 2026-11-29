// Three.js の場面を Chromium で開き、コマを描いて PNG に保存し、1 コマの時間を測る
const { chromium } = require('playwright'); const fs = require('fs'); const http = require('http'); const path = require('path');
const [W, H, N, OUT] = [+process.argv[2], +process.argv[3], +process.argv[4], process.argv[5]];
const srv = http.createServer((q, s) => { const p = path.join(__dirname, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(p)) { s.writeHead(404); return s.end(); }
  s.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : p.endsWith('.html') ? 'text/html' : 'application/octet-stream' }); s.end(fs.readFileSync(p)); }).listen(8765);
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pg = await b.newPage({ viewport: { width: W, height: H } }); pg.on('console', m => console.log('page:', m.text())); pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('response', x => { if (x.status() >= 400) console.log('404', x.url()); });
  const t0 = Date.now(); await pg.goto(`http://localhost:8765/${process.env.PAGE||"index.html"}?w=${W}&h=${H}${process.env.QS||""}`); await pg.waitForFunction('window.ready === true', null, { timeout: 30000 });
  console.log('load_s', (Date.now() - t0) / 1000); fs.mkdirSync(OUT, { recursive: true });
  const t1 = Date.now();
  const FR = (process.env.FRAMES||"").split(",").filter(Boolean).map(Number); const LIST = FR.length ? FR : [...Array(N).keys()].map(i=>i+1); for (const f of LIST) { const d = await pg.evaluate(f => window.drawFrame(f), f); fs.writeFileSync(`${OUT}/f_${String(f).padStart(4, '0')}.png`, Buffer.from(d.split(',')[1], 'base64')); }
  console.log('TIME_PER_FRAME', ((Date.now() - t1) / 1000 / N).toFixed(3)); await b.close(); srv.close();
})();
