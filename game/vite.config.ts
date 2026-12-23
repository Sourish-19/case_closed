import { defineConfig, type Plugin } from 'vite';
import { rmSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative } from 'node:path';

// Source designs and previews live in ../assets beside the game files, but the game never loads them.
// They stay on disk; this only keeps them out of the published build (dist).
const SKIP = [
  /^cinematics\/blackwater\//,                     // the older Blackwater delivery set (the game plays cinematics/prologue)
  /^evidence\/[^/]* [^/]*\.png$/,                  // original evidence designs (names with spaces); the game uses evidence/art + ev_* icons
  /^ui\/Tab \d/,                                   // the tab design sources (the game uses ui/ui_tab_*.png)
  /^ui\/title_anim\/preview\./, /\.gif$/i,         // previews
  /^rooms\/(university_entrance|administration_office|moonlit_cloister)\//,   // rooms not in this case (the backstory uses its own copy of the entrance)
  /^ui\/title_anim\/full_sheet\./,                    // the title cover draws base.png + fx_sheet.png
  /^audio\/voice\//,                                   // voice takes are bundled by the game itself (hashed, in dist/assets); this copy is unused
];
function pruneDist(): Plugin {
  return {
    name: 'prune-unused-assets', apply: 'build',
    closeBundle() {
      const root = 'dist'; let n = 0, bytes = 0;
      const walk = (d: string) => { for (const f of readdirSync(d)) { const p = join(d, f), rel = relative(root, p).replace(/\\/g, '/');
        const st = statSync(p);
        if (SKIP.some(r => r.test(st.isDirectory() ? rel + '/' : rel))) { bytes += size(p); rmSync(p, { recursive: true, force: true }); n++; }
        else if (st.isDirectory()) walk(p); } };
      const size = (p: string): number => statSync(p).isDirectory() ? readdirSync(p).reduce((s, f) => s + size(join(p, f)), 0) : statSync(p).size;
      walk(root);
      console.log(`prune-unused-assets: left out ${n} items, ${(bytes / 1048576).toFixed(1)} MB`);
      // browser caching on Cloudflare Pages (dist/_headers): hashed code forever; art and audio served from cache at once and quietly re-checked after a day
      writeFileSync(join(root, '_headers'), [
        '/assets/*', '  Cache-Control: public, max-age=31536000, immutable',
        ...['ui', 'rooms', 'characters', 'portraits', 'evidence', 'cinematics', 'animations', 'furniture', 'audio'].flatMap(d => [`/${d}/*`, '  Cache-Control: public, max-age=86400, stale-while-revalidate=604800']),
      ].join('\n') + '\n');
      // every in-game picture, for the game to fetch quietly in the background once the title is up (dist/prefetch.json)
      const pics: string[] = [];
      const list = (d: string) => { for (const f of readdirSync(d)) { const p = join(d, f), rel = relative(root, p).replace(/\\/g, '/');
        if (statSync(p).isDirectory()) list(p); else if (/\.(png|webp)$/.test(f) && /^(rooms|characters|portraits|evidence|furniture|animations|ui)\//.test(rel)) pics.push('/' + rel); } };
      list(root);
      const order = ['rooms', 'characters', 'portraits', 'furniture', 'animations', 'ui', 'evidence'];   // what gameplay needs first
      const wanted = pics.filter(p => !/^\/(ui\/state_|ui\/title_anim\/|ui\/stamp\/|evidence\/docs\/)/.test(p))      // error screens, title art (loaded at boot), end seals, unused templates
        .sort((a, b) => order.indexOf(a.split('/')[1]) - order.indexOf(b.split('/')[1]));
      pics.length = 0; pics.push(...wanted);
      writeFileSync(join(root, 'prefetch.json'), JSON.stringify(pics));
      console.log(`cache rules written; ${pics.length} pictures listed for background prefetch`);
    },
  };
}

// serve the shared engine-ready asset tree (../assets) at the web root without copying it
export default defineConfig({ define: { __BUILD__: JSON.stringify(new Date().toISOString().slice(0, 10)) }, publicDir: '../assets', server: { port: 5173, fs: { allow: ['..'] } }, build: { outDir: 'dist' }, plugins: [pruneDist()] });
