import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { EnvironmentManager } from "./lighting/environmentManager.js";
import { CameraController } from "./camera/cameraController.js";
import { PickingManager } from "./interaction/pickingManager.js";
import { FACILITY_ZONES } from "./scene/facilityZones.js";

const canvas = document.getElementById("webgl-canvas");

// Renderer tuned for Windows 11 + 8GB RAM + Intel integrated graphics
const renderer = new THREE.WebGLRenderer({
  canvas,
  antialias: true,
  powerPreference: "high-performance",
});
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.02;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(42, window.innerWidth / window.innerHeight, 0.3, 600);

const envManager = new EnvironmentManager(scene, renderer);
const camCtrl = new CameraController(camera, canvas);

// Modular GLB loading with local Draco decoder
const dracoLoader = new DRACOLoader();
dracoLoader.setDecoderPath("/draco/");
const gltfLoader = new GLTFLoader();
gltfLoader.setDRACOLoader(dracoLoader);

const facilityRoot = new THREE.Group();
scene.add(facilityRoot);

const MODEL_FILES = [
  { url: "/models/site_and_pitch.glb", castShadow: true },
  { url: "/models/grandstand.glb", castShadow: true },
  { url: "/models/service_buildings.glb", castShadow: true },
  { url: "/models/entrance_and_security.glb", castShadow: true },
  { url: "/models/mushola_and_surroundings.glb", castShadow: true },
  { url: "/models/vehicles_and_landscaping.glb", castShadow: true },
];

for (const item of MODEL_FILES) {
  gltfLoader.load(
    item.url,
    (gltf) => {
      const root = gltf.scene;
      root.traverse((obj) => {
        if (obj.isMesh) {
          const isDistant = obj.name.startsWith("Distant_Hill") || obj.name.startsWith("Surrounding_Ground");
          obj.castShadow = item.castShadow && !isDistant;
          obj.receiveShadow = true;
          obj.frustumCulled = true;
        }
      });
      envManager.registerModelMaterials(root);
      facilityRoot.add(root);
    },
    undefined,
    (err) => {
      console.error(`Failed loading ${item.url}:`, err);
    }
  );
}

// UI Elements
const btnDayNight = document.getElementById("btn-day-night");
const modeIcon = document.getElementById("mode-icon");
const modeLabel = document.getElementById("mode-label");
const btnReset = document.getElementById("btn-reset-cam");
const btnZoomIn = document.getElementById("btn-zoom-in");
const btnZoomOut = document.getElementById("btn-zoom-out");
const infoPanel = document.getElementById("info-panel");
const infoTag = document.getElementById("info-tag");
const infoTitle = document.getElementById("info-title");
const infoDesc = document.getElementById("info-desc");
const infoSpecs = document.getElementById("info-specs");
const btnCloseInfo = document.getElementById("btn-close-info");
const btnFocusZone = document.getElementById("btn-focus-zone");
const navChips = document.querySelectorAll(".nav-chip");

let selectedZone = null;

function selectZone(zone) {
  selectedZone = zone;
  infoTag.textContent = zone.tag;
  infoTitle.textContent = zone.title;
  infoDesc.textContent = zone.description;
  infoSpecs.innerHTML = zone.specs
    .map(([k, v]) => `<li><span>${k}</span><strong>${v}</strong></li>`)
    .join("");
  infoPanel.classList.remove("hidden");

  navChips.forEach((chip) => {
    chip.classList.toggle("active", chip.dataset.zone === zone.id);
  });
}

function focusZone(zone) {
  camCtrl.flyTo(zone.cameraPos, zone.target, 850);
}

new PickingManager(canvas, camera, [facilityRoot], selectZone, focusZone);

btnDayNight.addEventListener("click", () => {
  const nextNight = !envManager.isNight;
  envManager.setMode(nextNight);
  modeIcon.textContent = nextNight ? "🌙" : "☀️";
  modeLabel.textContent = nextNight ? "Night Mode" : "Day Mode";
});

btnReset.addEventListener("click", () => {
  camCtrl.reset(true);
});

btnZoomIn.addEventListener("click", () => camCtrl.zoomStep(0.8));
btnZoomOut.addEventListener("click", () => camCtrl.zoomStep(1.25));

btnCloseInfo.addEventListener("click", () => {
  infoPanel.classList.add("hidden");
  navChips.forEach((c) => c.classList.remove("active"));
});

btnFocusZone.addEventListener("click", () => {
  if (selectedZone) focusZone(selectedZone);
});

navChips.forEach((chip) => {
  chip.addEventListener("click", () => {
    const zone = FACILITY_ZONES[chip.dataset.zone];
    if (zone) {
      selectZone(zone);
      focusZone(zone);
    }
  });
});

window.addEventListener("resize", () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

function animate() {
  requestAnimationFrame(animate);
  camCtrl.update();
  renderer.render(scene, camera);
}
animate();
