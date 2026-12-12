import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

export class EnvironmentManager {
  constructor(scene, renderer) {
    this.scene = scene;
    this.renderer = renderer;
    this.isNight = false;
    this.emissiveMaterials = [];
    this.nightLights = [];

    this._initEnvironmentMap();
    this._initSkyDome();
    this._initMainLights();
    this._initNightLights();
    this.setMode(false);
  }

  _initEnvironmentMap() {
    const pmrem = new THREE.PMREMGenerator(this.renderer);
    pmrem.compileEquirectangularShader();
    const roomEnv = new RoomEnvironment();
    this.envRT = pmrem.fromScene(roomEnv, 0.04);
    this.scene.environment = this.envRT.texture;
    this.scene.environmentIntensity = 0.75;
    roomEnv.dispose();
    pmrem.dispose();
  }

  _initSkyDome() {
    const geo = new THREE.SphereGeometry(280, 32, 16);
    this.skyUniforms = {
      topColor: { value: new THREE.Color(0x3a7bd5) },
      bottomColor: { value: new THREE.Color(0xcce4f7) },
      offset: { value: 12 },
      exponent: { value: 0.65 },
    };
    const mat = new THREE.ShaderMaterial({
      uniforms: this.skyUniforms,
      side: THREE.BackSide,
      depthWrite: false,
      vertexShader: `
        varying vec3 vWorldPosition;
        void main() {
          vec4 worldPosition = modelMatrix * vec4(position, 1.0);
          vWorldPosition = worldPosition.xyz;
          gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
        }
      `,
      fragmentShader: `
        uniform vec3 topColor;
        uniform vec3 bottomColor;
        uniform float offset;
        uniform float exponent;
        varying vec3 vWorldPosition;
        void main() {
          float h = normalize(vWorldPosition + vec3(0.0, offset, 0.0)).y;
          gl_FragColor = vec4(mix(bottomColor, topColor, max(pow(max(h, 0.0), exponent), 0.0)), 1.0);
        }
      `,
    });
    this.skyDome = new THREE.Mesh(geo, mat);
    this.scene.add(this.skyDome);
  }

  _initMainLights() {
    this.hemiLight = new THREE.HemisphereLight(0xdff0ff, 0x3b4a36, 0.75);
    this.scene.add(this.hemiLight);

    this.sunLight = new THREE.DirectionalLight(0xfff5e4, 2.3);
    this.sunLight.position.set(42, 58, 36);
    this.sunLight.castShadow = true;
    this.sunLight.shadow.mapSize.width = 2048;
    this.sunLight.shadow.mapSize.height = 2048;
    this.sunLight.shadow.camera.near = 10;
    this.sunLight.shadow.camera.far = 160;
    const d = 52;
    this.sunLight.shadow.camera.left = -d;
    this.sunLight.shadow.camera.right = d;
    this.sunLight.shadow.camera.top = d;
    this.sunLight.shadow.camera.bottom = -d;
    this.sunLight.shadow.bias = -0.0005;
    this.scene.add(this.sunLight);
  }

  _initNightLights() {
    // 6 Floodlights over the 54m x 34m pitch (no shadow casting for high FPS on Intel UHD)
    const floodPositions = [
      [-26, 12.5, 4],
      [-26, 12.5, -12.5],
      [-26, 12.5, -29],
      [26, 12.5, 4],
      [26, 12.5, -12.5],
      [26, 12.5, -29],
    ];
    for (const [x, y, z] of floodPositions) {
      const pl = new THREE.PointLight(0xeef6ff, 0, 48, 1.35);
      pl.position.set(x, y, z);
      this.scene.add(pl);
      this.nightLights.push({ light: pl, nightIntensity: 55 });
    }

    // Warm architectural interior & entrance accent lights
    const warmSpots = [
      [-21.5, 2.5, 11.5, 14, 18], // Canteen
      [-7.0, 2.5, 13.5, 10, 12],  // Toilet facade
      [7.5, 2.5, 11.5, 18, 22],   // Waiting Lounge
      [21.5, 2.5, 11.5, 14, 18],  // Rental Shop
      [3.5, 3.8, 25.5, 22, 24],   // Main Entrance
      [-7.5, 2.4, 24.5, 10, 14],  // Security
      [22.5, 3.8, -32.0, 22, 26], // Mushola
    ];
    for (const [x, y, z, dist, intensity] of warmSpots) {
      const pl = new THREE.PointLight(0xffbe6b, 0, dist, 1.5);
      pl.position.set(x, y, z);
      this.scene.add(pl);
      this.nightLights.push({ light: pl, nightIntensity: intensity });
    }
  }

  registerModelMaterials(root) {
    root.traverse((child) => {
      if (!child.isMesh || !child.material) return;
      const mats = Array.isArray(child.material) ? child.material : [child.material];
      for (const m of mats) {
        if (m.emissive && m.emissive.getHex() !== 0x000000) {
          if (!this.emissiveMaterials.includes(m)) {
            m.userData.baseEmissive = m.emissiveIntensity || 1.0;
            this.emissiveMaterials.push(m);
          }
        }
        // Alpha-tested fence/net materials
        if (m.name && (m.name.includes("Chainlink") || m.name.includes("Goal_Net"))) {
          m.transparent = true;
          m.alphaTest = 0.35;
          m.side = THREE.DoubleSide;
        }
      }
    });
    this._syncEmissives();
  }

  _syncEmissives() {
    for (const m of this.emissiveMaterials) {
      const base = m.userData.baseEmissive || 1.0;
      m.emissiveIntensity = this.isNight ? base * 1.45 : base * 0.22;
    }
  }

  setMode(isNight) {
    this.isNight = isNight;
    if (isNight) {
      this.skyUniforms.topColor.value.setHex(0x060d1f);
      this.skyUniforms.bottomColor.value.setHex(0x16243d);
      this.scene.fog = new THREE.FogExp2(0x0e1726, 0.0042);
      this.hemiLight.color.setHex(0x3a527a);
      this.hemiLight.groundColor.setHex(0x151c24);
      this.hemiLight.intensity = 0.38;
      this.sunLight.color.setHex(0x88aee6);
      this.sunLight.intensity = 0.52;
      this.sunLight.position.set(-35, 45, -30);
      this.scene.environmentIntensity = 0.28;
      this.renderer.toneMappingExposure = 1.15;
    } else {
      this.skyUniforms.topColor.value.setHex(0x3678d1);
      this.skyUniforms.bottomColor.value.setHex(0xcbe3f8);
      this.scene.fog = new THREE.FogExp2(0xc7dff2, 0.0028);
      this.hemiLight.color.setHex(0xdff0ff);
      this.hemiLight.groundColor.setHex(0x3c4d36);
      this.hemiLight.intensity = 0.78;
      this.sunLight.color.setHex(0xfff4e0);
      this.sunLight.intensity = 2.35;
      this.sunLight.position.set(42, 58, 36);
      this.scene.environmentIntensity = 0.75;
      this.renderer.toneMappingExposure = 1.02;
    }

    for (const item of this.nightLights) {
      item.light.intensity = isNight ? item.nightIntensity : 0;
    }
    this._syncEmissives();
  }
}
