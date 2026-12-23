async page => {
  const OUT = 'C:/Users/Sourish/Documents/Projects/detective game/tools/trailer/captures/big2/';   // run with the dev server on :5173
  await page.setViewportSize({ width: 5600, height: 2400 });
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
  const ev = {}; const log = {}; let CLIP = null;
  let clip = null, f = 0;
  const frame = async () => { const ms = Math.round((f + 1) * 1000 / 30) - Math.round(f * 1000 / 30); await page.clock.runFor(ms); const st = await page.evaluate(() => { const sc = window.dev.scene, c = sc && sc.cameras && sc.cameras.main, fx = sc && sc.fox; return fx && c ? [Math.round(fx.x*10)/10, Math.round(fx.y*10)/10, c.scrollX, c.scrollY, c.zoom] : null; }); log[clip].push(st); await page.screenshot({ path: OUT + clip + '/' + String(f).padStart(4, '0') + '.jpg', type: 'jpeg', quality: 90, clip: CLIP }); f++; };
  const start = name => { clip = name; f = 0; ev[name] = {}; log[name] = []; };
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
  const settle = async () => { for (let i = 0; i < 100; i++) { if (await page.evaluate(() => { const sc = window.dev.scene; return !!(sc && sc.fox && sc.fox.active && sc.cameras && sc.cameras.main); })) break; await run(100); } await run(1500); await clear(); };
  const pick = async label => {           // choose a dialogue option by its text, with the visible highlight moving there
    const labels = await page.evaluate(() => [...document.querySelectorAll('#choices .choice')].map(b => b.textContent));
    const i = labels.findIndex(l => l.includes(label));
    await page.keyboard.press('ArrowRight'); await frames(8);
    for (let k = 0; k < i; k++) { await page.keyboard.press('ArrowRight'); await frames(7); }
    await frames(6); await page.keyboard.press('e'); return labels;
  };


  await page.addStyleTag({ content: '#ui{visibility:hidden !important}' });
  const cr = await page.evaluate(() => { const c = document.querySelector('#game canvas').getBoundingClientRect(); return [c.x, c.y, c.width, c.height]; });
  CLIP = { x: Math.round(cr[0]), y: Math.round(cr[1]), width: Math.floor(cr[2]), height: Math.floor(cr[3]) }; ev.clip = CLIP;

  await page.evaluate(() => window.dev.travel('corridor_and_entrance', null)); await settle();
  start('walk'); await frames(8); await walk(['ArrowRight'], 40); await walk(['ArrowRight', 'ArrowUp'], 50); await frames(10);

  await page.evaluate(() => window.dev.travel('archivists_office', null));
  await until(async () => !(await hidden('dlg')), 150); await run(300);
  start('office_in'); await frames(36);
  await page.keyboard.press('e'); await run(300); await clear();
  start('office'); await frames(4); await walkTo(486, 300, 120); await walkTo(486, 150, 60); mark('press'); await page.keyboard.press('e'); await frames(40);
  for (let i = 0; i < 4; i++) { await page.keyboard.press('Escape'); await run(300); if (await hidden('cover')) break; }
  await clear(); for (let i = 0; i < 3; i++) { if (await page.evaluate(() => !!document.querySelector('#menu:not(.hidden)'))) { await page.keyboard.press('Escape'); await run(300); } }

  await page.evaluate(() => window.dev.travel('library___main_hall', null)); await settle();
  start('edgar'); await walk(['ArrowRight'], 30); await page.evaluate(() => window.dev.talk('edgar')); await frames(60);
  for (let i = 0; i < 6; i++) { if (await hidden('choices') && await hidden('dlg')) break; await page.keyboard.press('Escape'); await run(300); }
  await clear();
  start('alden'); await page.evaluate(() => window.dev.talk('alden')); await frames(110);
  for (let i = 0; i < 6; i++) { if (await hidden('choices') && await hidden('dlg')) break; await page.keyboard.press('Escape'); await run(300); }
  await clear();

  await page.evaluate(() => window.dev.travel('security_room', null)); await settle();
  start('walter'); await walk(['ArrowLeft'], 30); await page.evaluate(() => window.dev.talk('walter')); await frames(50);
  return JSON.stringify({ ev, log });
}
