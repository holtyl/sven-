"""Build a visual-only preview from the repository's v19 source."""
from pathlib import Path
import re,hashlib,json
P=Path('.')
src=(P/'v18.html').read_text()
s=src
s=s.replace('Земля Свена 5.5','Земля Свена · Графика').replace('5.5 · V7','ТЕСТ ГРАФИКИ').replace('Весна · Урожай:', 'Стартовая ферма · Урожай:')
s=s.replace('Загрузка сцены…','Загрузка стартовой фермы…')
s=s.replace('<button id="home">⌂</button>','<button id="home" aria-label="Вернуть ракурс">⌂</button>').replace('<button id="minus">−</button>','<button id="minus" aria-label="Отдалить">−</button>').replace('<button id="plus">+</button>','<button id="plus" aria-label="Приблизить">+</button>')
theme="""
:root{color-scheme:dark}
body{background:#19251b;color:#f4ebd7}
header,footer{border:0;left:0;right:0;background:linear-gradient(102deg,#151912f5,#282718ee);color:#f0e6cd;box-shadow:0 2px 14px #11170d33}
header{padding:calc(env(safe-area-inset-top) + 10px) 16px 10px;border-bottom:1px solid #b0894a77}
h1{font-weight:600;font-size:21px;letter-spacing:.03em}
h1 small{font:600 9px/1.2 system-ui,sans-serif;letter-spacing:.12em;margin-left:4px;color:#ead7a4;border:1px solid #92774a77;border-radius:20px;white-space:nowrap;padding:4px 6px}
header>small{font:13px/1.5 system-ui;color:#d9caa7}
footer{gap:6px;padding:8px 9px calc(8px + env(safe-area-inset-bottom));border-top:1px solid #b0894a77}
footer button{padding:8px;min-width:37px;min-height:44px;background:#383323;color:#faecca;border:1px solid #9d8458aa;font:700 13px system-ui;flex:0 0 auto}
footer #sow,footer #reap{flex:1 1 58px;max-width:144px}
footer button.active{background:#806635;border-color:#ebc76a;color:#fff2cb}
#info{bottom:calc(75px + env(safe-area-inset-bottom));background:#22251bf3;border-color:#957746}
#status{top:calc(84px + env(safe-area-inset-top));font:14px system-ui;color:#f4e6c3;text-shadow:0 1px 5px #14160e;z-index:3}
#hint{bottom:calc(65px + env(safe-area-inset-bottom));margin:auto;max-width:360px;font:13px system-ui;color:#f4e6c3;background:#21261bdd;border:1px solid #ae93564d}
@media(max-width:370px){footer{gap:3px;padding-inline:5px}footer button{padding:7px 5px;min-width:33px}h1{font-size:18px}}
"""
s=s.replace('</style>',theme+'</style>')
s=s.replace('(async()=>{try{let T;for(const url of [\'./vendor/three.module.js\',\'https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.module.js\',\'https://unpkg.com/three@0.160.1/build/three.module.js\']){try{T=await Promise.race([import(url),new Promise((_,reject)=>setTimeout(()=>reject(Error(\'timeout\')),8000))]);break}catch(e){}}if(!T)throw Error(\'Не удалось загрузить Three.js\');',"(async()=>{try{const T=await import('./vendor/three.module.js'); const { GLTFLoader }=await import('./assets/visual-v18/GLTFLoader.js');")
s=s.replace('0xa8c4c3','0x809d9d').replace('0x8fa78a,.012','0x6f8c76,.014')
s=s.replace('setPixelRatio(Math.min(devicePixelRatio,1.15))','setPixelRatio(Math.min(devicePixelRatio,1.20))').replace('toneMappingExposure=1.19','toneMappingExposure=1.12')
s=s.replace('0xe6f1ff,0x8c815f,1.65','0xdce8ff,0x807054,1.17').replace('0xffe4b8,3.3','0xffdbab,2.78').replace('sun.position.set(-9,15,11)','sun.position.set(-8,12,7)')
s=s.replace('target=new T.Vector3(-.5,0,1),zoom=.85','target=new T.Vector3(-.85,0,1.20),zoom=1.04')
s=s.replace("target.set(-.5,0,1);zoom=.85","target.set(-.85,0,1.20);zoom=1.04")
old="(library[name]?'./assets/nordic-library/'+library[name]:'./assets/materials/'+name)+'_'+suffix+'.png'"
target="(name==='thatch'?'./assets/visual-v18/thatch_'+suffix+'.jpg':((library[name]?'./assets/nordic-library/'+library[name]:name==='planks'?'./assets/nordic-library/materials/oak/oak_03':name==='endgrain'?'./assets/nordic-library/materials/dark_timber/dark_timber_03':'./assets/materials/'+name)+'_'+suffix+'.png'))"
assert old in s
s=s.replace(old,target)
s=s.replace('new T.Color(0x84946a),new T.Color(0xb9bf91)','new T.Color(0x4a6938),new T.Color(0x92a049)')
a=s.index('let gm=new T.MeshStandardMaterial(');b=s.index('// Independent architectural kit',a)
s=s[:a]+'''let gm=new T.MeshStandardMaterial({vertexColors:true,...surface('grass',36),normalScale:new T.Vector2(.74,.74)});
gm.onBeforeCompile=s=>{
 s.uniforms.earthTex={value:surface('trail').map};s.uniforms.mossTex={value:surface('moss').map};
 s.vertexShader='varying vec3 terrainP;\\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nterrainP=position;');
 s.fragmentShader=`varying vec3 terrainP; uniform sampler2D earthTex; uniform sampler2D mossTex;
 float lineD(vec2 p,vec2 a,vec2 b){vec2 d=b-a;return length(p-a-d*clamp(dot(p-a,d)/dot(d,d),0.,1.));}
 ` +s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
 vec2 p=terrainP.xz;
 float n=sin(p.x*1.6+sin(p.y*1.1))*cos(p.y*1.7)+.40*sin(p.x*5.1+p.y*3.7);
 float row=lineD(p,vec2(-7.7,2.0),vec2(7.15,2.0))-.73;
 float sw=lineD(p,vec2(-1.68,.14),vec2(-1.68,2.0))-.46;
 float barn=lineD(p,vec2(4.35,-.4),vec2(4.35,2.0))-.45;
 float well=lineD(p,vec2(2.45,1.23),vec2(2.45,2.0))-.34;
 float field=lineD(p,vec2(-1.98,2.0),vec2(-1.98,3.53))-.42;
 float road=1.-smoothstep(-.12,.11,min(min(row,sw),min(min(barn,well),field))+.055*n);
 float edge=1.-smoothstep(.0,.25,abs(max(abs((p.x+1.)/2.14),abs((p.y+2.)/1.40))-1.))*.25;
 float yard=smoothstep(.68,1.36,n)*.22+(1.-edge)*.67;
 float moss=smoothstep(.00,.85,-n)*.44;
 diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(mossTex,p*.70).rgb*vec3(.38,.62,.26),moss);
 vec3 earth=texture2D(earthTex,p*.83).rgb*vec3(.76,.48,.29);
 diffuseColor.rgb=mix(diffuseColor.rgb,earth,max(road*.98,yard));
 `)};
let land=new T.Mesh(ground,gm);land.receiveShadow=true;scene.add(land);
const roadGroup=new T.Group();scene.add(roadGroup);roadGroup.userData.decorative=true;
// Path network is one material mask on the ground, not stacked geometry.
const svenWalkEdit={junction:[-1.68,2.0],porch:[-1.68,.14],main:[[-7.7,2.0],[7.15,2.0]],field:[-1.98,3.53]};
'''+s[b:]
a=s.index("let main=groupAt(-1,0,-2,scene);");b=s.index('let barn=groupAt(4.35',a)
s=s[:a]+'''let main=groupAt(-1,-.078,-2,scene);main.userData.pick='Дом Свена';main.userData.entrance=[-.68,0,2.12];
const approvedHouse=await new GLTFLoader().loadAsync('./assets/visual-v18/sven.glb');
main.rotation.y=-Math.PI/2; main.add(approvedHouse.scene);
approvedHouse.scene.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
const showRoom={version:'v18-visual-01',house:'mimir_log_rune_entry',plots:15,walk:svenWalkEdit,houseGrade:-.078};
'''+s[b:]
s=s.replace('for(let i=0;i<32;i++){let x=-2.5+i*.085,z=.55+.14*Math.sin(i*2);cyl','for(let i=0;i<32;i++){let x=-3.2+i*.104,z=.38+.16*Math.sin(i*2);if(Math.abs(x+1.68)<.55)continue;cyl')
s=s.replace('x=-3.15+i*.24+row*.12,y=.14+row*.22,z=-.55','x=-4.3+i*.16+row*.12,y=.14+row*.22,z=-.79')
s=s.replace('new T.Color(0xffd8b7)','new T.Color(0xffdeb2)')
s=s.replace('0x493326,roughness:1,normalMap:surface(\'soil\').normalMap','0x583323,roughness:1,map:surface(\'soil\').map,normalMap:surface(\'soil\').normalMap')
s=s.replace('[[-1,-2,4.2,4.6],[.45,-2.58,2.8,2.7],[4.35,-1.9,3.7,3.6],[2.45,.65,1.5,1.4]]','[[-1,-2,5.1,3.5],[4.35,-1.9,3.7,3.6],[2.45,.65,1.5,1.4]]')
s=s.replace("for(let i=0;i<360;i++){let x=-6.9+rand()*13.8,z=2+(rand()-.5)*1.55;o.position","for(let i=0;i<360;i++){let x=-6.9+rand()*13.8,z=2+(i%2?-1:1)*(.82+rand()*.22);if(Math.abs(x+1.68)<.55||Math.abs(x+1.98)<.5||Math.abs(x-4.35)<.60||Math.abs(x-2.45)<.43){m.setMatrixAt(i,new T.Matrix4().makeScale(0,0,0));continue;}o.position")
s=s.replace('s.position.set(-1.77+f*.85+Math.sin(f*7+i)*.09,4.33+f*2.0,-2.35+f*.35)','s.position.set(-.31+f*.85+Math.sin(f*7+i)*.09,3.24+f*2.0,-1.43+f*.35)')
s=s.replace('shadow.mapSize.set(1536,1536)','shadow.mapSize.set(1536,1536)')
# Retain the pre-existing planting and collection code, timing and click targets verbatim.
required=[l for l in src.splitlines() if l.startswith(('const plots=[],duration=','function grow(','function collect(','function plotAt(','function apply(','renderer.domElement.onpointermove','renderer.domElement.onpointerup','plant.onclick'))]
assert len(required)>=7 and all(l in s for l in required),[l[:90] for l in required if l not in s]
s=s.replace("(async()=>{const status=document.querySelector('#status');try{\nconst {GLTFLoader}=await import('https://esm.sh/three@0.160.1/examples/jsm/loaders/GLTFLoader.js');","let openedLibrary=false; async function openLibrary(){if(openedLibrary)return;openedLibrary=true;const status=document.querySelector('#status');try{")
s=s.replace("root='./assets/art-library/staging/batch50-v7/'","root='https://holtyl.github.io/sven-/assets/art-library/staging/batch50-v7/'")
s=s.replace("}catch(e){status.textContent='V7: '+e.message}})();","}catch(e){status.textContent='Каталог V7 недоступен: '+e.message;openedLibrary=false}}")
s=s.replace("onclick=()=>{target.set(13,0,0);zoom=.85;view();resize()};","onclick=()=>{target.set(13,0,0);zoom=.85;view();resize();openLibrary()};")
s=s.replace("renderer.render(scene,camera);let lastFrame","renderer.render(scene,camera);document.documentElement.dataset.svenReady='1';window.svenVisual=showRoom;let lastFrame")
s=s.replace("'Ошибка: '+e.message","'Сцена не загрузилась: '+e.message")
# More closely spaced spruce around the yard without intruding on the sowing area.
pine="""for(let [x,z,H,type] of [[-5.35,-3.38,3.56,0],[-4.3,-4.78,3.01,1],[-6.45,-4.81,4.24,0],[5.12,-3.94,3.14,2],[6.09,-4.60,3.89,0],[6.40,.71,2.37,1],[-6.37,.58,2.55,2]]){let p=groupAt(x,elevation(x,z),z,scene);p.scale.setScalar(H);art(trunkGeo,barkM,0,.5,0,p);let crown=art(treeModels[type][0],foliageM,0,0,0,p);crown.castShadow=true;treeNodes.push({p,crown,type});}
"""
s=s.replace("function updateLOD()",pine+"function updateLOD()")
# A load-time 2D route keeps the visual test navigable when WebGL is unavailable.
s=s.replace("<script>\n(async","<script src='assets/visual-v18/farm-2d.js'></script><script>\n(async",1)
s=s.replace("const T=await import('./vendor/three.module.js');","if(new URLSearchParams(location.search).get('mode')==='2d'){await window.startFarm2D();return;}const T=await import('./vendor/three.module.js');",1)
s=s.replace("}catch(e){document.querySelector('#status').textContent='Сцена не загрузилась: '+e.message;}})();", " }catch(e){document.querySelector('#status').textContent='Открываю облегчённый вид…';try{await window.startFarm2D()}catch(other){document.querySelector('#status').textContent='Не удалось открыть двор: '+other.message}}})();")
s=s.replace("window.addEventListener('error',()=>{document.querySelector('#status').textContent='Ошибка загрузки WebGL или библиотеки. Обновите страницу.'},true)","window.addEventListener('error',e=>{if(e.target===window&&!document.documentElement.dataset.svenReady)document.querySelector('#status').textContent='Ошибка загрузки. Обновите страницу.'},true)")
assert "startFarm2D" in s and "src='assets/visual-v18/farm-2d.js'" in s
assert "function openLibrary()" in s and "mimir_log_rune_entry" in s and "svenReady='1'" in s
assert "https://esm.sh" not in s
if '<script>' not in s:raise ValueError('missing app script')
(P/'dist/index.html').write_text(s,encoding='utf-8')
(P/'dist/visual-build.json').write_text(json.dumps({'base':'v18.html','source_sha256':hashlib.sha256(src.encode()).hexdigest(),'unchanged_planting_assertions':len(required),'visual_only':True,'house':'mimir_log_rune_entry','grade_offset':-.078,'trails_network':'mesh-free material mask','gameplay_live_unchanged':True},indent=2)+'\n')
print('OK preview build, unchanged interaction lines:',len(required))
