import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const canvas = document.querySelector('#viewer');
const listEl = document.querySelector('#list');
const countEl = document.querySelector('#count');
const emptyEl = document.querySelector('#empty');
const loadingEl = document.querySelector('#loading');
const errorEl = document.querySelector('#error');
const errorTextEl = document.querySelector('#error-text');
const errorLinkEl = document.querySelector('#error-link');
const infoEl = document.querySelector('#info');
const nameEl = document.querySelector('#model-name');
const statusEl = document.querySelector('#model-status');
const descEl = document.querySelector('#model-desc');
const metaEl = document.querySelector('#model-meta');
const linkEl = document.querySelector('#model-link');

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(38, 1, 0.01, 100000);
camera.position.set(40, 28, 52);

const hemi = new THREE.HemisphereLight(0xffffff, 0x8a8f99, 2.1);
scene.add(hemi);
const keyLight = new THREE.DirectionalLight(0xffffff, 2.4);
keyLight.position.set(60, 100, 45);
scene.add(keyLight);
const fillLight = new THREE.DirectionalLight(0x9fc4ff, 1.0);
fillLight.position.set(-55, 35, -45);
scene.add(fillLight);

let grid = null;
function setGrid(radius = 30) {
  if (grid) {
    scene.remove(grid);
    grid.geometry.dispose();
    grid.material.dispose();
  }
  const size = Math.max(radius * 6, 24);
  grid = new THREE.GridHelper(size, 24, 0x9ba3ae, 0xc7ccd4);
  grid.material.transparent = true;
  grid.material.opacity = 0.38;
  grid.position.y = 0;
  scene.add(grid);
}
setGrid(30);

const controls = new OrbitControls(camera, canvas);
controls.enableDamping = true;
controls.dampingFactor = 0.075;
controls.maxPolarAngle = Math.PI * 0.495;
controls.minDistance = 1;
controls.maxDistance = 5000;
controls.target.set(0, 6, 0);
controls.update();

const loader = new GLTFLoader();
let activeObject = null;
let activeSlug = '';
let catalog = [];
let currentLoadToken = 0;

function show(el, visible) {
  el.classList.toggle('hidden', !visible);
}

function setOverlay(state) {
  show(emptyEl, state === 'empty');
  show(loadingEl, state === 'loading');
  show(errorEl, state === 'error');
}

function clearActiveObject() {
  if (!activeObject) return;
  scene.remove(activeObject);
  activeObject.traverse((node) => {
    if (node.geometry) node.geometry.dispose();
    const materials = Array.isArray(node.material) ? node.material : [node.material];
    for (const material of materials) {
      if (!material) continue;
      for (const value of Object.values(material)) {
        if (value && value.isTexture) value.dispose();
      }
      material.dispose();
    }
  });
  activeObject = null;
}

function resetCameraFor(size) {
  const radius = Math.max(size.x, size.y, size.z, 1);
  camera.near = Math.max(radius / 500, 0.01);
  camera.far = Math.max(radius * 120, 1000);
  camera.updateProjectionMatrix();
  camera.position.set(radius * 1.15, radius * 0.78, radius * 1.35);
  controls.target.set(0, size.y * 0.45, 0);
  controls.minDistance = radius * 0.18;
  controls.maxDistance = radius * 12;
  controls.update();
  setGrid(radius);
}

function createChip(text) {
  const el = document.createElement('span');
  el.className = 'meta-chip';
  el.textContent = text;
  return el;
}

function updateInfo(model) {
  nameEl.textContent = model.name || model.slug;
  statusEl.textContent = model.status || 'draft';
  descEl.textContent = model.description || '';
  metaEl.replaceChildren();

  if (model.name_en && model.name_en !== model.name) {
    metaEl.appendChild(createChip(model.name_en));
  }
  if (Array.isArray(model.authors) && model.authors.length) {
    metaEl.appendChild(createChip(`作者 ${model.authors.join('、')}`));
  }
  if (Array.isArray(model.tags)) {
    for (const tag of model.tags.slice(0, 4)) {
      metaEl.appendChild(createChip(tag));
    }
  }
  linkEl.href = model.github_url || 'https://github.com/westlakehive/open-campus-3d';
  show(infoEl, true);
}

function updateHash(slug) {
  if (!slug) {
    history.replaceState(null, '', location.pathname + location.search);
    return;
  }
  history.replaceState(null, '', `#${encodeURIComponent(slug)}`);
}

async function loadModel(model, userInitiated = true) {
  const token = ++currentLoadToken;
  activeSlug = model.slug;
  updateInfo(model);
  renderList();
  setOverlay('loading');
  if (userInitiated) updateHash(model.slug);

  try {
    const gltf = await loader.loadAsync(`./${model.model_url}`);
    if (token !== currentLoadToken) return;

    clearActiveObject();
    const root = gltf.scene || gltf.scenes?.[0];
    if (!root) throw new Error('GLB 中没有可显示的场景');
    activeObject = root;
    scene.add(root);

    const box = new THREE.Box3().setFromObject(root);
    if (box.isEmpty()) throw new Error('模型中没有任何几何体');
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());

    root.position.x -= center.x;
    root.position.z -= center.z;
    root.position.y -= box.min.y;

    resetCameraFor(size);
    setOverlay(null);
  } catch (error) {
    if (token !== currentLoadToken) return;
    console.error(error);
    errorTextEl.textContent = `无法加载 ${model.model_url}：${error?.message || '未知错误'}`;
    errorLinkEl.href = model.github_url || 'https://github.com/westlakehive/open-campus-3d';
    setOverlay('error');
  }
}

function renderThumb(model) {
  const box = document.createElement('span');
  box.className = 'model-thumb';
  if (model.preview_url) {
    const img = document.createElement('img');
    img.src = `./${model.preview_url}`;
    img.alt = '';
    img.loading = 'lazy';
    box.appendChild(img);
  }
  return box;
}

function renderList() {
  listEl.replaceChildren();
  countEl.textContent = `${catalog.length} 个模型`;

  if (!catalog.length) return;

  for (const model of catalog) {
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'model-item' + (model.slug === activeSlug ? ' active' : '');
    button.setAttribute('aria-pressed', model.slug === activeSlug ? 'true' : 'false');
    button.appendChild(renderThumb(model));

    const text = document.createElement('span');
    text.className = 'model-item-text';

    const name = document.createElement('span');
    name.className = 'model-item-name';
    name.textContent = model.name || model.slug;
    text.appendChild(name);

    const sub = document.createElement('span');
    sub.className = 'model-item-sub';
    sub.textContent = model.name_en || model.description || model.status || 'model.glb';
    text.appendChild(sub);

    button.appendChild(text);
    button.addEventListener('click', () => loadModel(model));
    listEl.appendChild(button);
  }
}

async function init() {
  try {
    const response = await fetch('./catalog.json', { cache: 'no-store' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    catalog = Array.isArray(data.models) ? data.models : [];
  } catch (error) {
    console.error(error);
    catalog = [];
    countEl.textContent = '目录加载失败';
  }

  if (!catalog.length) {
    renderList();
    setOverlay('empty');
    return;
  }

  renderList();
  const initialSlug = decodeURIComponent(location.hash.replace(/^#/, ''));
  const initial = catalog.find((item) => item.slug === initialSlug) || catalog[0];
  await loadModel(initial, false);
}

function resize() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const width = Math.max(rect.width, 1);
  const height = Math.max(rect.height, 1);
  renderer.setSize(width, height, false);
  camera.aspect = width / height;
  camera.updateProjectionMatrix();
}

window.addEventListener('resize', resize);
new ResizeObserver(resize).observe(canvas.parentElement);

function animate() {
  requestAnimationFrame(animate);
  controls.update();
  renderer.render(scene, camera);
}

resize();
animate();
init();
