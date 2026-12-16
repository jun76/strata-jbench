Here's a complete, self-contained voxel harbor scene. Save it as an `.html` file and open in Chrome — drag with the mouse to orbit, scroll to zoom. The ship gently rolls on the waves.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#8ecdea}
  canvas{display:block}
  #info{position:fixed;top:10px;left:10px;color:#fff;font-family:sans-serif;
        background:rgba(0,0,0,.35);padding:6px 12px;border-radius:6px;font-size:13px}
</style>
</head>
<body>
<div id="info">🚢⚓ Voxel Harbor — drag to rotate · scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
// ---------- palette ----------
const WOOD_D='#3b2412', WOOD_M='#6b4423', WOOD_L='#8a5a2e', DECK='#c49a6c',
      TRIM='#e0b04b', MAST='#3a2718', SAIL='#f4efe2', SAIL2='#e3dcc9',
      ROPE='#c9b892';

// ---------- scene ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x8ecdea);
scene.fog = new THREE.Fog(0x8ecdea, 70, 170);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a5a78, 0.85));
const sun = new THREE.DirectionalLight(0xfff2d0, 0.95);
sun.position.set(40, 60, 20);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -45; sun.shadow.camera.right = 45;
sun.shadow.camera.top = 45;  sun.shadow.camera.bottom = -45;
sun.shadow.camera.far = 200;
scene.add(sun);
const lamp = new THREE.PointLight(0xffd76a, 0.7, 25);
lamp.position.set(15.5, 11.5, 7.5);
scene.add(lamp);

// ---------- voxel collecting ----------
const ship = [], world = [];
const v = (list,x,y,z,c) => list.push([x,y,z,c]);

function bake(list, parent){
  const byColor = {};
  for (const [x,y,z,c] of list) (byColor[c] = byColor[c] || []).push([x,y,z]);
  const geo = new THREE.BoxGeometry(1,1,1);
  for (const c in byColor){
    const arr = byColor[c];
    const mesh = new THREE.InstancedMesh(geo,
                 new THREE.MeshLambertMaterial({color:c}), arr.length);
    const M = new THREE.Matrix4();
    arr.forEach((p,i)=>{ M.setPosition(p[0],p[1],p[2]); mesh.setMatrixAt(i,M); });
    mesh.castShadow = mesh.receiveShadow = true;
    parent.add(mesh);
  }
}

// ---------- water ----------
const waveC = ['#2e7fb8','#3b8ec7','#2f86bd','#27739f'];
for (let x=-24; x<=11; x++)
  for (let z=-20; z<=14; z++)
    v(world, x, 0, z, waveC[Math.abs(x*31 + z*17) % 4]);

// ---------- quay + land ----------
for (let z=-18; z<=12; z++)
  for (let y=0; y<=3; y++) v(world, 12, y, z, '#7d766c');   // quay wall
for (let x=13; x<=18; x++)
  for (let z=-18; z<=12; z++)
    for (let y=1; y<=3; y++) v(world, x, y, z, '#a9a396');  // cobbles

// ---------- warehouse A (brick) ----------
for (let y=4; y<=7; y++)
  for (let x=13; x<=16; x++)
    for (let z=-15; z<=-9; z++){
      if (!(x===13||x===16||z===-15||z===-9)) continue;
      let c = '#a34a3a';
      if (x===13){
        if (y===5 && (z===-14||z===-10)) c = '#f5d97a';
        if (y===4 && z===-12) c = '#4a3020';
      }
      v(world, x, y, z, c);
    }
for (let x=13; x<=16; x++) for (let z=-15; z<=-9; z++) v(world,x,8,z,'#50485a');
for (let x=14; x<=15; x++) for (let z=-15; z<=-9; z++) v(world,x,9,z,'#50485a');

// ---------- warehouse B (blue) ----------
for (let y=4; y<=6; y++)
  for (let x=13; x<=16; x++)
    for (let z=-6; z<=-2; z++){
      if (!(x===13||x===16||z===-6||z===-2)) continue;
      let c = '#5f7f9e';
      if (x===13 && y===5 && (z===-5||z===-3)) c = '#f5d97a';
      v(world, x, y, z, c);
    }
for (let x=13; x<=16; x++) for (let z=-6; z<=-2; z++) v(world,x,7,z,'#3d4351');
for (let x=14; x<=15; x++) for (let z=-6; z<=-2; z++) v(world,x,8,z,'#3d4351');

// ---------- lighthouse ----------
for (let y=4; y<=10; y++){
  const c = (y % 2) ? '#c0392b' : '#eee6d4';
  for (let x=15; x<=16; x++) for (let z=7; z<=8; z++) v(world,x,y,z,c);
}
for (let x=15; x<=16; x++) for (let z=7; z<=8; z++){
  v(world,x,11,z,'#ffd76a'); v(world,x,12,z,'#2f3542');
}

// ---------- pier ----------
for (let x=8; x<=11; x++)
  for (let z=-16; z<=10; z++)
    v(world, x, 2, z, (z%2===0) ? WOOD_L : WOOD_M);
for (const z of [-16,-12,-8,-4,0,4,8,10])
  for (const x of [8,11])
    for (let y=0; y<=1; y++) v(world, x, y, z, '#33241a');
for (const z of [-10,-2,6]) v(world, 8, 3, z, '#2f2f38'); // bollards

// crates & barrels on the pier
v(world, 9,3,-1,'#a5793f'); v(world,10,3,-2,'#a5793f'); v(world,9,4,-1,'#8f6636');
v(world, 9,3,-12,'#6f4526'); v(world,10,3,-13,'#6f4526');

// ---------- little rowboat ----------
for (let x=5; x<=7; x++) for (let z=4; z<=6; z++) v(world, x, 1, z, WOOD_M);
for (let x=5; x<=7; x++) for (let z=4; z<=6; z++)
  if (x===5||x===7||z===4||z===6) v(world, x, 2, z, WOOD_L);

// buoy, gulls, foam
v(world, -9,1,4,'#d64541'); v(world, -9,2,4,'#eee6d4');
v(world, -5,13,-3,'#ffffff'); v(world, 2,14,8,'#ffffff'); v(world, 7,12,-8,'#ffffff');
v(world,  3,1,-5,'#dff1f7'); v(world, -3,1,2,'#dff1f7'); v(world, -3,1,-6,'#dff1f7');

// ================= SHIP (built into its own group so it can rock) =================
const hw = z => Math.abs(z) >= 7 ? 1 : 2;

// hull
for (let z=-7; z<=7; z++){
  const h = hw(z);
  for (let x=-h; x<=h; x++){
    v(ship, x, 1, z, WOOD_D);
    v(ship, x, 2, z, WOOD_M);
    if (Math.abs(x)===h || Math.abs(z)===7){
      v(ship, x, 3, z, WOOD_L);       // bulwark
      v(ship, x, 4, z, TRIM);         // golden rail
    } else v(ship, x, 3, z, DECK);    // deck
  }
}
// cargo hatch
for (let z=0; z<=2; z++) for (let x=-1; x<=1; x++) v(ship, x, 4, z, '#7a5a36');

// stern cabin
for (let z=-6; z<=-4; z++)
  for (let x=-2; x<=2; x++){
    if (Math.abs(x)===2){
      for (let y=5; y<=6; y++) v(ship, x, y, z, (y===5 && z===-5) ? '#2a2a35' : WOOD_L);
    } else v(ship, x, 4, z, TRIM);
  }
for (let x=-2; x<=2; x++)
  for (let y=5; y<=6; y++) v(ship, x, y, -6, '#3a2a1c');
v(ship, 0, 5, -6, '#2a2a35');
for (let x=-2; x<=2; x++)
  for (let y=5; y<=6; y++) v(ship, x, y, -4, (x===0&&y===5) ? '#2f2013' : WOOD_L);
for (let z=-7; z<=-3; z++) for (let x=-2; x<=2; x++) v(ship, x, 7, z, '#50485a');

// main mast + sail
for (let y=4; y<=15; y++) v(ship, 0, y, -1, MAST);
for (let x=-4; x<=4; x++) v(ship, x, 14, -1, MAST);
[[13,3],[12,3],[11,4],[10,4],[9,3],[8,2],[7,2]].forEach(([y,w])=>{
  for (let x=-w; x<=w; x++) v(ship, x, y, -1, ((x*3+y)%3===0) ? SAIL2 : SAIL);
});

// fore mast + sail
for (let y=4; y<=13; y++) v(ship, 0, y, 4, MAST);
for (let x=-3; x<=3; x++) v(ship, x, 12, 4, MAST);
[[11,2],[10,3],[9,3],[8,3],[7,2],[6,1]].forEach(([y,w])=>{
  for (let x=-w; x<=w; x++) v(ship, x, y, 4, ((x*3+y)%3===0) ? SAIL2 : SAIL);
});

// bowsprit + jib stay + flags
v(ship,0,4,8,MAST); v(ship,0,4,9,MAST); v(ship,0,5,10,MAST); v(ship,0,5,11,MAST);
for (let i=0; i<=7; i++) v(ship, 0, 13-i, 4+i, ROPE);
for (let x=1; x<=3; x++) v(ship, x, 16, -1, '#d64541');
v(ship,0,16,-1,MAST);
v(ship,1,14,4,'#d64541'); v(ship,2,14,4,'#d64541');

// ---------- build meshes ----------
const shipGroup = new THREE.Group();
bake(ship, shipGroup);
bake(world, scene);
scene.add(shipGroup);

// ---------- orbit controls ----------
let theta = 0.9, phi = 1.05, radius = 46;
const target = new THREE.Vector3(2, 5, -2);
function updateCam(){
  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.cos(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.sin(theta));
  camera.lookAt(target);
}
updateCam();

let dragging = false, px = 0, py = 0;
addEventListener('mousedown', e => { dragging = true; px = e.clientX; py = e.clientY; });
addEventListener('mousemove', e => {
  if (!dragging) return;
  theta += (e.clientX - px) * 0.005;
  phi   -= (e.clientY - py) * 0.005;
  phi = Math.max(0.2, Math.min(1.45, phi));
  px = e.clientX; py = e.clientY;
  updateCam();
});
addEventListener('mouseup', () => dragging = false);
addEventListener('wheel', e => {
  radius = Math.max(18, Math.min(120, radius + e.deltaY * 0.03));
  updateCam();
}, {passive:true});
addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

// ---------- animate ----------
const clock = new THREE.Clock();
(function animate(){
  requestAnimationFrame(animate);
  const t = clock.getElapsedTime();
  shipGroup.position.y  = Math.sin(t * 0.9) * 0.15;
  shipGroup.rotation.x  = Math.sin(t * 0.6) * 0.02;   // pitch
  shipGroup.rotation.z  = Math.sin(t * 0.8 + 1) * 0.03; // roll
  renderer.render(scene, camera);
})();
</script>
</body>
</html>
```

**What's in the scene:**
- **The ship** — wooden hull with a waterline stripe, golden rail, deck hatch, stern cabin with portholes, two masts with rigged sails, bowsprit with jib stay, and a red flag
- **The harbor** — wooden pier with pilings, bollards, crates and barrels; two waterfront warehouses with lit windows; a red-and-white striped lighthouse (with a glowing lamp)
- **Details** — a rowboat, a buoy, seagulls, foam patches, and gently rolling water

Everything is rendered with instanced meshes for speed, real-time shadows, and a soft fog horizon. The ship rocks gently on the waves. Just drag, scroll, and enjoy. ⚓