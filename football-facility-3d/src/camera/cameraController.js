import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { INITIAL_CAMERA } from "../scene/facilityZones.js";

export class CameraController {
  constructor(camera, domElement) {
    this.camera = camera;
    this.controls = new OrbitControls(camera, domElement);

    // Mouse-only architectural navigation
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.06;
    this.controls.enableRotate = true;
    this.controls.enableZoom = true;
    this.controls.enablePan = true;
    this.controls.screenSpacePanning = false;
    this.controls.minDistance = 4.0;
    this.controls.maxDistance = 125.0;
    this.controls.maxPolarAngle = Math.PI * 0.485;
    this.controls.minPolarAngle = 0.08;
    this.controls.zoomSpeed = 0.9;
    this.controls.panSpeed = 0.85;
    this.controls.rotateSpeed = 0.75;

    this.anim = null;
    this.reset(false);
  }

  reset(animate = true) {
    this.flyTo(INITIAL_CAMERA.position, INITIAL_CAMERA.target, animate ? 900 : 0);
  }

  flyTo(posArr, targetArr, durationMs = 850) {
    const destPos = new THREE.Vector3(...posArr);
    const destTarget = new THREE.Vector3(...targetArr);

    if (durationMs <= 0) {
      this.camera.position.copy(destPos);
      this.controls.target.copy(destTarget);
      this.controls.update();
      this.anim = null;
      return;
    }

    this.anim = {
      startPos: this.camera.position.clone(),
      startTarget: this.controls.target.clone(),
      destPos,
      destTarget,
      startTime: performance.now(),
      duration: durationMs,
    };
  }

  zoomStep(factor) {
    const offset = this.camera.position.clone().sub(this.controls.target);
    const nextLen = THREE.MathUtils.clamp(
      offset.length() * factor,
      this.controls.minDistance,
      this.controls.maxDistance
    );
    offset.setLength(nextLen);
    this.camera.position.copy(this.controls.target).add(offset);
  }

  update() {
    if (this.anim) {
      const elapsed = performance.now() - this.anim.startTime;
      const t = Math.min(elapsed / this.anim.duration, 1.0);
      // Cubic ease-in-out
      const ease = t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
      this.camera.position.lerpVectors(this.anim.startPos, this.anim.destPos, ease);
      this.controls.target.lerpVectors(this.anim.startTarget, this.anim.destTarget, ease);
      if (t >= 1.0) {
        this.anim = null;
      }
    }
    this.controls.update();
  }
}
