import { defineConfig, type Plugin } from 'vite';
import { rmSync, readdirSync, statSync } from 'node:fs';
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
    },
  };
}

// serve the shared engine-ready asset tree (../assets) at the web root without copying it
export default defineConfig({ define: { __BUILD__: JSON.stringify(new Date().toISOString().slice(0, 10)) }, publicDir: '../assets', server: { port: 5173, fs: { allow: ['..'] } }, build: { outDir: 'dist' }, plugins: [pruneDist()] });
