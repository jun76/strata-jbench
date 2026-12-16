Here's a complete single-file voxel scene. Save it as `harbor.html` and open it in Chrome (it loads Three.js from a CDN, so it needs internet the first time). Drag to orbit, scroll/pinch to zoom — the ship rocks, the water swells, clouds drift, and seagulls circle the harbor.

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;
    background:linear-gradient(#7ec3e8 0%,#a8d8ef 45%,#d8eef7 75%,#cfe6ee 100%);}
  canvas{display:block;touch-action:none;}
  #hud{position:fixed;top:12px;left:14px;z-index:2;color:#123;
    font:14px/1.45 "Segoe UI",system-ui,sans-serif;user-select:none;pointer-events:none;
    text-shadow:0 1px 0 rgba(255,255,255,.6);}
  #hud b{font-size:16px}
</style>
</head>
<body>
<div id="hud"><b>⚓ A Sailing Ship Calling at a Harbor</b><br>drag to orbit &nbsp;•&nbsp; scroll / pinch to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
if(!window.THREE){
  document.body.insertAdjacentHTML('beforeend',
   '<p style="font:16px sans-serif;color:#900;padding:2em">Could not load Three.js — check your internet connection and reload.</p>');
}else{ main(); }

function main(){
  const R = Math.random, pick = a => a[(R()*a.length)|0];
  const clamp = (v,a,b)=> v<a?a:(v>b?b:v);

  // ---------- renderer / scene / camera / lights ----------
  const renderer = new THREE.WebGLRenderer({antialias:true, alpha:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog(0xbfe0ee, 70, 170);
  const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);

  scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3f6f8f, 0.85));
  const sun = new THREE.DirectionalLight(0xfff1d6, 1.15);
  sun.position.set(45, 65, 28);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  Object.assign(sun.shadow.camera, {left:-60,right:60,top:60,bottom:-60,near:10,far:200});
  sun.shadow.bias = -0.0005;
  scene.add(sun);

  const box = new THREE.BoxGeometry(1,1,1);

  // ---------- voxel helpers ----------
  const staticVox = [], shipVox = [];
  const vox  = (x,y,z,c)=>staticVox.push({x,y,z,c});
  const svox = (x,y,z,c)=>shipVox.push({x,y,z,c});

  function buildInstanced(raw, dynamic){
    const map = new Map();
    for(const v of raw) map.set(v.x+','+(v.y|0)+','+v.z, v);   // dedupe
    const list = [...map.values()];
    const im = new THREE.InstancedMesh(box, new THREE.MeshLambertMaterial(), list.length);
    const M = new THREE.Matrix4(), C = new THREE.Color();
    for(let i=0;i<list.length;i++){
      const v = list[i];
      M.setPosition(v.x, v.y|0, v.z);
      im.setMatrixAt(i, M);
      im.setColorAt(i, C.set(v.c));
    }
    if(dynamic) im.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    im.castShadow = im.receiveShadow = true;
    return im;
  }

  // ---------- water ----------
  const water = [];
  for(let x=-32;x<=32;x++) for(let z=-32;z<=32;z++){
    let h = 0.545 + (R()-0.5)*0.02, l = 0.42 + R()*0.10;
    if(R()<0.03){ h = 0.52; l = 0.72; }                        // foam flecks
    water.push({x, z, c:'#'+new THREE.Color().setHSL(h,0.62,l).getHexString(), p:R()*6.28});
  }
  const waterMesh = buildInstanced(water.map(w=>({x:w.x,y:0,z:w.z,c:w.c})), true);
  scene.add(waterMesh);

  // ---------- quay / land ----------
  const cobbles = ['#9aa0a8','#a2a8b0','#949aa2','#8f959d','#7d8a6f'];
  for(let x=-32;x<=32;x++) for(let z=-34;z<=-18;z++) for(let y=0;y<=2;y++){
    let c;
    if(y===2) c = R()<0.06 ? '#7d8a6f' : pick(cobbles.slice(0,4));
    else if(z===-18) c = (y===0 && R()<0.5) ? '#4e6b52' : (y===1 ? '#70747b' : '#666a70'); // algae at waterline
    else c = '#5c6066';
    vox(x,y,z,c);
  }

  // ---------- pier ----------
  for(let x=2;x<=5;x++) for(let z=-17;z<=-2;z++) vox(x,2,z, (z%2)?'#8a5a33':'#7a4e2b');
  for(const pz of [-16,-12,-8,-4]) for(const px of [2,5])
    for(let y=0;y<=1;y++) vox(px,y,pz,'#4a2f1a');
  vox(5,3,-4,'#2d2d2d'); vox(2,3,-16,'#2d2d2d');               // bollards
  vox(7,4,-4,'#c9a35e'); vox(6,3,-4,'#c9a35e');                // mooring rope

  // ---------- lighthouse on the pier head ----------
  for(let y=3;y<=12;y++){
    const c = (((y-3)>>1)%2) ? '#e8e4da' : '#c0392b';
    for(const x of [2,3]) for(const z of [-3,-2]) vox(x,y,z,c);
  }
  for(const x of [2,3]) for(const z of [-3,-2]){ vox(x,13,z,'#ffd769'); vox(x,14,z,'#26323a'); }
  const lhLight = new THREE.PointLight('#ffc466', 1.4, 50, 2);
  lhLight.position.set(2.5, 13.5, -2.5); scene.add(lhLight);

  // ---------- warehouses ----------
  function building(x0,x1,z0,z1,h, tones, roofC){
    const cx = Math.round((x0+x1)/2);
    for(let x=x0;x<=x1;x++) for(let z=z0;z<=z1;z++){
      if(!(x===x0||x===x1||z===z0||z===z1)) continue;
      for(let y=3;y<3+h;y++){
        let c = pick(tones);
        if((x===x0||x===x1)&&(z===z0||z===z1)) c = '#5a3a1e';   // corner posts
        else if(z===z1 && Math.abs(x-cx)<=1 && y<=4) c = '#3a2415';            // door
        else if((z===z0||z===z1) && (x===x0+2||x===x1-2) && y===3+h-2) c = '#2e4d68'; // windows
        vox(x,y,z,c);
      }
    }
    let a=x0-1,b=x1+1,e=z0-1,f=z1+1, i;
    for(i=0;i<2;i++){
      for(let x=a;x<=b;x++) for(let z=e;z<=f;z++)
        if(x===a||x===b||z===e||z===f) vox(x,3+h+i,z,roofC);
      a++;b--;e++;f--;
    }
    for(let x=a;x<=b;x++) for(let z=e;z<=f;z++) vox(x,3+h+i,z,roofC);
  }
  building(-24,-14,-30,-24, 5, ['#a5713a','#96662f'], '#8f3b2c');
  building( -6, 2,-29,-23, 4, ['#c9995f','#bd8d55'], '#3d566e');

  // ---------- quay clutter & lamps ----------
  function crate(x,z){
    vox(x,3,z,'#a97c42'); vox(x+1,3,z,'#a97c42');
    vox(x,3,z+1,'#a97c42'); vox(x+1,3,z+1,'#b58850'); vox(x,4,z,'#b58850');
  }
  crate(8,-21); crate(-11,-20);
  vox(1,3,-20,'#6f4a26'); vox(6,3,-20,'#7a5230');
  function lamp(x){
    for(let y=3;y<=6;y++) vox(x,y,-19,'#232e36');
    vox(x,7,-19,'#ffd769');
    const L = new THREE.PointLight('#ffd27a', 0.7, 22, 2);
    L.position.set(x, 7.5, -19); scene.add(L);
  }
  lamp(0); lamp(14);

  // ---------- the sailing ship (local coords, rocks as a group) ----------
  const HULL='#5d3a1f', HULL2='#6f4526', STRIPE='#8f2f24', BOTTOM='#3a2413',
        DECKS=['#b5813f','#a8763a'], MAST='#4a3320';
  const wAt = z => z<=-9 ? 2 : (z>=13 ? 1 : (z>=11 ? 2 : 3));  // half-width by station

  for(let z=-10; z<=14; z++){
    const w = wAt(z);
    if(z>=-9 && z<=13)
      for(let x=11-Math.max(1,w-1); x<=11+Math.max(1,w-1); x++) svox(x,1,z,BOTTOM);
    for(let y=2;y<=4;y++) for(let x=11-w;x<=11+w;x++){
      const edge = Math.abs(x-11)===w;
      svox(x,y,z, edge ? (y===3?STRIPE:(y===2?HULL2:HULL)) : DECKS[z&1]);
    }
    for(let x=11-w;x<=11+w;x++)
      if(Math.abs(x-11)===w || z<=-8 || z>=12) svox(x,5,z,HULL);   // rails / raised decks
  }
  svox(11,5,14,HULL); svox(11,6,14,HULL);                           // bow stem
  svox(11,6,15,'#4a2f1a'); svox(11,7,16,'#4a2f1a'); svox(11,7,17,'#3a2413'); // bowsprit

  for(let z=-10;z<=-8;z++){                                          // stern castle
    const w = wAt(z);
    for(let x=11-w;x<=11+w;x++){
      if(z===-10) svox(x,6,z, (x===10||x===12)?'#ffcf6e':'#33241a');
      else if(z===-8 && Math.abs(x-11)<=1) svox(x,6,z,'#241a10');
      else if(Math.abs(x-11)===w) svox(x,6,z,HULL2);
    }
  }
  for(let x=9;x<=13;x++) for(let z=-10;z<=-8;z++) svox(x,7,z,'#7c4a22');

  function mast(zc, top, nestY){
    for(let y=5;y<=top;y++) svox(11,y,zc,MAST);
    if(nestY){ svox(10,nestY,zc,'#3a2a18'); svox(12,nestY,zc,'#3a2a18');
               svox(11,nestY,zc-1,'#3a2a18'); svox(11,nestY,zc+1,'#3a2a18'); }
  }
  mast(-4,11,0); mast(2,14,12); mast(8,12,0);

  function sail(zc, yTop, yBot, stripe){
    for(let z=zc-3;z<=zc+3;z++) svox(11,yTop,z,MAST);               // yard
    for(let y=yBot;y<=yTop-1;y++){
      const t = (y-yBot)/Math.max(1,(yTop-1-yBot));
      const b = 1 + Math.round(1.8*Math.sin(Math.PI*t));            // wind bulge
      for(let z=zc-2;z<=zc+2;z++){
        let c = R()<0.12 ? '#e7dfcc' : '#f4efe2';
        if(stripe && y===((yBot+yTop-1)>>1)) c = stripe;
        svox(11+b, y, z, c);
      }
    }
  }
  sail(-4,10, 6,null); sail(2,13,6,'#b3382c'); sail(8,11,7,null);

  svox(12,15,2,'#d43a2f'); svox(13,15,2,'#d43a2f'); svox(13,14,2,'#d43a2f'); // pennants
  svox(12,12,-4,'#d43a2f'); svox(12,13,8,'#d43a2f');
  function rig(y1,z1,y2,z2){                                        // stays
    const n = Math.max(4, Math.ceil(Math.hypot(y2-y1,z2-z1)*1.2));
    for(let i=1;i<n;i++){ const t=i/n;
      svox(11, Math.round(y1+(y2-y1)*t), Math.round(z1+(z2-z1)*t), '#2f2f2f'); }
  }
  rig(12,8, 7,17); rig(14,2, 8,-9);
  svox(9,5,-6,'#8a5a2b'); svox(9,6,-6,'#9c6b35');                   // deck cargo
  svox(13,5,4,'#6f4a26'); svox(13,5,5,'#7a4a26');

  const shipGroup = new THREE.Group();
  shipGroup.add(buildInstanced(shipVox));
  shipGroup.position.set(11, 0.15, 0);
  scene.add(shipGroup);

  scene.add(buildInstanced(staticVox));

  // ---------- clouds & gulls ----------
  const clouds = [];
  const cloudMat = new THREE.MeshLambertMaterial({color:'#ffffff'});
  for(let i=0;i<4;i++){
    const g = new THREE.Group(), n = 8+(R()*6|0);
    for(let j=0;j<n;j++){
      const m = new THREE.Mesh(box, cloudMat);
      m.position.set((R()*9-4)|0, (R()*2)|0, (R()*5-2)|0);
      m.castShadow = true; g.add(m);
    }
    g.position.set(R()*100-50, 26+R()*7, -20+R()*45);
    scene.add(g); clouds.push({g, s:0.6+R()*0.8});
  }
  const birds = [];
  const gullMat = new THREE.MeshLambertMaterial({color:'#f5f5f5'});
  for(let i=0;i<2;i++){
    const g = new THREE.Group();
    const body = new THREE.Mesh(box, gullMat); body.scale.set(1.1,0.35,0.4); g.add(body);
    const wl = new THREE.Mesh(box, gullMat); wl.scale.set(1,0.14,0.34); wl.position.x=-0.9; g.add(wl);
    const wr = new THREE.Mesh(box, gullMat); wr.scale.set(1,0.14,0.34); wr.position.x= 0.9; g.add(wr);
    scene.add(g);
    birds.push({g,wl,wr, r:9+R()*6, y:12+R()*6, sp:(0.25+R()*0.2)*(i?-1:1),
                ph:R()*6.28, cx:4, cz:2});
  }

  // ---------- orbit controls (drag / wheel / pinch) ----------
  const target = new THREE.Vector3(3,3,-2);
  let dT=0.72, dP=1.03, dR=54, cT=dT, cP=dP, cR=dR;
  const el = renderer.domElement, ptr = new Map(); let pinchD = 0;
  el.addEventListener('pointerdown', e=>{
    ptr.set(e.pointerId,{x:e.clientX,y:e.clientY}); el.setPointerCapture(e.pointerId);
    if(ptr.size===2){ const p=[...ptr.values()]; pinchD=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y); }
  });
  el.addEventListener('pointermove', e=>{
    if(!ptr.has(e.pointerId)) return;
    const prev = ptr.get(e.pointerId);
    if(ptr.size===1){ dT -= (e.clientX-prev.x)*0.0055; dP -= (e.clientY-prev.y)*0.0045; }
    ptr.set(e.pointerId,{x:e.clientX,y:e.clientY});
    if(ptr.size===2){
      const p=[...ptr.values()], d=Math.hypot(p[0].x-p[1].x,p[0].y-p[1].y);
      if(pinchD>0) dR *= pinchD/d; pinchD=d;
    }
  });
  const endP = e=>{ ptr.delete(e.pointerId); pinchD=0; };
  el.addEventListener('pointerup', endP); el.addEventListener('pointercancel', endP);
  el.addEventListener('wheel', e=>{ e.preventDefault(); dR *= Math.exp(e.deltaY*0.0011); }, {passive:false});
  addEventListener('resize', ()=>{
    camera.aspect = innerWidth/innerHeight; camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });

  // ---------- animation ----------
  const clock = new THREE.Clock(), M4 = new THREE.Matrix4();
  (function tick(){
    requestAnimationFrame(tick);
    const dt = Math.min(clock.getDelta(), 0.05), t = clock.elapsedTime;

    for(let i=0;i<water.length;i++){                                // waves
      const w = water[i];
      const y = 0.16*Math.sin(t*1.4 + w.x*0.33 + w.z*0.21 + w.p*0.15)
              + 0.09*Math.sin(t*2.3 - w.z*0.41 + w.x*0.13);
      M4.setPosition(w.x, y, w.z); waterMesh.setMatrixAt(i, M4);
    }
    waterMesh.instanceMatrix.needsUpdate = true;

    shipGroup.rotation.z = 0.028*Math.sin(t*0.85);                  // ship at anchor
    shipGroup.rotation.x = 0.02 *Math.sin(t*0.6 + 1.6);
    shipGroup.position.y = 0.15 + 0.12*Math.sin(t*0.75 + 0.4);

    for(const c of clouds){ c.g.position.x += c.s*dt; if(c.g.position.x>62) c.g.position.x=-62; }
    for(const b of birds){
      const a = b.ph + t*b.sp;
      b.g.position.set(b.cx + b.r*Math.cos(a), b.y + Math.sin(t*0.9+b.ph)*0.8, b.cz + b.r*Math.sin(a));
      b.g.rotation.y = -a - (b.sp>0?0:Math.PI);
      const f = Math.sin(t*7+b.ph)*0.5;
      b.wl.rotation.z = 0.25+f; b.wr.rotation.z = -0.25-f;
    }

    cT += (dT-cT)*0.12; cP += (dP-cP)*0.12; cR += (dR-cR)*0.12;     // damped camera
    const P = clamp(cP,0.18,1.5), RR = clamp(cR,16,130);
    camera.position.set(target.x + RR*Math.sin(P)*Math.sin(cT),
                        target.y + RR*Math.cos(P),
                        target.z + RR*Math.sin(P)*Math.cos(cT));
    camera.lookAt(target);

    renderer.render(scene, camera);
  })();
}
</script>
</body>
</html>
```

**What's in the scene**
- **The ship**: tapered hull with a red waterline stripe, plank deck, raised bow and stern castle with lit windows, three masts (crow's nest on the main), bulging voxel sails (red stripe on the mainsail), bowsprit, stays, red pennants, and deck cargo — moored alongside the pier with a rope to the bollard, gently rolling and bobbing.
- **The harbor**: stone quay with algae at the waterline, wooden pier on pilings, red/white lighthouse with a warm glow on the pier head, two gabled warehouses, crates, barrels, and lamp posts.
- **Atmosphere**: animated waves with foam flecks, drifting clouds casting moving shadows, circling seagulls, soft sun shadows, and fog.

Everything is drawn with instanced boxes (~10k voxels total), so it stays fast and renders instantly on first paint.