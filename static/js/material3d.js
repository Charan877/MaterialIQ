/**
 * MaterialIQ - 3D Interactive Material Showroom
 * Lightweight, high-performance Three.js architectural material visualizer.
 * Procedurally generates realistic textures (woodgrain, marble, brushed brass, tile)
 * and renders floating material samples with real-time lighting and cursor parallax.
 */

(function () {
  'use strict';

  function renderFallback(container) {
    container.innerHTML = `
      <div class="h-100 d-flex flex-column justify-content-center align-items-center p-4 text-center" style="background: radial-gradient(circle at center, rgba(184, 147, 85, 0.12) 0%, transparent 70%);">
        <div class="d-flex flex-wrap justify-content-center gap-2 mb-3">
          <span class="badge px-3 py-2" style="background: #56351a; color: #fff; font-size: 0.75rem;"><i class="bi bi-tree me-1"></i>Walnut Wood</span>
          <span class="badge px-3 py-2" style="background: #e8e5dc; color: #181c24; border: 1px solid #d4cfc3; font-size: 0.75rem;"><i class="bi bi-grid-3x3 me-1"></i>Calacatta Stone</span>
          <span class="badge px-3 py-2" style="background: #c8a666; color: #181c24; font-size: 0.75rem;"><i class="bi bi-gem me-1"></i>Brushed Brass</span>
          <span class="badge px-3 py-2" style="background: #1b4931; color: #fff; font-size: 0.75rem;"><i class="bi bi-layers me-1"></i>Satin Joinery</span>
        </div>
        <div class="small fw-semibold text-dark">Architectural Interior Material Studio</div>
        <div class="text-muted" style="font-size: 0.75rem;">Interactive tactile material palette preview</div>
      </div>
    `;
  }

  function init3DHero() {
    const container = document.getElementById('hero3dContainer');
    if (!container) return;

    if (typeof THREE === 'undefined') {
      renderFallback(container);
      return;
    }

    // Check WebGL support
    try {
      const testCanvas = document.createElement('canvas');
      const gl = testCanvas.getContext('webgl') || testCanvas.getContext('experimental-webgl');
      if (!window.WebGLRenderingContext || !gl) {
        renderFallback(container);
        return;
      }
    } catch (e) {
      renderFallback(container);
      return;
    }

    const prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    const width = container.clientWidth || 450;
    const height = container.clientHeight || 340;

    // 1. Scene, Camera, Renderer
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(36, width / height, 0.1, 100);
    camera.position.set(0, 0, 7.5);

    const renderer = new THREE.WebGLRenderer({
      alpha: true,
      antialias: true,
      powerPreference: 'high-performance'
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;

    container.innerHTML = '';
    container.appendChild(renderer.domElement);

    // 2. Lighting Setup (Warm Architectural Studio Lights)
    const ambientLight = new THREE.AmbientLight(0xfff8f0, 0.9);
    scene.add(ambientLight);

    const mainSpot = new THREE.SpotLight(0xffeedd, 2.0);
    mainSpot.position.set(5, 7, 6);
    mainSpot.angle = 0.6;
    mainSpot.penumbra = 0.8;
    mainSpot.castShadow = true;
    mainSpot.shadow.mapSize.width = 1024;
    mainSpot.shadow.mapSize.height = 1024;
    scene.add(mainSpot);

    const fillLight = new THREE.DirectionalLight(0xddeeff, 0.6);
    fillLight.position.set(-5, -2, 4);
    scene.add(fillLight);

    const rimLight = new THREE.DirectionalLight(0xb89355, 0.8);
    rimLight.position.set(0, 5, -3);
    scene.add(rimLight);

    // 3. Procedural Material Textures
    function createWoodTexture() {
      const c = document.createElement('canvas');
      c.width = 512;
      c.height = 512;
      const ctx = c.getContext('2d');
      // Warm walnut base
      const grad = ctx.createLinearGradient(0, 0, 512, 512);
      grad.addColorStop(0, '#6e4726');
      grad.addColorStop(0.5, '#56351a');
      grad.addColorStop(1, '#432810');
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, 512, 512);

      // Fine grain streaks
      ctx.fillStyle = 'rgba(28, 15, 6, 0.18)';
      for (let i = 0; i < 512; i += 3) {
        const offset = Math.sin(i * 0.05) * 8;
        ctx.fillRect(0, i + offset, 512, 1.5);
      }
      // Growth rings & wood rays
      ctx.strokeStyle = 'rgba(235, 185, 135, 0.08)';
      ctx.lineWidth = 1;
      for (let j = 0; j < 15; j++) {
        ctx.beginPath();
        ctx.arc(256, 256, 30 + j * 24, 0, Math.PI * 2);
        ctx.stroke();
      }
      const tex = new THREE.CanvasTexture(c);
      tex.wrapS = THREE.RepeatWrapping;
      tex.wrapT = THREE.RepeatWrapping;
      return tex;
    }

    function createMarbleTexture() {
      const c = document.createElement('canvas');
      c.width = 512;
      c.height = 512;
      const ctx = c.getContext('2d');
      // Calacatta ivory white base
      ctx.fillStyle = '#faf9f6';
      ctx.fillRect(0, 0, 512, 512);

      // Soft warm grey & brass veins
      ctx.lineWidth = 2.5;
      ctx.strokeStyle = 'rgba(120, 115, 105, 0.25)';
      ctx.beginPath();
      ctx.moveTo(30, 0);
      ctx.bezierCurveTo(150, 180, 220, 120, 480, 512);
      ctx.stroke();

      ctx.lineWidth = 1.2;
      ctx.strokeStyle = 'rgba(184, 147, 85, 0.35)';
      ctx.beginPath();
      ctx.moveTo(10, 80);
      ctx.bezierCurveTo(200, 240, 310, 290, 500, 420);
      ctx.stroke();

      ctx.lineWidth = 0.8;
      ctx.strokeStyle = 'rgba(90, 95, 105, 0.2)';
      ctx.beginPath();
      ctx.moveTo(300, 0);
      ctx.bezierCurveTo(280, 200, 140, 380, 80, 512);
      ctx.stroke();

      return new THREE.CanvasTexture(c);
    }

    // 4. Material Objects (Group of Architectural Material Samples)
    const materialsGroup = new THREE.Group();
    scene.add(materialsGroup);

    // Slab 1: Natural Walnut Woodgrain
    const woodGeo = new THREE.BoxGeometry(1.5, 2.1, 0.1);
    const woodMat = new THREE.MeshStandardMaterial({
      map: createWoodTexture(),
      roughness: 0.45,
      metalness: 0.05
    });
    const woodSlab = new THREE.Mesh(woodGeo, woodMat);
    woodSlab.position.set(-1.25, 0.1, 0.2);
    woodSlab.rotation.set(-0.15, 0.28, -0.08);
    woodSlab.castShadow = true;
    woodSlab.receiveShadow = true;
    materialsGroup.add(woodSlab);

    // Slab 2: Calacatta Marble & Vitrified Stone
    const marbleGeo = new THREE.BoxGeometry(1.6, 2.2, 0.12);
    const marbleMat = new THREE.MeshStandardMaterial({
      map: createMarbleTexture(),
      roughness: 0.15,
      metalness: 0.1
    });
    const marbleSlab = new THREE.Mesh(marbleGeo, marbleMat);
    marbleSlab.position.set(0.65, 0.25, -0.3);
    marbleSlab.rotation.set(-0.1, -0.25, 0.05);
    marbleSlab.castShadow = true;
    marbleSlab.receiveShadow = true;
    materialsGroup.add(marbleSlab);

    // Slab 3: Brushed Champagne Brass Architectural Trim
    const brassGeo = new THREE.BoxGeometry(0.35, 2.4, 0.14);
    const brassMat = new THREE.MeshStandardMaterial({
      color: 0xc8a666,
      roughness: 0.25,
      metalness: 0.85
    });
    const brassTrim = new THREE.Mesh(brassGeo, brassMat);
    brassTrim.position.set(-0.25, -0.2, 0.65);
    brassTrim.rotation.set(-0.12, 0.1, -0.05);
    brassTrim.castShadow = true;
    materialsGroup.add(brassTrim);

    // Slab 4: Frosted Fluted Architectural Glass
    const glassGeo = new THREE.BoxGeometry(1.2, 1.8, 0.08);
    const glassMat = new THREE.MeshPhysicalMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.72,
      roughness: 0.2,
      transmission: 0.85,
      ior: 1.5,
      thickness: 0.4
    });
    const glassSlab = new THREE.Mesh(glassGeo, glassMat);
    glassSlab.position.set(1.4, -0.4, 0.5);
    glassSlab.rotation.set(-0.05, -0.35, 0.08);
    glassSlab.castShadow = true;
    materialsGroup.add(glassSlab);

    // Slab 5: Deep Forest Green Matte Joinery Fascia
    const greenGeo = new THREE.BoxGeometry(1.1, 1.5, 0.09);
    const greenMat = new THREE.MeshStandardMaterial({
      color: 0x1b4931,
      roughness: 0.5,
      metalness: 0.1
    });
    const greenSlab = new THREE.Mesh(greenGeo, greenMat);
    greenSlab.position.set(-1.8, -0.65, -0.2);
    greenSlab.rotation.set(0.1, 0.35, -0.15);
    greenSlab.castShadow = true;
    materialsGroup.add(greenSlab);

    // 5. Interactive Mouse Parallax
    let mouseX = 0;
    let mouseY = 0;
    let targetX = 0;
    let targetY = 0;

    function onMouseMove(event) {
      const rect = container.getBoundingClientRect();
      const x = event.clientX - rect.left;
      const y = event.clientY - rect.top;
      mouseX = (x / rect.width - 0.5) * 2;
      mouseY = (y / rect.height - 0.5) * 2;
    }

    function onTouchMove(event) {
      if (event.touches && event.touches.length > 0) {
        const rect = container.getBoundingClientRect();
        const touch = event.touches[0];
        const x = touch.clientX - rect.left;
        const y = touch.clientY - rect.top;
        mouseX = (x / rect.width - 0.5) * 2;
        mouseY = (y / rect.height - 0.5) * 2;
      }
    }

    if (!prefersReducedMotion) {
      container.addEventListener('mousemove', onMouseMove, { passive: true });
      container.addEventListener('touchmove', onTouchMove, { passive: true });
      container.addEventListener('touchstart', onTouchMove, { passive: true });
    }

    // 6. Animation Loop / Static Render
    if (prefersReducedMotion) {
      // Clean, static architectural render without continuous animation
      materialsGroup.rotation.y = 0.15;
      materialsGroup.rotation.x = -0.08;
      renderer.render(scene, camera);
    } else {
      let clock = new THREE.Clock();
      let isVisible = true;
      let animFrameId = null;

      document.addEventListener('visibilitychange', function () {
        isVisible = !document.hidden;
      });

      function animate() {
        animFrameId = requestAnimationFrame(animate);
        if (!isVisible) return;

        const elapsed = clock.getElapsedTime();

        // Smooth subtle interpolation towards cursor
        targetX += (mouseX * 0.25 - targetX) * 0.05;
        targetY += (mouseY * 0.2 - targetY) * 0.05;

        materialsGroup.rotation.y = targetX * 0.5 + Math.sin(elapsed * 0.4) * 0.02;
        materialsGroup.rotation.x = -targetY * 0.3 + Math.cos(elapsed * 0.3) * 0.015;

        // Subtle, dignified architectural floating bob
        woodSlab.position.y = 0.1 + Math.sin(elapsed * 0.6) * 0.025;
        marbleSlab.position.y = 0.25 + Math.cos(elapsed * 0.5) * 0.025;
        brassTrim.position.y = -0.2 + Math.sin(elapsed * 0.8) * 0.03;
        glassSlab.position.y = -0.4 + Math.cos(elapsed * 0.7) * 0.02;
        greenSlab.position.y = -0.65 + Math.sin(elapsed * 0.5) * 0.025;

        renderer.render(scene, camera);
      }
      animate();
    }

    // 7. Responsive Resizing
    function onResize() {
      if (!container) return;
      const w = container.clientWidth;
      const h = container.clientHeight || 340;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
      if (prefersReducedMotion) {
        renderer.render(scene, camera);
      }
    }
    window.addEventListener('resize', onResize);
  }

  // Tilt Depth Interaction for Material Cards (Restrained Architectural Elevation)
  function init3DCards() {
    const prefersReducedMotion = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReducedMotion) return;

    const cards = document.querySelectorAll('.card-3d-interactive');
    cards.forEach(card => {
      card.addEventListener('mousemove', function (e) {
        const rect = card.getBoundingClientRect();
        const x = e.clientX - rect.left;
        const y = e.clientY - rect.top;
        const centerX = rect.width / 2;
        const centerY = rect.height / 2;
        const rotateX = ((y - centerY) / centerY) * -3.0;
        const rotateY = ((x - centerX) / centerX) * 3.0;

        card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-2px)`;
      });

      card.addEventListener('mouseleave', function () {
        card.style.transform = 'perspective(1000px) rotateX(0deg) rotateY(0deg) translateY(0px)';
      });
    });
  }

  document.addEventListener('DOMContentLoaded', function () {
    init3DHero();
    init3DCards();
  });
})();
