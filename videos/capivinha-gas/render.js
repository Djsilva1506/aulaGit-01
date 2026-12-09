// Uso: node render.js frames <pasta>         -> todos os quadros (24 fps, 20 s)
//      node render.js check <pasta> t1 t2 ...  -> só os tempos pedidos (em segundos)
//      node render.js cover <arquivo.png>      -> capa 9:16
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [mode, out, ...rest] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (m.type() === 'error') console.error('console:', m.text()); });
  page.on('pageerror', e => console.error('pageerror:', e.message));
  await page.goto('file://' + path.join(__dirname, 'cena.html'));
  await page.evaluate(() => window.READY);
  const grab = async (t, cover = false) => {
    const url = await page.evaluate(([t, cover]) => { render(t, cover); return document.getElementById('c').toDataURL('image/png'); }, [t, cover]);
    return Buffer.from(url.split(',')[1], 'base64');
  };
  if (mode === 'cover') {
    fs.writeFileSync(out, await grab(await page.evaluate(() => window.COVER_T), true));
  } else if (mode === 'check') {
    fs.mkdirSync(out, { recursive: true });
    for (const s of rest) fs.writeFileSync(path.join(out, `t${(+s).toFixed(2).padStart(5, '0')}.png`), await grab(+s));
  } else {
    fs.mkdirSync(out, { recursive: true });
    const N = Math.round(await page.evaluate(() => window.DUR) * 24);
    for (let i = 0; i < N; i++) {
      fs.writeFileSync(path.join(out, `f${String(i).padStart(4, '0')}.png`), await grab(i / 24));
      if (i % 48 === 0) console.log(`quadro ${i}/${N}`);
    }
  }
  await browser.close();
})();
