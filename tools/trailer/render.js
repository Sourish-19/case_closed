// Renders one trailer to numbered JPEG frames. Set the format below, then:
//   playwright-cli open; playwright-cli run-code --filename=tools/trailer/render.js
async page => {
  const FORMAT = '4x5';                                   // '9x16' | '4x5' | '1x1'
  const T = 'C:/Users/Sourish/Documents/Projects/detective game/tools/trailer/';
  const [file, H] = { '9x16': ['trailer_9x16.html', 1920], '4x5': ['trailer_li.html?h=1350', 1350], '1x1': ['trailer_li.html?h=1080', 1080] }[FORMAT];
  await page.setViewportSize({ width: 1080, height: H });
  await page.goto('file:///' + T + file); await page.evaluate(() => document.fonts.ready); await page.waitForTimeout(1000);
  const N = Math.round(44.0 * 30);
  for (let f = 0; f < N; f++) {
    await page.evaluate(t => window.render(t), f / 30);
    await page.screenshot({ path: `${T}captures/frames_${FORMAT}/${String(f).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 95 });
  }
  return 'frames ' + N;
}
