async page => {
  const OUT = 'C:/Users/Sourish/Documents/Projects/detective game/tools/trailer/captures/';   // run with the dev server on :5173
  await page.setViewportSize({ width: 2400, height: 1350 });
  await page.clock.install();
  await page.goto('http://localhost:5173/');
  const run = async ms => { for (let t = 0; t < ms; t += 50) await page.clock.runFor(50); };
  await run(1500);
  await page.evaluate(() => { localStorage.clear(); localStorage.setItem('cc_user', JSON.stringify({ id: 'guest', name: 'Guest', provider: 'guest' })); localStorage.setItem('cc_seen_alpha', '1'); localStorage.setItem('cc_asked_fs','1'); localStorage.setItem('cc_seen_warning','1'); });
  await page.reload(); await run(2000);
  await page.getByRole('button', { name: 'NEW CASE', exact: true }).click(); await run(500);
  await page.getByRole('button', { name: 'THE THIRTEENTH PAGE' }).click(); await run(3000);
  await page.keyboard.press('Escape'); await run(1500);
  const hidden = id => page.evaluate(id => document.getElementById(id).classList.contains('hidden'), id);
  const clear = async () => { for (let i = 0; i < 40; i++) { if (await hidden('dlg') && await hidden('cover')) break; await page.keyboard.press('e'); await run(250); } };
  await clear(); await page.evaluate(() => { window.state.phase = 'investigation'; });
  const ev = {};
  let clip = null, f = 0;
  const frame = async () => { const ms = Math.round((f + 1) * 1000 / 30) - Math.round(f * 1000 / 30); await page.clock.runFor(ms); await page.screenshot({ path: OUT + clip + '/' + String(f).padStart(4, '0') + '.png', omitBackground: true }); f++; };
  const start = name => { clip = name; f = 0; ev[name] = {}; };
  const frames = async n => { for (let i = 0; i < n; i++) await frame(); };
  const mark = k => { ev[clip][k] = f; };
  const fox = () => page.evaluate(() => [window.dev.scene.fox.x, window.dev.scene.fox.y]);
  const until = async (test, max) => { for (let i = 0; i < max; i++) { if (await test()) return true; await frame(); } return false; };
  const walk = async (keys, n) => { for (const k of keys) await page.keyboard.down(k); await frames(n); for (const k of keys) await page.keyboard.up(k); };
  const walkTo = async (tx, ty, max = 150) => {
    for (const axis of [0, 1]) {
      const tgt = axis ? ty : tx; let last = null, stuck = 0;
      for (let i = 0; i < max; i++) {
        const p = await fox(); const d = tgt - p[axis];
        if (Math.abs(d) < 3) break;
        const k = axis ? (d > 0 ? 'ArrowDown' : 'ArrowUp') : (d > 0 ? 'ArrowRight' : 'ArrowLeft');
        await page.keyboard.down(k); await frame(); await page.keyboard.up(k);
        if (last !== null && Math.abs(p[axis] - last) < 0.2) { if (++stuck > 4) break; } else stuck = 0; last = p[axis];
      }
    }
  };
  const settle = async () => { await run(1800); await clear(); };
  const pick = async label => {           // choose a dialogue option by its text, with the visible highlight moving there
    const labels = await page.evaluate(() => [...document.querySelectorAll('#choices .choice')].map(b => b.textContent));
    const i = labels.findIndex(l => l.includes(label));
    await page.keyboard.press('ArrowRight'); await frames(8);
    for (let k = 0; k < i; k++) { await page.keyboard.press('ArrowRight'); await frames(7); }
    await frames(6); await page.keyboard.press('e'); return labels;
  };


  await page.evaluate(() => window.dev.travel('corridor_and_entrance', null)); await settle();
  await page.evaluate(() => { for (const k of ['appointment_note','incomplete_manuscript','exhibition_poster','preview_roster','publication_agreement','research_notebook']) window.state.evidence.add(k); });
  await page.addStyleTag({ content: `html,body,#wrap{background:transparent!important} body *{visibility:hidden!important} #notebook,#notebook *{visibility:visible!important} #notebook{background:none!important;backdrop-filter:none!important} #notebook::before,#notebook::after{display:none!important}` });
  start('nb2'); await frames(4); await page.keyboard.press('n'); await frames(50);
  const tab = page.locator('#notebook .nbtab').nth(2); if (await tab.count()) await tab.click({ force: true });
  await frames(45);
  ev.box = await page.evaluate(() => { const b = document.querySelector('#notebook .book').getBoundingClientRect(); return [b.x, b.y, b.width, b.height]; });
  return JSON.stringify(ev);
}
