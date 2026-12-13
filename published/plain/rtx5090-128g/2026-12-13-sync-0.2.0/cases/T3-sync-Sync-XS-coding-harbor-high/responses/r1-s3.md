Below is a single, self‑contained HTML file. Save it as `harbor.html` and open it in Chrome. It builds the whole scene out of chunky voxels (instanced cubes), renders immediately, and you can orbit / zoom / pan with the mouse. Clicking objects pops a little info card. You can drag the time‑of‑day slider (windows, lanterns and the rotating beacon light up after dusk), toggle waves / full sails / gulls, and snap the camera to preset views.

```html
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width,initial-scale=1"/>
<title>Voxel Harbour — a sailing ship calling in</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#070d1c;
    font-family:ui-sans-serif,system-ui,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;}
  canvas{display:block;}
  #ui{position:fixed;top:14px;left:14px;padding:14px 16px;
    background:rgba(9,14,26,.66);border:1px solid rgba(255,255,255,.16);
    border-radius:14px;color:#eaf2ff;backdrop-filter:blur(7px);
    box-shadow:0 10px 28px rgba(0,0,0,.4);max-width:330px;user-select:none;}
  #ui h1{margin:0 0 6px;font-size:15px;font-weight:700;letter-spacing:.4px;}
  #ui .sub{font-size:12px;color:#b7c7db;margin:0 0 10px;line-height:1.45;}
  .row{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;}
  button{background:rgba(255,255,255,.10);border:1px solid rgba(255,255,255,.2);
    color:#eaf2ff;border-radius:9px;padding:6px 10px;font-size:12px;cursor:pointer;}
  button:hover{background:rgba(255,255,255,.2);}
  button:active{background:rgba(121,179,224,.55);}
  label{font-size:12px;color:#b7c7db;}
  input[type=range]{width:100%;accent-color:#79b3e0;}
  .chk{display:flex;gap:16px;margin-top:6px;font-size:12px;color:#b7c7db;}
  .chk input{accent-color:#79b3e0;}
  #hint{font-size:11px;color:#93a6bd;margin-top:10px;}
  #toast{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);
    padding:10px 15px;background:rgba(9,14,26,.72);border:1px solid rgba(255,255,255,.2);
    border-radius:11px;color:#eaf2ff;font-size:13px;pointer-events:none;
    opacity:0;transition:opacity .25s;max-width:520px;text-align:center;}
  #toast b{color:#ffd27a;}
  #toast span{color:#b7c7db;font-size:12px;}
  #toast.show{opacity:1;}
  #err{position:fixed;top:50%;left:50%;transform:translate(-50%,-50%);
    color:#ffd070;font-size:14px;text-align:center;max-width:460px;line-height:1.5;}
</style>
</head>
<body>
<div id="ui">
  <h1>A Sailing Ship Calling at the Harbour</h1>
  <p class="sub">Voxel scene — brick quay, lighthouse beacon, customs house and the trading barque <em>Meridian</em>, moored off the timber pier. Drag to orbit · scroll to zoom · right‑drag to pan · click things to inspect them.</p>
  <div class="row">
    <button data-view="harbor">Harbour view</button>
    <button data-view="ship">The ship</button>
    <button data-view="light">Lighthouse</button>
    <button data-view="town">Town</button>
    <button data-view="aerial">Aerial</button>
    <button id="auto">Auto time: off</button>
    <button id="reset">Reset view</button>
  </div>
  <label>Time of day &nbsp;<input id="time" type="range" min="0" max="100" value="58"/></label>
  <div class="chk">
    <label><input type="checkbox" id="cbWaves" checked/> waves</label>
    <label><input type="checkbox" id="cbSails" checked/> full sails</label>
    <label><input type="checkbox" id="cbGulls" checked/> gulls</label>
  </div>
  <div id="hint">Tip: slide toward night — windows, lanterns and the beacon glow; the barque rides the swell.</div>
</div>
<div id="toast"></div>
<div id="err"></div>

<script type="importmap">
{"imports":{
  "three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
  "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
}}
</script>
<script type="module">
const errEl=document.getElementById('err');
async function boot(){
 try{
  const THREE=await import('three');
  const {OrbitControls}=await import('three/addons/controls/OrbitControls.js');

  /* ---------- renderer ---------- */
  const renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  renderer.setSize(innerWidth,innerHeight);
  renderer.shadowMap.enabled=true;
  renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  renderer.toneMapping=THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure=1.05;
  document.body.appendChild(renderer.domElement);

  const scene=new THREE.Scene();
  scene.fog=new THREE.FogExp2(0x070d1c,0.0085);
  scene.background=new THREE.Color(0x070d1c);

  const camera=new THREE.PerspectiveCamera(55,innerWidth/innerHeight,0.4,700);
  const controls=new OrbitControls(camera,renderer.domElement);
  controls.enableDamping=true; controls.dampingFactor=.08;
  controls.minDistance=6; controls.maxDistance=170;
  controls.target.set(12,9,8);
  camera.position.set(52,30,46);

  /* ---------- lights ---------- */
  const hemi=new THREE.HemisphereLight(0xbfe4ff,0xb7c5d6,0.55); scene.add(hemi);
  const sun=new THREE.DirectionalLight(0xffffff,1.2);
  sun.castShadow=true; sun.shadow.mapSize.set(2048,2048);
  const sc=sun.shadow.camera; sc.left=-58;sc.right=58;sc.top=58;sc.bottom=-58;sc.near=0.5;sc.far=230;
  sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.4;
  scene.add(sun); scene.add(sun.target);

  /* ---------- helpers ---------- */
  const dummy=new THREE.Object3D();
  const pickMeshes=[]; const flashTimers=[];
  function hash3(x,y,z){const s=Math.sin(x*37.77+y*91.11+z*53.13);return s-Math.floor(s);}
  function jit(hex,x,y,z,amt){const c=new THREE.Color(hex);const h=hash3(x,y,z);
    c.offsetHSL((h-0.5)*0.04,(h-0.5)*0.06,(h-0.5)*amt);return c;}

  /* static voxel batcher: merges every colour+dims combo into one InstancedMesh */
  class VB{
    constructor(){this.map=new Map();}
    add(x,y,z,hex,sx=1,sy=1,sz=1){const k=hex+'|'+sx+'|'+sy+'|'+sz;
      let a=this.map.get(k); if(!a)this.map.set(k,a=[[]]); a.push([x,y,z]);}
    flush(parent,label,blurb,shadow){
      shadow=shadow||{cast:true,receive:true};
      for(const [k,arr] of this.map){
        const p=k.split('|'), hex=p[0], sx=+p[1], sy=+p[2], sz=+p[3];
        const geo=new THREE.BoxGeometry(sx,sy,sz);
        const mat=new THREE.MeshLambertMaterial({color:0xffffff});
        const inst=new THREE.InstancedMesh(geo,mat,arr.length);
        const col=new THREE.Color();
        arr.forEach((v,i)=>{dummy.position.set(v[0],v[1],v[2]);dummy.rotation.set(0,0,0);dummy.scale.set(1,1,1);
          dummy.updateMatrix(); inst.setMatrixAt(i,dummy.matrix);
          inst.setColorAt(i,jit(hex,v[0],v[1],v[2],0.09));});
        inst.instanceMatrix.needsUpdate=true; if(inst.instanceColor)inst.instanceColor.needsUpdate=true;
        inst.castShadow=shadow.cast; inst.receiveShadow=shadow.receive;
        inst.userData={label,blurb}; pickMeshes.push(inst); parent.add(inst);
      }
    }
  }

  /* dynamic instanced mesh (animated every frame) */
  function dyn(entries,mat,parent,label,blurb,shadow){
    shadow=shadow||{cast:true,receive:false};
    const geo=new THREE.BoxGeometry(1,1,1);
    const inst=new THREE.InstancedMesh(geo,mat,entries.length);
    const col=new THREE.Color();
    entries.forEach((e,i)=>{dummy.position.set(e.x||0,e.y||0,e.z||0);dummy.scale.set(e.sx||1,e.sy||1,e.sz||1);
      dummy.rotation.set(0,0,0);dummy.updateMatrix();inst.setMatrixAt(i,dummy.matrix);
      inst.setColorAt(i,e.c?new THREE.Color(e.c):new THREE.Color(0xffffff));});
    inst.instanceMatrix.needsUpdate=true; if(inst.instanceColor)inst.instanceColor.needsUpdate=true;
    inst.castShadow=shadow.cast; inst.receiveShadow=shadow.receive;
    if(label){inst.userData={label,blurb};pickMeshes.push(inst);}
    parent.add(inst); return inst;
  }

  function ropeLine(vb,a,b,n,sag){
    for(let i=0;i<n;i++){
      const f=i/(n-1);
      const x=a[0]+(b[0]-a[0])*f, y=a[1]+(b[1]-a[1])*f-Math.sin(Math.PI*f)*sag, z=a[2]+(b[2]-a[2])*f;
      vb.add(x,y,z,'#b7b197',0.25,0.25,0.25);
    }
  }
  function coil(vb,x,y,z,r){
    for(let i=0;i<6;i++){const a=i*Math.PI/3;vb.add(x+Math.cos(a)*r,y,z+Math.sin(a)*r,'#b7b197',0.35,0.2,0.35);}
  }
  function person(vb,x,z,foot,shirt,pants,skin,hat,s){
    s=s||1;
    vb.add(x-0.24*s,foot+0.45*s,z, pants,0.5*s,0.9*s,0.45*s);
    vb.add(x+0.24*s,foot+0.45*s,z, pants,0.5*s,0.9*s,0.45*s);
    vb.add(x,foot+1.12*s,z, shirt,0.7*s,0.75*s,0.5*s);
    vb.add(x-0.55*s,foot+1.05*s,z, skin,0.3*s,0.6*s,0.3*s);
    vb.add(x+0.55*s,foot+1.05*s,z, skin,0.3*s,0.6*s,0.3*s);
    vb.add(x,foot+1.62*s,z, skin,0.5*s,0.5*s,0.5*s);
    vb.add(x,foot+2.0*s,z, hat,0.55*s,0.35*s,0.55*s);
  }

  /* ---------- palette ---------- */
  const P={
    seaS:'#4ea3d6', seaM:'#2f7cb6', seaD:'#1b5689', foam:'#e9f4fb',
    cobA:'#6b7280', cobB:'#77828f', stoneD:'#575f6b', wall:'#3d4552', rock:'#5b6270',
    plank:'#8a5f2e', post:'#5a4522', deck:'#9d6f3c', deckB:'#8b5f31',
    mast:'#6f4f27', hullB:'#262f3c', hullRed:'#7c2f22', stripe:'#ece3c9', gold:'#d7b25a',
    sail:'#f0e7d3', rope:'#b7b197', iron:'#39424f', ironD:'#2b333d',
    brick:'#a3544e', slate:'#44505f', brownRoof:'#6f4a2f', plaster:'#ece3d2', door:'#4a3218',
    lit:'#ffd27a', crate:'#b4753a', crateLid:'#7a5227', barrel:'#5f4526', sack:'#c9a86f',
    skin:'#d6a472', hat:'#2c3742', leaf:'#3f7a44', leafD:'#345f38', trunk:'#5c432c',
    birdW:'#f2f4fa', birdD:'#c2ccd9', beak:'#d6a84a', cloud:'#eef4fb', cloudS:'#c9d7e8',
    flame:'#ffcf7a', flameO:'#f7a94a', towerR:'#c93b34', towerW:'#f2efe4',
    horse:'#b8b2a4', mane:'#7a746a', woodD:'#43361f', smoke:'#d8dfe7', star:'#ffffff',
    sunC:'#ffefc0', sunE:'#ffd27a', moon:'#cdd7ea', moonD:'#9aa6b8'
  };

  /* ============ LAND / QUAY ============ */
  const world=new THREE.Group(); scene.add(world);

  { const vb=new VB();
    for(let x=-40;x<=-14;x++)for(let z=-28;z<=24;z++){
      vb.add(x,2,z,((x+z)%2)?P.cobA:P.cobB); vb.add(x,1,z,P.stoneD);}
    for(let z=-28;z<=24;z++)for(let y=-1;y<=2;y++) vb.add(-14,y,z,P.wall);
    vb.flush(world,'Town quay','Cobblestones laid along the waterfront.');
  }

  /* ============ PIER ============ */
  { const vb=new VB();
    for(let x=-13;x<=4;x++)for(let z=-3;z<=1;z++) vb.add(x,2,z,P.plank);
    for(let x=-12;x<=4;x+=2)for(let z=-3;z<=1;z++)for(let y=-1;y<=2;y++) vb.add(x,y,z,P.post);
    for(let x=-12;x<=4;x+=2){vb.add(x,3,-3,P.iron,0.7,0.5,0.7); vb.add(x,3,1,P.iron,0.7,0.5,0.7);}
    vb.flush(world,'Timber pier','Old pile-driven pier, dark with use.');
  }
  { const vb=new VB();
    const spots=[[4,-1],[4,1],[-16,-12],[-16,-2],[-16,8]];
    for(const [x,z] of spots){ vb.add(x,2.85,z,P.iron,0.7,0.7,0.7); vb.add(x,3.5,z,P.iron,0.6,0.6,0.6); vb.add(x,4.15,z,P.iron,0.45,0.4,0.45); coil(vb,x,2.35,z+0.9,0.45);}
    vb.flush(world,'Iron bollards','Mooring posts for ropes.');
  }

  /* ============ BUILDINGS ============ */
  const litVB=new VB(); const flameEntries=[]; let smokeOrigin=null;
  function building(x0,z0,w,d,h,wall,roof,label,blurb,opts){
    opts=opts||{}; const vb=new VB();
    const doorX=x0+Math.floor(w/2), frontZ=z0+d-1;
    const skip=new Set(); const rows=(opts.winRows)||[5];
    for(const y of rows) for(let x=x0+2;x<x0+w-1;x+=2){ if(x===doorX)continue; skip.add(x+'|'+y+'|'+frontZ);
      litVB.add(x,y,frontZ,P.lit,0.8,1.1,0.4); }
    for(let x=x0;x<x0+w;x++)for(let z=z0;z<z0+d;z++)for(let y=3;y<3+h;y++){
      if(skip.has(x+'|'+y+'|'+z)) continue;
      vb.add(x,y,z,wall,1,1,1);}
    vb.add(doorX,3.5,frontZ,P.door,1,2,0.4);
    vb.add(doorX,4.75,frontZ,P.gold,1.2,0.4,0.4);
    if(opts.sign){ vb.add(doorX,5.6,frontZ,P.gold,2.4,0.55,0.4); vb.add(doorX+1,5.7,frontZ+0.1,P.crateLid,0.4,0.4,0.4);}
    const baseY=3+h, ridge=Math.floor(d/2), ridgeT=Math.floor((d-1)/2);
    for(let t=0;t<d;t++){ const step=ridge-Math.abs(t-ridgeT);
      vb.add(x0+(w-1)/2,baseY+step,z0+t,roof,w,0.6,0.9);}
    if(opts.chimney){ const cx=x0+3,cz=z0+ridgeT, ry=baseY+ridge;
      for(let y=ry;y<ry+3;y++) vb.add(cx,y,cz,P.brick,0.8,1,0.8);
      smokeOrigin={x:cx,y:ry+3.6,z:cz};}
    if(opts.lantern){ litVB.add(doorX+1,4.6,frontZ+0.3,P.lit,0.6,0.6,0.6);
      flameEntries.push({x:doorX+1,y:4.85,z:frontZ+0.3,sx:0.5,sy:0.5,sz:0.5,c:P.flame});}
    vb.flush(world,label,blurb);
  }
  building(-34,-16,12,8,8,P.brick,P.slate,'Brick warehouse','Goods for the barque, stacked beside the crane.',{winRows:[5,7],sign:true});
  building(-24,6,10,6,7,P.brick,P.slate,'Customs house','Excise officers weigh and tax the cargo here.',{winRows:[5],sign:true,chimney:true});
  building(-30,14,8,6,6,P.plaster,P.brownRoof,'Tavern “The Anchor”','Where sailers spend their pay. Lantern glows at dusk.',{winRows:[5],lantern:true});

  /* lamps along the quay + pier */
  const lampVB=new VB();
  const lampSpots=[[-5,-2],[-1,-2],[-20,2],[-28,2]];
  for(const [x,z] of lampSpots){
    for(let y=2;y<=5;y++) lampVB.add(x,y,z,P.iron,0.5,0.6,0.5);
    litVB.add(x,5.6,z,P.lit,0.7,0.7,0.7);
    flameEntries.push({x,y:5.9,z,sx:0.45,sy:0.55,sz:0.45,c:P.flameO});
  }
  lampVB.flush(world,'Lamp posts','Oil lamps on iron posts.');

  /* ============ LIGHTHOUSE HEADLAND ============ */
  { const vb=new VB();
    for(let x=-19;x<=-12;x++)for(let z=-27;z<=-21;z++){
      const dd=Math.hypot(x+16,z+24), hgt=Math.max(1,Math.round(6.5-dd*0.9));
      for(let y=1;y<=hgt;y++) vb.add(x,y,z,P.rock);}
    vb.flush(world,'Rocky headland','Black rocks the sea breaks on.');
  }
  { const vb=new VB();
    for(let y=8;y<=15;y++){ const rad=(y<12)?1:0; const c=((Math.floor((y-8)/2)%2===0)?P.towerW:P.towerR);
      for(let dx=-rad;dx<=rad;dx++)for(let dz=-rad;dz<=rad;dz++) vb.add(-16+dx,y,-24+dz,c);}
    for(let i=0;i<4;i++){const a=i*Math.PI/2; vb.add(-16+Math.cos(a)*1.4,16,-24+Math.sin(a)*1.4,P.iron,0.4,0.8,0.4);}
    vb.add(-16,17,-24,P.iron,1.2,0.8,1.2); vb.add(-16,18,-24,P.iron,0.7,0.5,0.7);
    vb.flush(world,'Beacon tower','Red-and-white striped tower.');
  }
  litVB.add(-16,16,-24,P.lit,1.4,1.3,1.4);
  flameEntries.push({x:-16,y:17.2,z:-24,sx:0.8,sy:0.8,sz:0.8,c:P.flame});
  litVB.flush(world,'Windows & lanterns','Warm glow after sunset.');

  /* beams */
  const beamGroup=new THREE.Group(); beamGroup.position.set(-16,17,-24); scene.add(beamGroup);
  const beamMat=new THREE.MeshBasicMaterial({color:0xffe1a0,transparent:true,opacity:0.2,
    blending:THREE.AdditiveBlending,depthWrite:false,fog:false});
  const beamEntries=[];
  for(const dir of [1,-1]) for(let i=0;i<18;i++){
    const w=0.4+i*0.22;
    beamEntries.push({x:dir*i*2,y:0,z:0,sx:2.2,sy:0.5,sz:0.7,c:0xffe1a0});
    beamEntries.push({x:dir*i*2,y:0,z: w,sx:1.6,sy:0.4,sz:0.6,c:0xffe1a0});
    beamEntries.push({x:dir*i*2,y:0,z:-w,sx:1.6,sy:0.4,sz:0.6,c:0xffe1a0});
  }
  const beamInst=dyn(beamEntries,beamMat,beamGroup,'Lighthouse beam','Two beams sweep the harbour night.',{cast:false,receive:false});

  /* ============ CRANE + HOIST ============ */
  const craneVB=new VB();
  craneVB.add(-9,2,-3,P.post,0.6,6,0.6); craneVB.add(-9,2,1,P.post,0.6,6,0.6);
  craneVB.add(-6,8,-1,P.iron,6,0.5,0.7); craneVB.add(-11,8,-1,P.iron,0.6,0.6,0.6);
  craneVB.add(-11,8.4,-1,P.crate,0.9,0.9,0.9);
  for(let i=0;i<7;i++) craneVB.add(-4,8-i*0.45,-1,P.rope,0.22,0.22,0.22);
  craneVB.flush(world,'Cargo crane','Treadless crane working the pier.');
  const hoistVB=new VB(); hoistVB.add(-4,4.9,-1,P.crate,0.9,0.9,0.9); hoistVB.add(-4,5.6,-1,P.crateLid,0.7,0.4,0.7);
  const hoistInst=dyn([{x:-4,y:4.9,z:-1,sx:0.9,sy:0.9,sz:0.9,c:P.crate},
                       {x:-4,y:5.6,z:-1,sx:0.7,sy:0.4,sz:0.7,c:P.crateLid}],
    new THREE.MeshLambertMaterial({color:0xffffff}),world,'Cargo hoist','A crate swings up the hoist rope.',{cast:true,receive:false});

  /* cargo stacks, barrels, sacks */
  { const vb=new VB();
    for(let x=-33;x<=-29;x+=2)for(let z=-11;z<=-8;z+=2){
      const n=1+Math.round(hash3(x,0,z)*1.5);
      for(let k=0;k<n;k++) vb.add(x,2.95+k*0.95,z,P.crate,0.9,0.9,0.9);
      vb.add(x,2.95+n*0.95+0.2,z,P.crateLid,0.6,0.4,0.6);}
    vb.add(-15,2.9,4,P.barrel,0.8,0.8,0.8); vb.add(-14,2.9,5,P.barrel,0.8,0.8,0.8); vb.add(-13,2.5,5,P.sack,0.7,0.7,0.7);
    coil(vb,-17,2.4,6,0.55);
    vb.flush(world,'Cargo crates & barrels','Goods waiting to go aboard.');
  }

  /* trees */
  { const vb=new VB();
    for(const tx of [-38,-37,-40]){ const tz=(tx===-38?-22:(tx===-37?20:4));
      for(let y=2.6;y<=4.2;y+=0.8) vb.add(tx,y,tz,P.trunk,0.7,0.8,0.7);
      for(let i=0;i<9;i++){const a=i*0.7;
        vb.add(tx+Math.cos(a)*0.9,4.6+((i%3)*0.35),tz+Math.sin(a)*0.9,(i%3)?P.leaf:P.leafD,0.9,0.9,0.9);}
    }
    vb.flush(world,'Trees','Little street trees behind the quay.');
  }

  /* cart + horse */
  { const vb=new VB();
    vb.add(-18.5,3.4,0,P.plank,3.6,0.5,1.0);
    vb.add(-18.5,4.1,0,P.crate,0.9,0.9,0.9);
    vb.add(-16.2,3.2,-0.8,P.plank,1.8,0.2,0.4); vb.add(-16.2,3.2,0.8,P.plank,1.8,0.2,0.4);
    vb.add(-13,3.45,0,P.horse,1.6,0.9,0.7);
    vb.add(-13,2.85,-0.3,P.horse,0.35,0.7,0.35); vb.add(-13,2.85,0.3,P.horse,0.35,0.7,0.35);
    vb.add(-12,2.85,-0.3,P.horse,0.35,0.7,0.35); vb.add(-12,2.85,0.3,P.horse,0.35,0.7,0.35);
    vb.add(-11.3,3.9,0,P.horse,0.5,0.5,0.5); vb.add(-11.1,4.2,0,P.horse,0.25,0.3,0.25);
    vb.add(-12,3.85,0.35,P.mane,0.3,0.35,0.3); vb.add(-14.2,3.3,0,P.mane,0.4,0.4,0.4);
    vb.flush(world,'Cart & horse','Dray waiting for a load.');
  }
  const wheelEntries=[];
  for(const wz of [-1,1]) for(let i=0;i<8;i++){ const a=i*Math.PI/4;
    wheelEntries.push({cx:-18.3,cy:3.2,cz:wz,dx:Math.cos(a)*0.7,dy:Math.sin(a)*0.7,sx:0.45,sy:0.45,sz:0.45,c:P.woodD});}
  const wheelInst=dyn(wheelEntries,new THREE.MeshLambertMaterial({color:0xffffff}),world,'Cart wheels','They idle-turn with the breeze.',{cast:true,receive:false});

  /* ============ ROWBOAT ============ */
  const boatGroup=new THREE.Group(); boatGroup.position.set(-4,0,4); scene.add(boatGroup);
  { const vb=new VB();
    for(let x=-2;x<=2;x++)for(let z=-1;z<=1;z++)for(let y=0;y<=1;y++) vb.add(x,y,z,P.post,0.8,0.8,0.8);
    for(let x=-2;x<=2;x+=1) vb.add(x,2,0,P.plank,0.9,0.4,0.6);
    person(vb,0,0,1.45,'#5a7f5a','#39424f',P.skin,P.hat,1);
    vb.flush(boatGroup,'Rowboat','The ship’s boat pulled alongside.');
  }
  const oarEntries=[{x:0.4,y:1.2,z:-1,sx:1.6,sy:0.12,sz:0.5,c:P.plank},{x:0.4,y:1.2,z:1,sx:1.6,sy:0.12,sz:0.5,c:P.plank}];
  const oarInst=dyn(oarEntries,new THREE.MeshLambertMaterial({color:0xffffff}),world,'Oars','The boatman pulls toward the ship.',{cast:true,receive:false});

  /* ============ BUOY + CABLE ============ */
  const buoyGroup=new THREE.Group(); buoyGroup.position.set(30,1,13); scene.add(buoyGroup);
  { const vb=new VB();
    vb.add(0,0,0,P.hullRed,0.7,0.7,0.7); vb.add(0,1,0,'#eaf0fb',0.7,0.7,0.7); vb.add(0,2,0,P.hullRed,0.7,0.7,0.7);
    vb.add(0,2.6,0,'#eaf0fb',0.5,0.5,0.5); vb.add(0,3.1,0,P.gold,0.35,0.3,0.35);
    vb.flush(buoyGroup,'Anchor buoy','Red buoy riding off the barque’s bow.');
  }
  { const vb=new VB(); ropeLine(vb,[27,6,8],[29,1.4,12],14,1.6);
    vb.flush(world,'Anchor cable','Hawser from the bow to the buoy.',{cast:true,receive:false}); }

  /* ============ THE SHIP ============ */
  const ship=new THREE.Group(); ship.position.set(14,0,8); scene.add(ship);
  const shipVB=new VB();
  function halfAt(x){ if(x>=12)return 1; if(x<=-13)return 3;
    return Math.max(2,Math.round(4.4-(Math.abs(x)/13)*3.2)+(x===0?1:0)); }
  const cabinSkip=new Set();
  const cabinWin=[[ -12,8,2],[-11,8,2],[-12,8,-2],[-11,8,-2]];
  cabinWin.forEach(w=>cabinSkip.add(w[0]+'|'+w[1]+'|'+w[2]));
  for(let x=-13;x<=13;x++){ const hw=halfAt(x);
    for(let z=-hw;z<=hw;z++) for(let y=-1;y<=6;y++){
      const c=(y<=0)?P.hullRed:(y===3?P.stripe:P.hullB);
      shipVB.add(x,y,z,c);}
    for(let z=-hw+1;z<=hw-1;z++) if(hw>1) shipVB.add(x,5,z,((x+z)%2)?P.deck:P.deckB);
    shipVB.add(x,6,-hw,P.hullB,1,1,0.8); shipVB.add(x,6,hw,P.hullB,1,1,0.8);
    if(x===13)shipVB.add(13,6,0,P.hullB,0.8,1,0.8);
    if(x<=-12)for(let z=-3;z<=3;z++)shipVB.add(x,6,z,P.hullB,0.8,1,0.8);
    if(hw>1 && y_ok()===true){}
  }
  function y_ok(){return false;}
  function buildHull(){
    for(let x=-8;x<=9;x+=2){
      shipVB.add(x,4,-halfAt(x)-0.05,P.ironD,0.85,0.85,0.85);
      shipVB.add(x,4, halfAt(x)+0.05,P.ironD,0.85,0.85,0.85);}
    shipVB.add(13,6.2,0,P.gold,0.7,0.6,0.7);
    for(let x=14;x<=17;x+=0.9) shipVB.add(x,6,0,P.mast,0.85,0.4,0.4);
    shipVB.add(17,6.3,0,P.gold,0.4,0.4,0.4);
    /* quarterdeck + cabin */
    for(let x=-13;x<=-8;x++)for(let z=-2;z<=2;z++) shipVB.add(x,6,z,P.deck);
    for(let z=-3;z<=3;z+=6) for(let x=-13;x<=-8;x++) shipVB.add(x,7,z,P.door,0.6,0.6,0.5);
    shipVB.add(-13,7,-1,P.door,0.6,0.6,0.5); shipVB.add(-13,7,1,P.door,0.6,0.6,0.5);
    for(let x=-13;x<=-10;x++)for(let z=-2;z<=2;z++)for(let y=7;y<=8;y++){
      if(cabinSkip.has(x+'|'+y+'|'+z))continue; shipVB.add(x,y,z,P.plaster);}
    cabinWin.forEach(w=>{shipLitVB.add(w[0],w[1],w[2],P.lit,0.8,1.1,0.4);});
    const cbBase=9,cbMid=Math.floor((5-1)/2);
    for(let z=-2;z<=2;z++){const step=1-Math.abs(z-cbMid); shipVB.add(-11.5,cbBase+step,z,P.slate,4,0.6,0.9);}
    /* bow rails */
    shipVB.add(12,7,1,P.door,0.6,0.6,0.5); shipVB.add(12,7,-1,P.door,0.6,0.6,0.5);
    /* masts */
    for(let y=6;y<=20;y+=0.6) shipVB.add(2,y,0,P.mast,0.6,0.6,0.6);
    for(let y=6;y<=18;y+=0.6) shipVB.add(8,y,0,P.mast,0.6,0.6,0.6);
    for(let y=6;y<=16;y+=0.6) shipVB.add(-3,y,0,P.mast,0.6,0.6,0.6);
    shipVB.add(2,21,0,P.mast,0.5,1,0.5); shipVB.add(8,19,0,P.mast,0.5,1,0.5); shipVB.add(-3,18,0,P.mast,0.5,1,0.5);
    shipVB.add(2,15,0,P.mast,1.8,0.4,0.4); shipVB.add(8,14,0,P.mast,1.6,0.4,0.4); shipVB.add(-3,12,0,P.mast,1.4,0.4,0.4);
    /* yards */
    shipVB.add(2,12,0,P.mast,13,0.5,0.6); shipVB.add(2,16,0,P.mast,11,0.5,0.6);
    shipVB.add(8,12,0,P.mast,11,0.5,0.6); shipVB.add(8,16,0,P.mast,7,0.5,0.6);
    shipVB.add(-3,12,0,P.mast,9,0.5,0.6); shipVB.add(-3,15,0,P.mast,7,0.5,0.6);
    /* cargo on deck */
    shipVB.add(-6,5.95,2,P.crate,0.9,0.9,0.9); shipVB.add(-7,5.95,0,P.crate,0.9,0.9,0.9);
    shipVB.add(-6,6.85,2,P.crateLid,0.6,0.4,0.6); shipVB.add(-4,5.95,-2,P.barrel,0.8,0.8,0.8);
    shipVB.add(0,5.95,-1,P.sack,0.7,0.7,0.7);
    /* crew */
    person(shipVB,-11,0,6.55,'#2f4f7a','#39424f',P.skin,P.hat,1);
    person(shipVB,-12,2,6.55,'#a3544e','#2b333d',P.skin,P.hat,1);
    person(shipVB,8,2,5.55,'#3f5e86','#39424f',P.skin,P.hat,1);
    person(shipVB,0,-2,5.55,'#8a4c53','#39424f',P.skin,P.hat,1);
    person(shipVB,5,0,12.35,'#3f5e86','#39424f',P.skin,P.hat,0.66);
    person(shipVB,10,0,12.35,'#5a7f5a','#39424f',P.skin,P.hat,0.66);
    /* chain + anchor */
    for(let y=6;y>=0;y-=0.45) shipVB.add(13,y,4,P.ironD,0.3,0.3,0.3);
    shipVB.add(13,-1,4,P.ironD,0.8,0.8,0.8); shipVB.add(13.4,-1,4,P.ironD,0.5,0.5,0.5);
    /* stern lantern */
    for(let y=7;y<=8;y++) shipVB.add(-12,y,2,P.iron,0.4,0.4,0.4);
    shipLitVB.add(-12,8.8,2,P.lit,0.7,0.7,0.7);
  }

  const shipLitVB=new VB();
  const shipFlameEntries=[{x:-12,y:9.05,z:2,sx:0.45,sy:0.55,sz:0.45,c:P.flameO}];
  buildHull();
  shipVB.flush(ship,'Barque “Meridian”','Trading barque calling at the quay: crates aboard, cable to her buoy.',{cast:true,receive:true});
  const shipLitInst=shipLitVB.flush(ship,'Cabin & lantern lights','They glow when the sun sinks.',{cast:false,receive:false})||null;
  /* flush() returns undefined; grab last mesh differently */
  function litify(mesh){ mesh.userData.lit=true; }

  /* rigging */
  const rigVB=new VB();
  ropeLine(rigVB,[ -4,12,0],[2,5, 4],14,1.6); ropeLine(rigVB,[ 8,12,0],[2,5,-4],14,1.6);
  ropeLine(rigVB,[ 3,12,0],[8,5, 3],13,1.5); ropeLine(rigVB,[13,12,0],[8,5,-3],13,1.5);
  ropeLine(rigVB,[ -7,12,0],[-3,5, 4],13,1.4); ropeLine(rigVB,[ 1,12,0],[-3,5,-4],13,1.4);
  ropeLine(rigVB,[17,6,0],[8,14,0],16,0.9); ropeLine(rigVB,[8,18,0],[13,6,0],12,0.6);
  ropeLine(rigVB,[2,20,0],[8,12,0],14,0.8); ropeLine(rigVB,[2,20,0],[-9,8,0],14,0.8);
  ropeLine(rigVB,[-3,16,0],[-9,7,0],12,0.5);
  ropeLine(rigVB,[2,12,0],[2,5.6,0],12,0.25); ropeLine(rigVB,[8,12,0],[8,5.6,0],12,0.25);
  rigVB.flush(ship,'Rigging','Shrouds, stays and halyards.',{cast:true,receive:false});

  /* sails (animated) */
  const sailEntries=[];
  function addSail(m,half,y0,y1){ for(let y=y0;y<=y1;y++)for(let x=m-half;x<=m+half;x++)
    sailEntries.push({x,y,z:0,belly:1-Math.abs(x-m)/half,ph:(x-m)*0.35+y*0.5,c:P.sail}); }
  addSail(2,6,8,11); addSail(2,5,13,15);
  addSail(8,5,8,11); addSail(8,3,13,15);
  addSail(-3,4,8,11); addSail(-3,3,12,14);
  [[13,11],[12,11],[12,10],[11,10],[11,9],[12,9],[13,8],[12,8]].forEach(p=>
    sailEntries.push({x:p[0],y:p[1],z:0,belly:0.35,ph:p[0]*0.4,c:P.sail}));
  [[-6,9],[-5,9],[-4,9],[-3,9],[-2,9],[-5,10],[-4,10],[-3,10]].forEach(p=>
    sailEntries.push({x:p[0],y:p[1],z:0.6,belly:0.5,ph:p[0]*0.4,c:P.sail}));
  sailEntries.forEach(e=>{const j=jit(P.sail,e.x,e.y,0,0.05);e.c='#'+j.getHexString();});
  const sailMat=new THREE.MeshLambertMaterial({color:0xffffff});
  const sailInst=dyn(sailEntries.map(e=>({...e,sx:1,sy:0.9,sz:0.6})),sailMat,ship,'Sails','Courses and topsails, full and bellied.',{cast:true,receive:false});

  /* flags (animated) */
  const flagEntries=[];
  for(let y=16;y<=18;y++)for(let x=-9;x<=-3;x++){
    let c;
    if(y===16)c='#eaf0fb';
    else if(x<=-6&&y>=17)c='#2b4f88';
    else if(x===-7&&y===18)c=P.gold;
    else c='#c93b34';
    flagEntries.push({x,y,z:0,sx:1,sy:0.6,sz:0.35,c,ph:x*0.5+y*0.7});}
  for(let y=7;y<=8;y++)for(let x=17;x<=20;x++)
    flagEntries.push({x,y,z:0,sx:0.6,sy:0.5,sz:0.3,c:((x+y)%2)?'#c93b34':'#2b4f88',ph:x*0.6});
  [[3,21],[4,21],[5,20]].forEach(p=>flagEntries.push({x:p[0],y:p[1],z:0,sx:0.7,sy:0.45,sz:0.3,c:P.gold,ph:p[0]*0.6}));
  const flagMat=new THREE.MeshLambertMaterial({color:0xffffff});
  const flagInst=dyn(flagEntries,flagMat,ship,'Flags','Ensign at mizzen, jack at the bowsprit.',{cast:false,receive:false});

  /* ship flames inst */
  const shipFlameMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.95,fog:false});
  const shipFlameInst=dyn(shipFlameEntries.map(e=>({...e})),shipFlameMat,ship,null,null,{cast:false,receive:false});

  /* ============ SEA ============ */
  const seaX0=-13,seaX1=35,seaZ0=-28,seaZ1=24;
  const seaEntries=[];
  for(let x=seaX0;x<=seaX1;x++)for(let z=seaZ0;z<=seaZ1;z++){
    const c=(x<5)?P.seaS:(x<22?P.seaM:P.seaD);
    seaEntries.push({x,z,ph:(x*0.55+z*0.4),c});}
  const seaMat=new THREE.MeshLambertMaterial({color:0xffffff,transparent:true,opacity:0.78,depthWrite:false});
  const seaInst=dyn(seaEntries.map(e=>({...e,sx:1,sy:1,sz:1})),seaMat,world,'Sea','A fresh breeze off the bar’s mouth.',{cast:false,receive:false});

  function wave(x,z,t){
    return 0.3*Math.sin(x*0.30+t*1.05)+0.24*Math.sin(z*0.24+t*0.82)
      +0.12*Math.sin((x*0.7+z*1.1)+t*1.9)+0.16;
  }
  /* surf at the sea wall */
  const foamEntries=[];
  for(let z=seaZ0;z<=seaZ1;z+=2) foamEntries.push({x:-13,z,ph:z*0.5,c:P.foam});
  for(let z=-27;z<=-21;z+=2) foamEntries.push({x:-13,z:z+0.0,ph:z,c:P.foam});
  const foamMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.85});
  const foamInst=dyn(foamEntries.map(e=>({...e,sx:0.8,sy:0.3,sz:0.8})),foamMat,world,'Surf','White water breaks on the wall.',{cast:false,receive:false});

  /* stars */
  const starEntries=[];
  for(let i=0;i<240;i++){ const x=(Math.random()*180-90), z=(Math.random()*140-70), y=42+Math.random()*28;
    const b=0.5+Math.random()*0.5; const c=new THREE.Color(P.star).multiplyScalar(b);
    starEntries.push({x,y,z,sx:0.35,sy:0.35,sz:0.35,c:'#'+c.getHexString()});}
  const starMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,fog:false});
  const starInst=dyn(starEntries,starMat,world,'Stars','They come out when the sun goes down.',{cast:false,receive:false});

  /* sun / moon */
  const sunGroup=new THREE.Group(); scene.add(sunGroup);
  { const vb=new VB();
    vb.add(0,0,0,P.sunC,3,3,3);
    for(let i=0;i<4;i++) vb.add((i%2?2:-2),0,(i<2?0:(i===2?2:-2)),P.sunE,1.7,1.7,1.7);
    vb.add(0,0,2,P.sunE,1.5,1.5,1.5); vb.add(2,0,2,P.sunE,1.3,1.3,1.3);
    vb.flush(sunGroup,'Sun','Low in the evening sky.',{cast:false,receive:false});
  }
  const moonGroup=new THREE.Group(); moonGroup.position.set(-34,52,24); scene.add(moonGroup);
  { const vb=new VB();
    vb.add(0,0,0,P.moon,2,2,2); vb.add(-0.8,0.6,0.5,P.moonD,0.7,0.7,0.7); vb.add(0.6,-0.5,-0.4,P.moonD,0.5,0.5,0.5);
    vb.flush(moonGroup,'Moon','Pale above the beacon.',{cast:false,receive:false});
  }

  /* clouds */
  const cloudEntries=[];
  for(let cl=0;cl<6;cl++){
    const bx=Math.random()*150-75, bz=Math.random()*120-60, by=24+Math.random()*14;
    const spd=0.45+Math.random()*0.9;
    for(let i=0;i<10;i++){
      const dx=(Math.random()*4-2), dy=(Math.random()<0.4?-0.8:0.4), dz=(Math.random()*3-1.5);
      const sx=1+Math.random()*2.2, sy=0.9+Math.random()*1.2, sz=1+Math.random()*2;
      const col=(dy<0)?P.cloudS:P.cloud;
      cloudEntries.push({bx,bz,by,dx,dy,dz,sx,sy,sz,c:col,ph:cl*1.7+i*0.35,spd});
    }
  }
  const cloudMat=new THREE.MeshLambertMaterial({color:0xffffff});
  const cloudInst=dyn(cloudEntries,cloudMat,world,'Clouds','Puffs drifting over the bay.',{cast:false,receive:false});

  /* smoke */
  const smokeEntries=[]; if(smokeOrigin) for(let i=0;i<7;i++) smokeEntries.push({life:i*0.14,hx:hash3(i,3,1)});
  const smokeMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.4});
  const smokeInst=dyn(smokeEntries.map(e=>({...e,c:P.smoke})),smokeMat,world,'Chimney smoke','The customs house brews its kettle.',{cast:false,receive:false});

  /* walking dockworkers */
  const parts=[
    {dx:-0.22,dy:0.45,dz:0,sx:0.5,sy:0.9,sz:0.45,role:'leg'},
    {dx: 0.22,dy:0.45,dz:0,sx:0.5,sy:0.9,sz:0.45,role:'leg'},
    {dx:0,dy:1.12,dz:0,sx:0.7,sy:0.75,sz:0.5,role:'torso'},
    {dx:-0.55,dy:1.05,dz:0,sx:0.3,sy:0.6,sz:0.3,role:'arm'},
    {dx: 0.55,dy:1.05,dz:0,sx:0.3,sy:0.6,sz:0.3,role:'arm'},
    {dx:0,dy:1.62,dz:0,sx:0.5,sy:0.5,sz:0.5,role:'head'},
    {dx:0,dy:2.0,dz:0,sx:0.55,sy:0.35,sz:0.55,role:'hat'}];
  const walkers=[{x:-13,z:-2,dir:1,col:['#3f5e86','#39424f','#2c3742']},
                 {x:3,z:0,dir:-1,col:['#a3544e','#2b333d','#5f4526']}];
  const walkerEntries=[];
  walkers.forEach(p=>parts.forEach(pt=>{
    walkerEntries.push({p,pt,c:(pt.role==='torso')?p.col[0]:(pt.role==='leg')?p.col[1]:(pt.role==='hat')?p.col[2]:P.skin});}));
  const walkerInst=dyn(walkerEntries,new THREE.MeshLambertMaterial({color:0xffffff}),world,'Dockworkers','Porters pacing the pier.',{cast:true,receive:false});

  /* static quay people */
  { const vb=new VB();
    person(vb,-29,1,2.5,'#8a4c53','#39424f',P.skin,P.hat,1);
    person(vb,-31,1,2.5,'#3f5e86','#39424f',P.skin,P.hat,1);
    person(vb,-11,1,2.5,'#5a7f5a','#39424f',P.skin,P.hat,1);
    person(vb,-12,-2,2.5,'#8a4c53','#39424f',P.skin,P.hat,1);
    person(vb,-15,-14,2.5,'#2f5f8f','#39424f',P.skin,P.hat,1);
    person(vb,-28,19,2.5,'#c93b34','#39424f',P.skin,P.hat,0.8);
    vb.flush(world,'Dockworkers & townsfolk','Stevedores, a fisherman, a child.');
  }

  /* gulls */
  const gullParts=[
    {dx:0,dy:0,dz:0,sx:0.7,sy:0.7,sz:0.7,c:P.birdW},
    {dx:0.55,dy:0.1,dz:0,sx:0.5,sy:0.5,sz:0.5,c:P.birdW},
    {dx:0.8,dy:0.05,dz:0,sx:0.3,sy:0.25,sz:0.3,c:P.beak},
    {dx:-0.7,dy:-0.1,dz:0,sx:0.4,sy:0.4,sz:0.3,c:P.birdD}];
  for(const s of [-1,1]) gullParts.push({dx:0,dy:0.05,dz:1.0*s,sx:0.9,sy:0.5,sz:0.5,c:(s<0?P.birdD:P.birdW)});
  const gulls=[{ph:0,cx:20,cz:10,r:12},{ph:2.1,cx:20,cz:10,r:15},{ph:4.2,cx:-2,cz:4,r:8},{ph:1.4,cx:-2,cz:4,r:11}];
  const gullEntries=[]; gulls.forEach(g=>gullParts.forEach(p=>gullEntries.push({g,p})));
  const gullMat=new THREE.MeshBasicMaterial({color:0xffffff});
  const gullInst=dyn(gullEntries,gullMat,world,'Seagulls','They wheel above the masts.',{cast:false,receive:false});

  /* world flames */
  const flameMat=new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.95,fog:false});
  flameEntries.forEach(e=>e.c=e.c||P.flame);
  const flameInst=dyn(flameEntries.map(e=>({...e})),flameMat,world,'Lantern flames','Small tongues of light.',{cast:false,receive:false});

  /* mark lit meshes for flash restore */
  pickMeshes.forEach(m=>{ if(m.userData.label==='Windows & lanterns'||m.userData.label==='Cabin & lantern lights') m.userData.lit=true; });

  /* ================= SKY ================= */
  let dayT=0.58, flameAmp=0, beamAmp=0, litOn=false, elev=1;
  const cNight=new THREE.Color(0x070d1c), cDay=new THREE.Color(0x9fd3ee),
        cWarm=new THREE.Color(0xff9a5c), cHemiSkyD=new THREE.Color(0xbfe4ff), cHemiSkyN=new THREE.Color(0x121b32),
        cHemiGndD=new THREE.Color(0xb7c5d6), cHemiGndN=new THREE.Color(0x0d1222),
        cSeaTint=new THREE.Color(0x2a3f5c), cSunWarm=new THREE.Color(0xffc088), cSunWhite=new THREE.Color(0xfff4ff);

  function updateLit(){
    const mats=[];
    pickMeshes.forEach(m=>{ if(m.userData.lit) mats.push(m.material); });
    for(const mt of mats){
      if(litOn){ mt.color.setHex(0xffd27a); mt.emissive.setHex(0xffb454); mt.emissiveIntensity=0.8; }
      else{ mt.color.setHex(0x4d5a70); mt.emissive.setHex(0x000000); mt.emissiveIntensity=0; }
    }
  }
  function setSky(t){
    dayT=t; elev=Math.sin(Math.PI*t);
    litOn=elev<0.5; flameAmp=elev<0.6?1:0; beamAmp=elev<0.85?1:0;
    const sky=cNight.clone().lerp(cDay,elev);
    const wf=Math.min(0.75,0.45-elev)*Math.min(1,elev/0.25)*0.8;
    sky.lerp(cWarm,Math.max(0,wf));
    scene.background.copy(sky); scene.fog.color.copy(sky);
    sun.intensity=0.28+elev*1.15;
    sun.color.copy(cSunWarm).lerp(cSunWhite,elev);
    const sx=-50+t*100, sy=14+elev*52;
    sun.position.set(sx,sy,30); sun.target.position.set(14,4,8);
    sunGroup.position.set(sx,sy,24); sunGroup.visible=(t>0.05&&t<0.95&&elev>0.05);
    moonGroup.visible=elev<0.52;
    hemi.intensity=0.25+elev*0.5;
    hemi.color.copy(cHemiSkyN).lerp(cHemiSkyD,elev);
    hemi.groundColor.copy(cHemiGndN).lerp(cHemiGndD,elev);
    seaMat.color.copy(new THREE.Color(0xffffff)).lerp(cSeaTint,(1-elev)*0.7);
    starMat.opacity=Math.max(0,Math.min(1,(0.35-elev)/0.35));
    beamMat.opacity=beamAmp*(0.16+0.1*Math.sin(performance.now()/400));
    beamInst.visible=beamAmp>0;
    updateLit();
  }

  /* ================= ANIMATE ================= */
  const clock=new THREE.Clock(); let elapsed=0;
  const state={waves:true,sails:true,gulls:true,auto:false};
  function rotXZ(x,z,a){const c=Math.cos(a),s=Math.sin(a);return[x*c+z*s,-x*s+z*c];}

  function animate(){
    requestAnimationFrame(animate);
    const dt=Math.min(clock.getDelta(),0.05); elapsed+=dt;
    if(state.auto){ dayT=(dayT+dt/45)%1; setSky(dayT); timeEl.value=Math.round(dayT*100); }

    /* water */
    const amp=state.waves?1:0;
    for(let i=0;i<seaEntries.length;i++){
      const e=seaEntries[i];
      const h=(state.waves?wave(e.x,e.z,elapsed):0.12);
      dummy.position.set(e.x,-0.45+h,e.z); dummy.scale.set(1,1,1); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); seaInst.setMatrixAt(i,dummy.matrix);
    }
    seaInst.instanceMatrix.needsUpdate=true;

    /* foam */
    for(let i=0;i<foamEntries.length;i++){
      const e=foamEntries[i], h=(state.waves?wave(e.x,e.z,elapsed):0.12);
      const pulse=0.5+0.5*Math.sin(elapsed*2+e.ph)*amp+ (amp?0:0.6);
      dummy.position.set(e.x,h-0.1,e.z); dummy.scale.set(0.8,pulse*0.32,0.8); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); foamInst.setMatrixAt(i,dummy.matrix);
    }
    foamInst.instanceMatrix.needsUpdate=true;

    /* ship + boat + buoy ride */
    ship.position.y=(state.waves?Math.sin(elapsed*1.05)*0.33:0.05);
    ship.rotation.z=(state.waves?Math.sin(elapsed*0.9+1)*0.05:0);
    boatGroup.position.y=(state.waves?Math.sin(elapsed*1.3)*0.3:0.06);
    boatGroup.rotation.z=(state.waves?Math.sin(elapsed*1.1)*0.05:0);
    buoyGroup.position.y=1+(state.waves?Math.sin(elapsed*1.2)*0.4:0.1);
    buoyGroup.rotation.z=state.waves?Math.sin(elapsed*1.15)*0.09:0;

    /* sails belly */
    const sailAmp=state.sails?1:0.25;
    for(let i=0;i<sailEntries.length;i++){
      const e=sailEntries[i];
      const off=e.belly*(0.3+0.5*Math.sin(elapsed*1.15+e.ph))*sailAmp;
      dummy.position.set(e.x,e.y,(e.z||0)+off+0.12); dummy.scale.set(1,0.9,0.6); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); sailInst.setMatrixAt(i,dummy.matrix);
    }
    sailInst.instanceMatrix.needsUpdate=true;

    /* flags flutter */
    for(let i=0;i<flagEntries.length;i++){
      const e=flagEntries[i];
      const w=0.13*Math.sin(elapsed*3+e.ph);
      const sy=0.6*(0.9+0.25*Math.sin(elapsed*3.4+e.ph));
      dummy.position.set(e.x+w,e.y+0.05*Math.sin(elapsed*2.2+e.ph),e.z);
      dummy.scale.set(e.sx,sy,e.sz); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); flagInst.setMatrixAt(i,dummy.matrix);
    }
    flagInst.instanceMatrix.needsUpdate=true;

    /* oars sweep */
    const bw=boatGroup.position;
    for(let i=0;i<2;i++){
      const sweep=Math.sin(elapsed*2.2+i*Math.PI)*0.7;
      const lift=0.25*Math.sin(elapsed*2.2+i*Math.PI+1.2);
      dummy.position.set(bw.x+0.5,bw.y+1.2+lift,bw.z+(i?1:-1));
      dummy.rotation.set(0,sweep,0); dummy.scale.set(1.6,0.12,0.5); dummy.updateMatrix();
      oarInst.setMatrixAt(i,dummy.matrix);
    }
    oarInst.instanceMatrix.needsUpdate=true;

    /* wheels */
    const ang=elapsed*1.2;
    for(let i=0;i<wheelEntries.length;i++){
      const e=wheelEntries[i];
      const dx=e.dx*Math.cos(ang)-e.dy*Math.sin(ang), dy=e.dx*Math.sin(ang)+e.dy*Math.cos(ang);
      dummy.position.set(e.cx+dx,e.cy+dy,e.cz); dummy.scale.set(e.sx,e.sy,e.sz); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); wheelInst.setMatrixAt(i,dummy.matrix);
    }
    wheelInst.instanceMatrix.needsUpdate=true;

    /* hoist crate */
    const hy=4.5+Math.sin(elapsed*0.7)*1.1;
    for(let i=0;i<2;i++){
      const e=hoistEntries0[i];
      dummy.position.set(e.x+Math.sin(elapsed*1.1)*0.12,hy+e.dy,e.z);
      dummy.scale.set(e.sx,e.sy,e.sz); dummy.rotation.set(0,0,0); dummy.updateMatrix();
      hoistInst.setMatrixAt(i,dummy.matrix);
    }
    hoistInst.instanceMatrix.needsUpdate=true;

    /* walkers */
    for(let pi=0;pi<walkers.length;pi++){
      const p=walkers[pi];
      p.x+=p.dir*0.9*dt;
      if(p.x>3||p.x<-13){p.dir=-p.dir;}
      const yaw=p.dir>0?0:Math.PI;
      const bob=Math.sin(elapsed*4+p.x*0.5)*0.06;
      const swing=Math.sin(elapsed*4.5+p.x*0.6);
      for(let q=0;q<parts.length;q++){
        const pt=parts[q], idx=pi*parts.length+q;
        let dz=0;
        if(pt.role==='leg') dz=swing*0.28*(pt.dx>0?-1:1);
        if(pt.role==='arm') dz=swing*0.22*(pt.dx>0?1:-1);
        const r=rotXZ(pt.dx,pt.dz+dz,yaw);
        dummy.position.set(p.x+r[0],2.5+pt.dy+bob,p.z+r[1]);
        dummy.scale.set(pt.sx,pt.sy,pt.sz); dummy.rotation.set(0,yaw,0);
        dummy.updateMatrix(); walkerInst.setMatrixAt(idx,dummy.matrix);
      }
    }
    walkerInst.instanceMatrix.needsUpdate=true;

    /* gulls */
    if(state.gulls){
      for(let bi=0;bi<gulls.length;bi++){
        const g=gulls[bi];
        const a=elapsed*0.22+g.ph;
        const cx=g.cx+Math.cos(a)*g.r, cz=g.cz+Math.sin(a)*g.r, cy=12+Math.sin(elapsed*0.9+g.ph)*2;
        const tx=-Math.sin(a), tz=Math.cos(a);
        const yaw=Math.atan2(-tz,tx);
        const flap=Math.sin(elapsed*3.2+g.ph)*(Math.sin(elapsed*0.3+g.ph)>0.2?0.15:0.35);
        for(let q=0;q<gullParts.length;q++){
          const pt=gullParts[q], idx=bi*gullParts.length+q;
          let dy=pt.dy;
          if(pt.dz!==0){ dy=pt.dy+flap*(pt.dz>0?1:-1); }
          const r=rotXZ(pt.dx,pt.dz,yaw);
          dummy.position.set(cx+r[0],cy+dy,cz+r[1]);
          dummy.scale.set(pt.sx,pt.sy,pt.sz); dummy.rotation.set(0,yaw,0);
          dummy.updateMatrix(); gullInst.setMatrixAt(idx,dummy.matrix);
        }
      }
    }
    gullInst.visible=state.gulls;

    /* clouds */
    for(let i=0;i<cloudEntries.length;i++){
      const e=cloudEntries[i];
      const x=(((e.bx+elapsed*e.spd)+85)%170)-85;
      dummy.position.set(x+e.dx,e.by+e.dy+Math.sin(elapsed*0.6+e.ph)*0.6,e.bz+e.dz);
      dummy.scale.set(e.sx,e.sy,e.sz); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); cloudInst.setMatrixAt(i,dummy.matrix);
    }
    cloudInst.instanceMatrix.needsUpdate=true;

    /* smoke */
    if(smokeOrigin){
      const sky=scene.background;
      for(let i=0;i<smokeEntries.length;i++){
        const e=smokeEntries[i]; e.life+=dt*0.22; if(e.life>1)e.life=0;
        dummy.position.set(smokeOrigin.x+e.hx*1.2+Math.sin(elapsed*0.8+e.hx*7)*0.5,
          smokeOrigin.y+e.life*3.4+0.2, smokeOrigin.z+e.hx*0.8);
        const s=0.35+e.life*1.1; dummy.scale.set(s,s,s); dummy.rotation.set(0,elapsed*0.3+i,0);
        dummy.updateMatrix(); smokeInst.setMatrixAt(i,dummy.matrix);
        const col=new THREE.Color(P.smoke).lerp(sky,e.life*0.75);
        smokeInst.setColorAt(i,col);
      }
      smokeInst.instanceMatrix.needsUpdate=true;
      if(smokeInst.instanceColor)smokeInst.instanceColor.needsUpdate=true;
    }

    /* flames flicker */
    for(let i=0;i<flameEntries.length;i++){
      const e=flameEntries[i];
      const f=flameAmp*(0.65+0.35*Math.sin(elapsed*8+i*2.7));
      dummy.position.set(e.x,e.y+0.06*Math.sin(elapsed*7+i),e.z);
      dummy.scale.set((e.sx||0.5)*f,(e.sy||0.5)*f,(e.sz||0.5)*f); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); flameInst.setMatrixAt(i,dummy.matrix);
    }
    flameInst.instanceMatrix.needsUpdate=true;
    for(let i=0;i<shipFlameEntries.length;i++){
      const e=shipFlameEntries[i];
      const f=flameAmp*(0.65+0.35*Math.sin(elapsed*8+i*3));
      dummy.position.set(e.x,e.y+0.05*Math.sin(elapsed*7),e.z);
      dummy.scale.set(e.sx*f,e.sy*f,e.sz*f); dummy.rotation.set(0,0,0);
      dummy.updateMatrix(); shipFlameInst.setMatrixAt(i,dummy.matrix);
    }
    shipFlameInst.instanceMatrix.needsUpdate=true;

    /* beam sweep */
    beamGroup.rotation.y+=dt*0.5;
    beamMat.opacity=beamAmp*(0.16+0.09*Math.sin(elapsed*2.4));

    /* flashes */
    for(let i=flashTimers.length-1;i>=0;i--){
      if(elapsed>flashTimers[i].until){
        const m=flashTimers[i].mesh;
        if(m.userData.lit) updateLit(); else m.material.emissive.setHex(0x000000);
        flashTimers.splice(i,1);
      }
    }

    /* camera tween */
    if(tween){
      tween.t+=dt/tween.dur;
      const f=tween.t<0.5?4*tween.t*tween.t*tween.t:1-Math.pow(-2*tween.t+2,3)/2;
      camera.position.lerpVectors(tween.fp,tween.tp,f);
      controls.target.lerpVectors(tween.ft,tween.tt,f);
      if(tween.t>=1) tween=null;
    }

    controls.update();
    renderer.render(scene,camera);
  }

  /* hoist reference entries (kept for animate) */
  const hoistEntries0=[{x:-4,dy:0,sx:0.9,sy:0.9,sz:0.9},{x:-4,dy:0.7,sx:0.7,sy:0.4,sz:0.7}];

  /* ================= UI ================= */
  const timeEl=document.getElementById('time');
  const toast=document.getElementById('toast');
  const cbWaves=document.getElementById('cbWaves'), cbSails=document.getElementById('cbSails'), cbGulls=document.getElementById('cbGulls');
  const autoBtn=document.getElementById('auto'), resetBtn=document.getElementById('reset');
  const views={
    harbor:{pos:[52,30,46],tgt:[12,9,8]},
    ship:  {pos:[34,22,20],tgt:[20,10,8]},
    light: {pos:[-30,20,-34],tgt:[-16,12,-24]},
    town:  {pos:[-40,16,26],tgt:[-28,5,10]},
    aerial:{pos:[18,64,50],tgt:[10,3,-2]},
  };
  let tween=null;
  function setView(n){const v=views[n];tween={t:0,dur:0.95,
    fp:camera.position.clone(),ft:controls.target.clone(),
    tp:new THREE.Vector3(...v.pos),tt:new THREE.Vector3(...v.tgt)};}

  document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>setView(b.dataset.view)));
  resetBtn.addEventListener('click',()=>setView('harbor'));
  autoBtn.addEventListener('click',()=>{state.auto=!state.auto;autoBtn.textContent='Auto time: '+(state.auto?'on':'off');});
  timeEl.addEventListener('input',e=>{setSky(+e.target.value/100);});
  cbWaves.addEventListener('change',e=>state.waves=e.target.checked);
  cbSails.addEventListener('change',e=>state.sails=e.target.checked);
  cbGulls.addEventListener('change',e=>state.gulls=e.target.checked);

  /* click-to-inspect */
  const ray=new THREE.Raycaster();
  let downX=0,downY=0;
  addEventListener('pointerdown',e=>{downX=e.clientX;downY=e.clientY;});
  addEventListener('pointerup',e=>{
    if(Math.hypot(e.clientX-downX,e.clientY-downY)>6||e.button!==0) return;
    const nx=(e.clientX/innerWidth)*2-1, ny=-(e.clientY/innerHeight)*2+1;
    ray.setFromCamera({x:nx,y:ny},camera);
    const hits=ray.intersectObjects(pickMeshes,false);
    if(hits.length){
      const m=hits[0].object;
      toast.innerHTML='<b>'+m.userData.label+'</b><br><span>'+(m.userData.blurb||'')+'</span>';
      toast.classList.add('show'); clearTimeout(toast._t);
      toast._t=setTimeout(()=>toast.classList.remove('show'),2600);
      if(!m.userData.lit){ m.material.emissive.setHex(0xff8a44); flashTimers.push({mesh:m,until:elapsed+0.4}); }
    }
  });
  addEventListener('resize',()=>{
    camera.aspect=innerWidth/innerHeight; camera.updateProjectionMatrix();
    renderer.setSize(innerWidth,innerHeight);
  });

  setSky(0.58);
  animate();
 }catch(e){
  errEl.textContent='Could not load three.js from the CDN — check your internet connection. ('+e.message+')';
 }
}
boot();
</script>
</body>
</html>
```

**What’s in the scene:** a stone quay with cobbles and iron bollards, a timber pier reaching out into the bay, a brick warehouse and customs house (with a working hoist) plus a tavern, lamp posts, trees, a horse‑drawn cart, a rowboat, walking dockworkers, a red‑and‑white lighthouse with twin sweeping beams on a rocky headland, the barque **Meridian** with masts, yards, bellied square sails, rigging, cargo crates and crew, her anchor buoy and cable, animated sea swell with surf at the sea wall, drifting clouds, chimney smoke, circling gulls, and a sun/moon arc with stars. Everything is voxel‑style instanced geometry, so it runs smoothly on the built‑in GPU.