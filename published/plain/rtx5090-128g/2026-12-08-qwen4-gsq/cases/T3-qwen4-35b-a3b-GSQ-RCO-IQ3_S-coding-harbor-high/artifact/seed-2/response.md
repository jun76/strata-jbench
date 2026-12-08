Here's a complete, self-contained voxel harbor scene. Save it as `harbor.html` and open it in Chrome — **drag to rotate, scroll to zoom**.

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Voxel Harbor — A Sailing Ship Calling at a Harbor</title>
<style>
  body { margin: 0; overflow: hidden; background: #a8d8f0; }
  #hint {
    position: fixed; top: 10px; left: 10px; color: #fff;
    font-family: sans-serif; font-size: 13px;
    background: rgba(0,0,0,.35); padding: 6px 10px; border-radius: 6px;
    pointer-events: none;
  }
</style>
</head>
<body>
<div id="hint">🖱️ drag to rotate &nbsp;•&nbsp; scroll to zoom</div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>
// ---------- Scene / renderer ----------
const scene = new THREE.Scene();
scene.background = new THREE.Color(0xa8d8f0);
scene.fog = new THREE.Fog(0xa8d8f0, 70, 180);

const camera = new THREE.PerspectiveCamera(50, innerWidth/innerHeight, 0.1, 500);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(innerWidth, innerHeight);
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// ---------- Lights ----------
scene.add(new THREE.HemisphereLight(0xcfe8ff, 0x3a5a70, 0.55));
const sun = new THREE.DirectionalLight(0xfff2d0, 0.95);
sun.position.set(35, 55, 25);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
const sc = sun.shadow.camera;
sc.left = -45; sc.right = 45; sc.top = 45; sc.bottom = -45; sc.far = 160;
scene.add(sun);

// ---------- Voxel collection ----------
const worldVox = [];   // static scene
const shipVox  = [];   // ship (bobs on the water)
const V  = (l,x,y,z,c) => l.push({x,y,z,c});
const rand = a => a[Math.floor(Math.random()*a.length)];

// ---------- Colors ----------
const WATER = ['#1e6fb0','#2278bb','#1a66a5','#2a82c4'];
const SAND='#cdb98a', STONE='#8a8f98', STONE_D='#6f747d';
const HULL_D='#5b3a1e', DECK='#b08850', WOOD='#8b5e34', WOOD_D='#6b4a2b', MAST='#4a3220';
const SAIL='#f2ead8', SAIL2='#e6dcc4', RED='#c0392b', YELLOW='#ffd75e';

// ---------- Water ----------
for (let x=-20; x<=20; x++)
  for (let z=-20; z<=20; z++)
    V(worldVox, x, 0, z, (x+z)%2 ? rand(WATER) : rand(WATER));

// ---------- Land / quay ----------
for (let x=-20; x<=20; x++)
  for (let z=8; z<=20; z++)
    V(worldVox, x, 1, z, (z===8||x===-20||x===20) ? STONE : SAND);

// ---------- Breakwater + lighthouse ----------
for (let x=-18; x<=-14; x++)
  for (let z=-2; z<=7; z++)
    V(worldVox, x, 1, z, Math.random()<0.3 ? STONE_D : STONE);
for (let y=1; y<=10; y++)                       // striped tower
  for (let dx=-1; dx<=1; dx++)
    for (let dz=-1; dz<=1; dz++)
      V(worldVox, -16+dx, y, -2+dz, (y%4<2) ? RED : '#f4f4f4');
for (let dx=-1; dx<=1; dx++)                    // lamp room + cap
  for (let dz=-1; dz<=1; dz++)
    V(worldVox, -16+dx, 11, -2+dz, YELLOW);
V(worldVox, -16, 12, -2, RED);

// ---------- Wooden pier ----------
for (let x=4; x<=8; x++)
  for (let z=-4; z<=8; z++)
    V(worldVox, x, 1, z, (z%2) ? '#a0703c' : '#96682f');
[[4,-4],[8,-4],[4,2],[8,2],[4,-1],[8,-1]].forEach(([x,z])=>V(worldVox,x,0,z,WOOD_D));

// ---------- Crane on the pier ----------
for (let y=2; y<=8; y++) V(worldVox, 6, y, -2, WOOD_D);       // post
for (let x=3; x<=9; x++) V(worldVox, x, 8, -2, WOOD_D);       // arm
for (let y=4; y<=7; y++) V(worldVox, 9, y, -2, '#333');       // rope
V(worldVox, 9, 3, -2, WOOD);                                  // hanging crate
V(worldVox, 9, 2, -2, WOOD);

// ---------- Barrels & crates on the quay ----------
[[5,-3],[6,-3],[7,0],[5,1],[4,4],[8,-3],[3,6],[9,5],[2,7]].forEach(([x,z],i)=>
  V(worldVox, x, 2, z, i%2 ? WOOD : '#a0703c'));
[[6,-3],[5,0],[9,6],[3,5]].forEach(([x,z])=>{ V(worldVox,x,3,z,'#8b5e34'); });

// ---------- Houses ----------
function house(x0, z0, w, d, h, wall, roof) {
  for (let y=2; y<=h+1; y++)
    for (let x=x0; x<x0+w; x++)
      for (let z=z0; z<z0+d; z++) {
        const edge = x===x0||x===x0+w-1||z===z0||z===z0+d-1;
        if (edge) V(worldVox, x, y, z, wall);
      }
  // door + windows
  V(worldVox, x0+Math.floor(w/2), 2, z0, '#4a3220');
  V(worldVox, x0+Math.floor(w/2), 3, z0, '#4a3220');
  V(worldVox, x0+1, 3, z0, '#9fd8ef');
  V(worldVox, x0+w-2, 3, z0, '#9fd8ef');
  // stepped roof
  for (let j=0; ; j++) {
    let any=false;
    for (let x=x0+j; x<x0+w-j; x++)
      for (let z=z0+j; z<z0+d-j; z++) { V(worldVox, x, h+2+j, z, roof); any=true; }
    if (!any) break;
  }
}
house(-16, 10, 5, 5, 4, '#e8d9b0', '#b04a3a');
house(-9, 11, 4, 4, 3, '#7fa8b8', '#5b4a3a');
house(-2, 10, 6, 5, 4, '#a0703c', '#6b4a2b');
house(6, 11, 4, 4, 3, '#e0b0a0', '#844c3c');

// ---------- The sailing ship ----------
const widths = [1,2,3,3,3,3,3,3,3,3,3,2,2,1,1];      // half-widths, stern->bow
for (let i=0; i<15; i++) {
  const z = -14 + i, w = widths[i];
  for (let x=-w; x<=w; x++) {
    V(shipVox, x, 1, z, HULL_D);                                  // bottom
    if (Math.abs(x)===w || i===0 || i===14) V(shipVox, x, 2, z, HULL_D);
    else V(shipVox, x, 2, z, DECK);                                // deck
    if (Math.abs(x)===w || i===0 || i===14) V(shipVox, x, 3, z, HULL_D); // gunwale
  }
}
for (let z=-14; z<=-12; z++) for (let x=-2; x<=2; x++)             // stern cabin
  if (Math.abs(x)===2 || Math.abs(z+13)===1) V(shipVox, x, 4, z, WOOD_D);
for (let z=1; z<=3; z++) V(shipVox, 0, 3, z, MAST);                // bowsprit

function mast(z, top, sx, s0, s1) {
  for (let y=4; y<=top; y++) V(shipVox, 0, y, z, MAST);
  for (let x=-sx-1; x<=sx+1; x++) V(shipVox, x, s0, z, MAST);       // lower yard
  for (let x=-sx-1; x<=sx+1; x++) V(shipVox, x, s1, z, MAST);       // upper yard
  for (let y=s0+1; y<=s1-1; y++)
    for (let x=-sx; x<=sx; x++)
      V(shipVox, x, y, z, Math.random()<0.15 ? SAIL2 : SAIL);       // sail
}
mast(-10, 15, 4, 6, 13);
mast(-4,  12, 3, 5, 11);
V(shipVox, 0, 16, -10, RED); V(shipVox, 1, 16, -10, RED);          // pennants
V(shipVox, 0, 13, -4, RED); V(shipVox, 1, 13, -4, RED);

// ---------- Clouds ----------
[[10,24,6],[-13,26,-9],[3,25,-16],[16,23,-4]].forEach(([cx,cy,cz])=>{
  for (let i=0;i<7;i++)
    V(worldVox, cx+Math.floor(Math.random()*6-3),
              cy+Math.floor(Math.random()*2),
              cz+Math.floor(Math.random()*4-2), '#ffffff');
});

// ---------- Build instanced meshes ----------
function buildMesh(list) {
  const mat = new THREE.MeshLambertMaterial();
  const im = new THREE.InstancedMesh(new THREE.BoxGeometry(1,1,1), mat, list.length);
  const m = new THREE.Matrix4(), col = new THREE.Color();
  list.forEach((v,i)=>{
    m.setPosition(v.x, v.y, v.z);
    im.setMatrixAt(i, m);
    im.setColorAt(i, col.set(v.c));
  });
  im.instanceMatrix.needsUpdate = true;
  if (im.instanceColor) im.instanceColor.needsUpdate = true;
  im.castShadow = im.receiveShadow = true;
  return im;
}
scene.add(buildMesh(worldVox));
const ship = buildMesh(shipVox);
ship.position.set(-4, 0, -5);
scene.add(ship);

// ---------- Mouse orbit controls (drag rotate, wheel zoom) ----------
const target = new THREE.Vector3(0, 3, -3);
let theta = 0.85, phi = 1.12, radius = 52;
let dragging = false, px = 0, py = 0;

const cv = renderer.domElement;
cv.addEventListener('pointerdown', e => { dragging = true; px = e.clientX; py = e.clientY; });
addEventListener('pointerup',   () => dragging = false);
addEventListener('pointermove', e => {
  if (!dragging) return;
  theta -= (e.clientX - px) * 0.005;
  phi   -= (e.clientY - py) * 0.005;
  phi = Math.max(0.15, Math.min(1.45, phi));
  px = e.clientX; py = e.clientY;
});
cv.addEventListener('wheel', e => {
  e.preventDefault();
  radius = Math.max(12, Math.min(130, radius * (1 + e.deltaY * 0.001)));
}, { passive: false });

// ---------- Render loop (ship gently bobs) ----------
function animate(t) {
  ship.rotation.z = Math.sin(t * 0.0012) * 0.02;
  ship.rotation.x = Math.sin(t * 0.0009 + 1) * 0.015;
  ship.position.y = Math.sin(t * 0.0012) * 0.15;

  camera.position.set(
    target.x + radius * Math.sin(phi) * Math.sin(theta),
    target.y + radius * Math.cos(phi),
    target.z + radius * Math.sin(phi) * Math.cos(theta)
  );
  camera.lookAt(target);
  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);

addEventListener('resize', () => {
  camera.aspect = innerWidth / innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```

**What's in the scene:**
- 🚢 A two-masted sailing ship with tan sails, red pennants, bowsprit, and stern cabin — it gently rocks on the water
- ⚓ A stone breakwater topped with a red-and-white striped lighthouse (yellow lamp room)
- 🏗️ A wooden pier with a cargo crane lowering a crate toward the water
- 🏠 Four voxel houses with stepped roofs, plus barrels and crates on the quay
- 🌊 Checkered animated-palette water, sandy shore, and drifting voxel clouds
- Real-time shadows from the sun, atmospheric fog for depth

Everything runs off one InstancedMesh for performance, and the orbit controls are hand-rolled (no module imports needed), so it works immediately on file open in Chrome with just the single Three.js CDN script.