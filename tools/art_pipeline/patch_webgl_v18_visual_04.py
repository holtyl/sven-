"""Update the v18 visual-03 entry point to visual-04 without touching controls."""
import sys
from pathlib import Path
source=Path(sys.argv[1]).read_text()
s=source.replace('ТЕСТ ГРАФИКИ · 03','ТЕСТ ГРАФИКИ · 04').replace("farm-2d.js?v=3","farm-2d.js?v=4").replace("'v18-visual-03'","'v18-visual-04'")
a=s.index('// Preserve plot centers and stem datum');b=s.index('const cropMat=',a)
s=s[:a]+"""// Raised, ragged-edged cultivated strips, calibrated to the planting centers.
const soilMat=new T.MeshStandardMaterial({color:0xb59576,roughness:1,map:surface('soil').map,
 normalMap:surface('soil').normalMap,normalScale:new T.Vector2(.65,.65),transparent:true,depthWrite:false});
soilMat.onBeforeCompile=s=>{
 s.vertexShader='varying vec3 soilP;\\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\\nsoilP=position;');
 s.fragmentShader='varying vec3 soilP;\\n'+s.fragmentShader.replace('#include <map_fragment>', `#include <map_fragment>
 vec2 field=soilP.xz;
 vec2 d=abs(field)-vec2(.40,1.34);
 float radius=length(max(d,0.))+min(max(d.x,d.y),0.)-.076;
 float drift=.013*sin(field.x*14.+field.y*7.1)+.016*sin(-field.x*12.7+field.y*15.1);
 diffuseColor.a *= 1.-smoothstep(-.024,.052,radius+drift);
 float row=cos(field.x*25.23+sin(field.y*8.)*.14);
 diffuseColor.rgb *= .97+.08*row+.030*sin(field.y*32.+row);
 `);
};
for(let i=0;i<5;i++){
 const field=new T.PlaneGeometry(1.10,3.09,28,60);field.rotateX(-Math.PI/2);
 let fa=field.attributes.position,uv=field.attributes.uv;
 for(let k=0;k<fa.count;k++){let x=fa.getX(k),z=fa.getZ(k);
  const fade=(x,a,b)=>{let u=Math.min(1,Math.max(0,(x-a)/(b-a)));return u*u*(3-2*u)};
  const edge=(1-fade(Math.abs(x)+.009*Math.sin(12*z+i),.34,.534))*(1-fade(Math.abs(z),1.26,1.53));
  const ridge=Math.pow(.5+.5*Math.cos((x-.006*Math.sin(z*8+i))*25.23),2.7);
  fa.setY(k,.007+edge*(.036+.094*ridge+.011*Math.sin(z*13+i)+.006*Math.sin(z*41+x*26)));
  uv.setXY(k,(x+.55)*1.16,(z+1.545)*.95);
 }
 field.computeVertexNormals();
 const visualSoil=art(field,soilMat,-4+i*1.15,0,5,scene);visualSoil.castShadow=false;visualSoil.renderOrder=1;
}
"""+s[b:]
# Stem roots align with the raised strips. Use the same time, amount, and harvest behavior.
s=s.replace("let x=-.43+i*.285,z=-.32+j*.32;","let x=(i-1.5)*.249,z=(j-1)*.268;").replace("let xx=x+(k-1)*.045,zz=z+Math.sin(k*2)*.04,H=","let xx=x+(k-1)*.035,zz=z+Math.sin(k*2)*.036,base=.10,H=").replace("stems,xx,.08+H/2","stems,xx,base+H/2").replace("leaves,xx,.08+H","leaves,xx,base+H").replace("grains,xx+s*.021,.08+H","grains,xx+s*.021,base+H")
a=s.index(' const spread=[.233');b=s.index(' const g=new T.BufferGeometry();',a)
tree=s[a:b].replace("[.233,.203,.258,.225,.197]","[.298,.173,.255,.211,.188]").replace("const k=j/TIER,h=.145+.801*Math.pow(k,.88),n=(low?5:j<6?8:6);","const k=j/(TIER-1),h=.17+.75*Math.pow(k,[.78,1.22,.95,1.10,.89][type]),n=(low?5:j<6?8:6);").replace("(.91+.23*r()),az","(.74+.37*r())*(type===2&&j<2?.87:1),az").replace("const root=[0,h,0],stem=[dx*L*.54,h+lo*.27,dz*L*.54];","const lean=(type-2)*.011*h*h;const root=[lean,h,0],stem=[lean+dx*L*.54,h+lo*.31,dz*L*.54];").replace("const tip=[dx*L,h-lo*.66,dz*L]","const tip=[lean+dx*L,h-lo*(.32+.79*r()),dz*L]").replace(".154+.08*r()+.048*h",".133+.08*r()+.062*h").replace("ww=w*(.84-m*.17)","ww=w*(1.18-m*.24)").replace("const P=[dx*L*t,h2,dz*L*t]","const P=[lean+dx*L*t,h2,dz*L*t]")
s=s[:a]+tree+s[b:]
Path(sys.argv[2]).write_text(s)
