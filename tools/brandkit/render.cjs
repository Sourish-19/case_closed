/* Render and verify the same HTML used by the offline viewer. */
const fs=require('node:fs'),path=require('node:path'),{pathToFileURL}=require('node:url');
let puppeteer;
try{puppeteer=require('puppeteer-core');}catch(error){
  const fallback=process.env.PUPPETEER_MODULE;
  if(!fallback)throw new Error('Run npm install in brandkit, or set PUPPETEER_MODULE to an installed puppeteer-core directory.');
  puppeteer=require(fallback);
}
const root=__dirname,out=path.join(root,'output');fs.mkdirSync(out,{recursive:true});
const candidates=[process.env.CHROME_PATH,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','/usr/bin/chromium','/usr/bin/google-chrome','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'].filter(Boolean);
const executablePath=candidates.find(p=>fs.existsSync(p));if(!executablePath)throw new Error('Set CHROME_PATH to an installed Chrome, Chromium or Edge executable.');
(async()=>{
  console.log('Launching local headless browser.');
  const browser=await puppeteer.launch({executablePath,headless:true,pipe:true,timeout:60000,args:['--allow-file-access-from-files','--disable-dev-shm-usage']});
  try{
    console.log('Loading brand kit.');
    const page=await browser.newPage();page.setDefaultTimeout(120000);await page.setViewport({width:1440,height:1200,deviceScaleFactor:1});
    const errors=[];page.on('pageerror',e=>errors.push(e.message));
    await page.goto(pathToFileURL(path.join(root,'index.html')).href,{waitUntil:'networkidle0',timeout:180000});
    await page.evaluate(()=>window.brandkitReady);
    await page.emulateMediaType('print');
    const report=await page.evaluate(()=>{
      const sheets=[...document.querySelectorAll('.sheet')];
      const overflows=[];
      for(const s of sheets){const body=s.querySelector('.page-body');if(!body)continue;const b=body.getBoundingClientRect();for(const c of body.children){if(getComputedStyle(c).display==='none')continue;const r=c.getBoundingClientRect();if(r.bottom>b.bottom+1||r.right>b.right+1||r.left<b.left-1)overflows.push({page:s.id,element:c.className,overflowBottom:Math.round(r.bottom-b.bottom),overflowRight:Math.round(r.right-b.right)});}}
      const broken=[...document.images].filter(i=>!i.complete||!i.naturalWidth).map(i=>i.getAttribute('src'));
      const unreferenced=BRANDKIT.assets.filter(a=>!a.pages.length).map(a=>a.id);
      return {pages:sheets.length,assets:BRANDKIT.assets.length,overflows,broken,unreferenced,a4:sheets.every(s=>Math.abs(s.getBoundingClientRect().width-793.7)<1&&Math.abs(s.getBoundingClientRect().height-1122.52)<1)};
    });
    report.scriptErrors=errors;
    fs.writeFileSync(path.join(out,'validation.json'),JSON.stringify(report,null,2));
    console.log(JSON.stringify(report));
    const samples=[1,2,4,6,27,51,58,69].filter(n=>n<=report.pages);
    for(const n of samples){const selector='#folio-'+String(n).padStart(3,'0');await page.$eval(selector,e=>e.scrollIntoView());await (await page.$(selector)).screenshot({path:path.join(out,'page-'+String(n).padStart(3,'0')+'.png')});}
    if(report.overflows.length||report.broken.length||report.unreferenced.length||errors.length||!report.a4)throw new Error('Validation failed. Inspect output/validation.json and page previews.');
    if(!process.argv.includes('--check')){
      // PDF viewers can anti-alias touching SVG rectangles independently, making
      // a dark grid. Rasterize only the print images at 3x their largest printed
      // size; the offline HTML and catalog retain the original editable SVGs.
      await page.evaluate(async()=>{
        const groups=new Map();
        for(const img of document.images){if(!img.getAttribute('src').endsWith('.svg'))continue;const src=img.src;if(!groups.has(src))groups.set(src,[]);groups.get(src).push(img);}
        window.__printOriginals=[];
        for(const [src,images] of groups){
          const source=images[0];const maxWidth=Math.max(...images.map(i=>i.getBoundingClientRect().width));
          const width=Math.max(1,Math.min(3200,Math.ceil(maxWidth*3)));
          const canvas=document.createElement('canvas');canvas.width=width;canvas.height=Math.max(1,Math.round(width*source.naturalHeight/source.naturalWidth));
          const ctx=canvas.getContext('2d');ctx.imageSmoothingEnabled=false;ctx.drawImage(source,0,0,canvas.width,canvas.height);
          const data=canvas.toDataURL('image/png');
          for(const img of images){window.__printOriginals.push([img,img.getAttribute('src')]);img.src=data;await img.decode();}
        }
      });
      await page.pdf({path:path.join(out,'CASE-CLOSED-Brand-Kit.pdf'),preferCSSPageSize:true,printBackground:true,displayHeaderFooter:false,timeout:240000,tagged:true});
      console.log('PDF written: '+path.join(out,'CASE-CLOSED-Brand-Kit.pdf'));
      await page.evaluate(async()=>{for(const [img,src] of window.__printOriginals){img.src=src;await img.decode();}delete window.__printOriginals;});
    }
    await page.emulateMediaType('screen');
    await page.setViewport({width:1440,height:1000});await page.evaluate(()=>scrollTo(0,0));
    await page.screenshot({path:path.join(out,'desktop-preview.png')});
    await page.type('#asset-search','primary selected');
    const matches=await page.$$eval('#search-results a',els=>els.map(e=>e.textContent));
    if(!matches.some(m=>m.includes('ui_btn_primary_selected')))throw new Error('Asset search did not find expected revised button.');
    await page.$eval('#asset-search',el=>{el.value='';el.dispatchEvent(new Event('input',{bubbles:true}));});
    const animation=await page.$('.animate-toggle');await animation.click();
    await new Promise(resolve=>setTimeout(resolve,370));
    const playing=await page.$eval('.animation-demo .animation-frame',el=>el.textContent);
    if(playing==='Frame 01 / 08')throw new Error('Animation did not advance.');
    await animation.click();
    await page.setViewport({width:390,height:844});await page.evaluate(()=>scrollTo(0,0));
    const horizontalOverflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth+1);
    if(horizontalOverflow)throw new Error('Mobile layout overflows horizontally.');
    await page.screenshot({path:path.join(out,'mobile-preview.png')});
    console.log('Search, animation controls and mobile width checks passed.');
  }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
