import { chromium } from 'playwright';
import fs from 'node:fs';
import http from 'node:http';
import path from 'node:path';
const server=http.createServer((req,res)=>{
 const p=path.resolve('.'+decodeURIComponent(req.url.split('?')[0]));
 if(req.url!=='/'&&!p.startsWith(process.cwd()+'/')){res.writeHead(403);return res.end();}
 const types={'.js':'text/javascript','.glb':'model/gltf-binary','.html':'text/html'};
 if(req.url==='/'){res.setHeader('Content-Type','text/html');return res.end('<script type="importmap">{"imports":{"three":"/node_modules/three/build/three.module.js","three/addons/":"/node_modules/three/examples/jsm/"}}</script>');}
 if(!fs.existsSync(p)||!fs.statSync(p).isFile()){res.writeHead(404);return res.end();}
 res.setHeader('Content-Type',types[path.extname(p)]||'application/octet-stream');fs.createReadStream(p).pipe(res);
});
await new Promise(r=>server.listen(8080,'127.0.0.1',r));
let browser;
try {
 browser=await chromium.launch({headless:true,args:['--no-sandbox','--enable-unsafe-swiftshader']});
 const page=await browser.newPage({viewport:{width:390,height:844},deviceScaleFactor:1});
 await page.goto('http://127.0.0.1:8080/');
 await page.evaluate(()=>{if(!document.body)document.documentElement.appendChild(document.createElement('body'));});
 const root='assets/art-library/staging';
 for(const batch of (process.argv[2]?[process.argv[2]]:fs.readdirSync(root))){
  const dir=path.join(root,batch);if(!fs.statSync(dir).isDirectory())continue;
  const report=[];
  for(const file of fs.readdirSync(dir).filter(x=>x.endsWith('.glb'))){
   try{
    const result=await page.evaluate(async url=>{
     const T=await import('/node_modules/three/build/three.module.js');const {GLTFLoader}=await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js');
     const g=await new GLTFLoader().loadAsync(url);const scene=new T.Scene();scene.background=new T.Color(0x777b75);scene.add(g.scene);
     const b=new T.Box3().setFromObject(g.scene);const center=b.getCenter(new T.Vector3());const size=b.getSize(new T.Vector3()).length();if(!(size>0))throw Error('Empty bounds');
     const camera=new T.OrthographicCamera(-size,size,size,-size,.01,1000);camera.position.copy(center).add(new T.Vector3(2,3,4).multiplyScalar(size));camera.lookAt(center);
     scene.add(new T.HemisphereLight(0xffffff,0x554433,2));const light=new T.DirectionalLight(0xffffff,3);light.position.set(3,5,2);scene.add(light);
     if(window.oldRenderer){window.oldRenderer.dispose();window.oldRenderer.forceContextLoss();} const renderer=window.oldRenderer=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});renderer.setSize(390,390);document.body.replaceChildren(renderer.domElement);renderer.render(scene,camera);
     const gl=renderer.getContext();if(gl.getError()!==gl.NO_ERROR||renderer.info.render.triangles===0)throw Error('WebGL render failed');
     return {triangles:renderer.info.render.triangles,drawCalls:renderer.info.render.calls};
    },'/'+dir+'/'+file);
    await page.locator('canvas').screenshot({path:path.join(dir,file.replace('.glb','_runtime.png'))});
    report.push({id:file,pass:true,...result});
   }catch(e){report.push({id:file,pass:false,error:String(e)});}
  }
  fs.writeFileSync(path.join(dir,'runtime.json'),JSON.stringify(report,null,2));
 }
}finally{await browser?.close();server.close();}
