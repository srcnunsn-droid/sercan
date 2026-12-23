// node threejs/render.js --shot 3 --out DIR [--w 1920 --h 804] [--frames 0,50]   |   --serve: canlı önizleme
import http from 'http'; import fs from 'fs'; import path from 'path'; import {createRequire} from 'module'; import {fileURLToPath} from 'url';
const A=process.argv, arg=(k,d)=>{const i=A.indexOf('--'+k);return i<0?d:A[i+1]}, ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const MIME={'.html':'text/html','.js':'text/javascript','.jpg':'image/jpeg','.png':'image/png'};
const srv=http.createServer((q,r)=>{const p=path.join(ROOT,path.normalize(decodeURIComponent(q.url.split('?')[0])));if(!p.startsWith(ROOT+path.sep)||!fs.existsSync(p)||fs.statSync(p).isDirectory()){r.writeHead(404);return r.end()}
 r.writeHead(200,{'content-type':MIME[path.extname(p)]||'application/octet-stream'});fs.createReadStream(p).pipe(r)});
await new Promise(ok=>srv.listen(A.includes('--serve')?8080:0,'127.0.0.1',ok)); const port=srv.address().port;
if(A.includes('--serve'))console.log(`http://127.0.0.1:${port}/threejs/index.html?shot=3  (veya shot=5)`);
else{const {chromium}=createRequire(import.meta.url)('playwright'); const w=+arg('w',1920),h=+arg('h',804),shot=arg('shot','3'),out=arg('out','renders/s'+shot);fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}),p=await b.newPage({viewport:{width:w,height:h}});
 p.on('console',m=>{if(['error','warning'].includes(m.type())&&!/GPU stall/.test(m.text()))console.log(m.text().slice(0,1500))});p.on('pageerror',e=>console.log('ERR',e.stack));p.setDefaultTimeout(120000);
 await p.goto(`http://127.0.0.1:${port}/threejs/index.html?cap=1&shot=${shot}&w=${w}&h=${h}`);await p.waitForFunction('window.READY');
 const n=await p.evaluate('window.LEN'),fr=arg('frames')?arg('frames').split(',').map(Number):[...Array(n).keys()];
 for(const f of fr){const o=path.join(out,String(f).padStart(4,'0')+'.png');if(!arg('frames')&&fs.existsSync(o))continue;const t0=Date.now();
  const d=await p.evaluate(f=>{window.renderFrame(f);return document.querySelector('canvas').toDataURL('image/png')},f);fs.writeFileSync(o,Buffer.from(d.split(',')[1],'base64'));console.log('T'+shot,f,(Date.now()-t0)/1000+'s');}
 await b.close();srv.close();}
