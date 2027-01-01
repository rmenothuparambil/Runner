import { chromium } from 'playwright';
import { spawn } from 'node:child_process';
import { mkdir, rm } from 'node:fs/promises';
import { resolve } from 'node:path';
const root=process.cwd(),frames=resolve(root,'frames'),duration=120,fps=12;
await rm(frames,{recursive:true,force:true});await mkdir(frames,{recursive:true});
const server=spawn(process.execPath,[resolve(root,'node_modules/vite/bin/vite.js'),'--host','127.0.0.1','--port','4173','--strictPort'],{cwd:root,stdio:'inherit'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
 let ready=false;for(let i=0;i<60;i++){try{const r=await fetch('http://127.0.0.1:4173/');if(r.ok){ready=true;break;}}catch{}await sleep(500);}
 if(!ready)throw new Error('Vite server did not start');
 const browser=await chromium.launch({headless:true,args:['--no-sandbox','--disable-dev-shm-usage','--use-gl=angle','--use-angle=swiftshader','--enable-webgl']});
 const page=await browser.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1});
 page.on('pageerror',e=>console.error('PAGE ERROR',e));
 await page.goto('http://127.0.0.1:4173/',{waitUntil:'networkidle'});
 await page.waitForFunction(()=>window.MODEL_READY===true,{timeout:60000});
 for(let i=0;i<duration*fps;i++){const t=i/fps;await page.evaluate(t=>window.renderFrame(t),t);await page.screenshot({path:resolve(frames,'frame_'+String(i).padStart(5,'0')+'.png')});if(i%120===0)console.log('Rendered',i,'/',duration*fps);}
 await browser.close();
}finally{server.kill('SIGTERM');}
