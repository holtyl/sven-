// Run with Node 22+ and Pillow. Dependency folder contains Three r160 module,
// original GLTFLoader.js and BufferGeometryUtils.js with local imports resolved.
// This is a loader/decode/geometry smoke test, NOT a GPU or iPhone benchmark.
import { readFile, writeFile } from "node:fs/promises";
import { fileURLToPath, pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { spawnSync } from "node:child_process";
import assert from "node:assert/strict";

const dep=resolve(process.argv[2] || "smoke");
const folder=resolve(process.argv[3] || "assets/art-library/staging/sven-props/mimir-farm-01");
globalThis.self=globalThis;
const textureSizes=[];
globalThis.createImageBitmap=async blob=>{
  const bytes=Buffer.from(await blob.arrayBuffer());
  const exec=spawnSync("python3",["-c","from PIL import Image;import io,sys;im=Image.open(io.BytesIO(sys.stdin.buffer.read()));im.load();print(*im.size)"],{input:bytes,encoding:"utf8"});
  assert.equal(exec.status,0,exec.stderr);
  const [width,height]=exec.stdout.trim().split(" ").map(Number);
  assert([256,512,1024].includes(width)&&width===height,"mobile map size");
  textureSizes.push([width,height]);
  return {width,height}; // Actual decode above; there is no browser canvas here.
};
const M=await import(pathToFileURL(resolve(dep,"three.module.js")).href);
const {GLTFLoader}=await import(pathToFileURL(resolve(dep,"GLTFLoader.js")).href);
assert.equal(M.REVISION,"160");
const plan=JSON.parse(await readFile(resolve(folder,"manifest.json"),"utf8"));
const report=[];
for(const entry of plan){
 const data=await readFile(resolve(folder,entry.file));
 const before=textureSizes.length;
 const g=await new GLTFLoader().parseAsync(data.buffer.slice(data.byteOffset,data.byteOffset+data.byteLength),"");
 g.scene.updateMatrixWorld(true);
 let triangles=0,maps=0;
 g.scene.traverse(o=>{
  if(!o.isMesh)return;
  const gm=o.geometry;
  triangles+=(gm.index?.count??gm.attributes.position.count)/3;
  assert(gm.attributes.position.array.every(Number.isFinite));
  for(const m of [o.material].flat()){
   if(m.map){assert(m.map.image.width>0);maps++;}
   if(m.normalMap){assert(m.normalMap.image.width>0);maps++;}
  }
 });
 const box=new M.Box3().setFromObject(g.scene);
 assert(!box.isEmpty()&&Math.abs(box.min.y-(entry.bounds_min_z_m??0))<0.0012,entry.id+" ground pivot");
 assert.equal(triangles,entry.triangles,entry.id);
 assert.equal(textureSizes.length-before,entry.images,entry.id+" embedded image decode");
 assert(maps>0);
 report.push({id:entry.id,triangles,imagesDecoded:textureSizes.length-before,ground:box.min.y});
}
const result={status:"pass",threeRevision:M.REVISION,models:report,webgl:"not tested",game:"not integrated",ios:"not tested"};
await writeFile(resolve(folder,"loader-qa.json"),JSON.stringify(result,null,2)+"\n");
console.log(JSON.stringify(result,null,2));
