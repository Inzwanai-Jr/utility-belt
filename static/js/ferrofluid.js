/**
 * Ferrofluid Background Effect - Vanilla Three.js
 * Magnetic fluid simulation with interactive magnets
 * No React dependency - works in any HTML page
 */
(function() {
  'use strict';

  function log(...args) {
    console.log('[FerrofluidBG]', ...args);
  }
  function logError(...args) {
    console.error('[FerrofluidBG]', ...args);
  }

  log('Script loaded, Three.js available:', typeof THREE !== 'undefined');

  // Configuration for spikey/metallic ferrofluid
  const CONFIG = {
    // Color gradient: base -> mid -> tip (metallic chrome/silver)
    colors: [0x3a3f4a, 0x9ca3af, 0xf3f4f6],
    spikeHeight: 1.8,
    sharpness: 3.8,
    tilt: 48,
    magnets: 3,
    mouseInteraction: true,
    clickPulse: true,
    brightness: 1.3,
    scale: 2.4,
    turbulence: 1.6,
    fluidity: 0.5,
    speed: 0.35,
    magnetism: 1.4,
    variation: 0.3,
    flowDirection: 'down',
    mouseStrength: 0.6,
    mouseRadius: 0.18,
    intro: true,
    lightMode: false
  };

  let scene, camera, renderer, material, mesh, clock;
  let mouse = { x: 0, y: 0, clicked: false };
  let magnets = [];
  let container;
  let animationId;

  // Vertex shader - deforms sphere based on noise and magnetic fields
  const vertexShader = `
    uniform float uTime;
    uniform float uSpikeHeight;
    uniform float uSharpness;
    uniform float uTurbulence;
    uniform float uScale;
    uniform float uSpeed;
    uniform float uVariation;
    uniform vec2 uMouse;
    uniform float uMouseStrength;
    uniform float uMouseRadius;
    uniform bool uMouseInteraction;
    uniform bool uMouseClicked;
    uniform vec3 uMagnetPositions[4];
    uniform float uMagnetism;
    uniform float uFlowDirection;

    varying vec3 vNormal;
    varying vec3 vWorldPosition;
    varying float vDisplacement;

    // Simplex 3D noise
    vec3 mod289(vec3 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 mod289(vec4 x) { return x - floor(x * (1.0 / 289.0)) * 289.0; }
    vec4 permute(vec4 x) { return mod289(((x * 34.0) + 1.0) * x); }
    vec4 taylorInvSqrt(vec4 r) { return 1.79284291400159 - 0.85373472095314 * r; }

    float snoise(vec3 v) {
      const vec2 C = vec2(1.0/6.0, 1.0/3.0);
      const vec4 D = vec4(0.0, 0.5, 1.0, 2.0);
      vec3 i = floor(v + dot(v, C.yyy));
      vec3 x0 = v - i + dot(i, C.xxx);
      vec3 g = step(x0.yzx, x0.xyz);
      vec3 l = 1.0 - g;
      vec3 i1 = min(g.xyz, l.zxy);
      vec3 i2 = max(g.xyz, l.zxy);
      vec3 x1 = x0 - i1 + C.xxx;
      vec3 x2 = x0 - i2 + C.yyy;
      vec3 x3 = x0 - D.yyy;
      i = mod289(i);
      vec4 p = permute(permute(permute(
        i.z + vec4(0.0, i1.z, i2.z, 1.0))
        + i.y + vec4(0.0, i1.y, i2.y, 1.0))
        + i.x + vec4(0.0, i1.x, i2.x, 1.0));
      float n_ = 1.0/7.0;
      vec3 ns = n_ * D.wyz - D.xzx;
      vec4 j = p - 49.0 * floor(p * ns.z * ns.z);
      vec4 x_ = floor(j * ns.z);
      vec4 y_ = floor(j - 7.0 * x_);
      vec4 x = x_ * ns.x + ns.yyyy;
      vec4 y = y_ * ns.x + ns.yyyy;
      vec4 h = 1.0 - abs(x) - abs(y);
      vec4 b0 = vec4(x.xy, y.xy);
      vec4 b1 = vec4(x.zw, y.zw);
      vec4 s0 = floor(b0) * 2.0 + 1.0;
      vec4 s1 = floor(b1) * 2.0 + 1.0;
      vec4 sh = -step(h, vec4(0.0));
      vec4 a0 = b0.xzyw + s0.xzyw * sh.xxyy;
      vec4 a1 = b1.xzyw + s1.xzyw * sh.zzww;
      vec3 p0 = vec3(a0.xy, h.x);
      vec3 p1 = vec3(a0.zw, h.y);
      vec3 p2 = vec3(a1.xy, h.z);
      vec3 p3 = vec3(a1.zw, h.w);
      vec4 norm = taylorInvSqrt(vec4(dot(p0,p0), dot(p1,p1), dot(p2,p2), dot(p3,p3)));
      p0 *= norm.x; p1 *= norm.y; p2 *= norm.z; p3 *= norm.w;
      vec4 m = max(0.6 - vec4(dot(x0,x0), dot(x1,x1), dot(x2,x2), dot(x3,x3)), 0.0);
      m = m * m;
      return 42.0 * dot(m*m, vec4(dot(p0,x0), dot(p1,x1), dot(p2,x2), dot(p3,x3)));
    }

    // FBM noise for more organic look
    float fbm(vec3 p) {
      float value = 0.0;
      float amplitude = 0.5;
      for (int i = 0; i < 5; i++) {
        value += amplitude * snoise(p);
        p *= 2.0;
        amplitude *= 0.5;
      }
      return value;
    }

    void main() {
      vNormal = normalize(normalMatrix * normal);
      vec4 worldPos = modelMatrix * vec4(position, 1.0);
      vWorldPosition = worldPos.xyz;

      // Base noise displacement - ridge noise for spikey shapes
      vec3 noisePos = position * uScale + uTime * uSpeed * 0.1;
      float noise = fbm(noisePos);

      // Ridge noise for sharp spikes (abs for ridges)
      float ridgeNoise = 0.0;
      float amp = 0.5;
      vec3 rPos = noisePos;
      for (int i = 0; i < 3; i++) {
        float n = abs(snoise(rPos));
        n = 1.0 - n; // Invert for ridges
        ridgeNoise += amp * n;
        rPos *= 2.0;
        amp *= 0.5;
      }

      // Variation adds randomness to spike formation
      float variation = uVariation * snoise(noisePos * 3.14 + uTime * 0.1);

      // Magnetic field from magnets
      float magneticField = 0.0;
      for (int i = 0; i < 4; i++) {
        vec3 toMagnet = uMagnetPositions[i] - worldPos.xyz;
        float dist = length(toMagnet);
        if (dist > 0.001) {
          // Inverse square with falloff for more natural magnetic field
          magneticField += uMagnetism * (1.0 / (dist * dist * 0.3 + 0.1));
        }
      }

      // Mouse interaction
      float mouseField = 0.0;
      if (uMouseInteraction) {
        vec3 mouseWorld = vec3(uMouse.x * 2.0 - 1.0, 1.0 - uMouse.y * 2.0, 0.0) * 2.5;
        float mouseDist = length(worldPos.xyz - mouseWorld);
        if (mouseDist > 0.001) {
          mouseField = uMouseStrength / (mouseDist * mouseDist * uMouseRadius + 0.05);
          if (uMouseClicked) {
            mouseField *= 4.0; // Stronger click pulse
          }
        }
      }

      // Flow direction
      float flow = position.y * uFlowDirection * 0.4;

      // Total displacement - combine noise types for complex spikes
      float baseDisplacement = noise * uTurbulence * 0.7 + ridgeNoise * uTurbulence * 0.3;
      float displacement = baseDisplacement
        + magneticField * uSpikeHeight
        + mouseField * uSpikeHeight
        + flow
        + variation * 0.2;

      // Sharpness with smoothstep for cleaner spikes
      float sharp = uSharpness;
      displacement = sign(displacement) * pow(abs(displacement), sharp);

      // Clamp extreme displacements
      displacement = clamp(displacement, -2.5, 2.5);

      vDisplacement = displacement;

      vec3 newPosition = position + normal * displacement * uSpikeHeight;
      vec4 mvPosition = viewMatrix * vec4(newPosition, 1.0);
      gl_Position = projectionMatrix * mvPosition;
    }
  `;

  // Fragment shader - sophisticated metallic/chrome ferrofluid
  const fragmentShader = `
    uniform float uTime;
    uniform vec3 uColors[3];
    uniform float uBrightness;
    uniform float uSharpness;
    uniform bool uLightMode;

    varying vec3 vNormal;
    varying vec3 vWorldPosition;
    varying float vDisplacement;

    // Fresnel effect
    float fresnel(vec3 viewDir, vec3 normal, float power) {
      return pow(1.0 - max(dot(viewDir, normal), 0.0), power);
    }

    // Environment reflection approximation
    vec3 reflectVec(vec3 v, vec3 n) {
      return reflect(-v, n);
    }

    // Pseudo-environment map for chrome reflections
    vec3 environmentColor(vec3 reflectDir) {
      // Simulate HDRI environment with procedural sky/ground
      float horizon = smoothstep(-0.2, 0.3, reflectDir.y);
      vec3 skyColor = mix(vec3(0.15, 0.2, 0.35), vec3(0.6, 0.7, 0.9), horizon);
      vec3 groundColor = vec3(0.05, 0.05, 0.08);
      vec3 envColor = mix(groundColor, skyColor, horizon);

      // Add "windows" / light sources
      float sun = pow(max(dot(reflectDir, normalize(vec3(0.3, 0.8, 0.4))), 0.0), 128.0);
      float light1 = pow(max(dot(reflectDir, normalize(vec3(-0.5, 0.3, 0.7))), 0.0), 64.0);
      envColor += vec3(1.0, 0.95, 0.85) * (sun * 2.0 + light1 * 1.0);

      return envColor;
    }

    // GGX distribution for metallic roughness
    float ggxDistribution(float nDotH, float roughness) {
      float a = roughness * roughness;
      float a2 = a * a;
      float denom = nDotH * nDotH * (a2 - 1.0) + 1.0;
      return a2 / (3.14159 * denom * denom);
    }

    void main() {
      vec3 viewDir = normalize(cameraPosition - vWorldPosition);
      vec3 normal = normalize(vNormal);

      // Base color from displacement with gradient
      float dispNorm = smoothstep(-1.2, 1.2, vDisplacement);
      vec3 baseColor = mix(uColors[0], uColors[1], dispNorm);
      baseColor = mix(baseColor, uColors[2], pow(dispNorm, 2.5));

      // Add subtle noise variation to base color
      baseColor += sin(vWorldPosition * 8.0 + uTime * 0.3) * 0.015;

      // Reflection vector for environment
      vec3 reflectDir = reflectVec(viewDir, normal);
      vec3 envColor = environmentColor(reflectDir);

      // Metallic material properties
      float roughness = mix(0.05, 0.25, smoothstep(-0.5, 1.5, vDisplacement));
      float metallic = 0.95;

      // Fresnel for dielectric/metallic blend
      float F0 = 0.04;
      float fresnelTerm = F0 + (1.0 - F0) * fresnel(viewDir, normal, 5.0);

      // Chrome-like fresnel (metals have colored fresnel)
      vec3 fresnelColor = mix(baseColor * 0.3, vec3(1.0), fresnelTerm) * metallic;

      // Specular highlights - multiple lobes for rich metallic look
      vec3 halfDir = normalize(viewDir + vec3(0.0, 0.0, 1.0)); // Main light from top
      float nDotH = max(dot(normal, halfDir), 0.0);
      float spec1 = ggxDistribution(nDotH, roughness * 0.6);

      // Secondary highlight from side
      vec3 halfDir2 = normalize(viewDir + normalize(vec3(0.8, 0.3, 0.4)));
      float nDotH2 = max(dot(normal, halfDir2), 0.0);
      float spec2 = ggxDistribution(nDotH2, roughness * 1.2) * 0.4;

      // Anisotropic streak highlight (liquid metal streaks)
      vec3 tangent = normalize(cross(normal, vec3(0.0, 1.0, 0.0)));
      vec3 bitangent = cross(normal, tangent);
      float anisoDir = dot(reflectDir, tangent);
      float aniso = pow(max(anisoDir * anisoDir, 0.0), 32.0) * 0.3;

      // Rim light for edge definition
      float rim = fresnel(viewDir, normal, 4.0);
      vec3 rimColor = envColor * rim * 0.8;

      // Combine everything
      vec3 specular = vec3(1.0) * (spec1 + spec2) * (1.0 + fresnelTerm * 2.0);
      vec3 anisotropic = vec3(1.0, 0.98, 0.95) * aniso;

      // Base metallic reflection
      vec3 reflection = mix(baseColor, envColor, metallic * 0.85);

      // Final composition
      vec3 color = reflection * uBrightness
        + specular * 1.2
        + anisotropic
        + rimColor
        + fresnelColor * 0.5;

      // Subtle iridescence on spikes
      float iridescence = sin(dispNorm * 12.0 + vWorldPosition.y * 20.0) * 0.04;
      color += vec3(iridescence, iridescence * 0.8, iridescence * 0.6);

      // Dark mode adjustment - deeper blacks for dark theme
      if (!uLightMode) {
        color = color * 0.7 + vec3(0.02);
      }

      // Alpha based on viewing angle (fade edges)
      float alpha = smoothstep(0.0, 0.25, max(dot(viewDir, normal), 0.0));
      alpha *= 0.95; // Slightly transparent for depth

      gl_FragColor = vec4(color, alpha);
    }
  `;

  function init() {
    try {
      log('Initializing ferrofluid effect...');

      container = document.getElementById('ferrofluid-bg');
      if (!container) {
        log('Creating container...');
        container = document.createElement('div');
        container.id = 'ferrofluid-bg';
        container.style.cssText = `
          position: fixed;
          top: 0; left: 0; width: 100%; height: 100%;
          pointer-events: none;
          z-index: -1;
          overflow: hidden;
        `;
        document.body.prepend(container);
      }
      log('Container ready:', container);

      // Check WebGL support
      const canvas = document.createElement('canvas');
      const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl');
      if (!gl) {
        logError('WebGL not supported');
        return;
      }
      log('WebGL supported');

      // Scene
      scene = new THREE.Scene();

      // Camera
      camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 100);
      camera.position.z = 3.5;

      // Renderer
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
      renderer.setClearColor(0x000000, 0);
      container.appendChild(renderer.domElement);
      log('Renderer created, canvas:', renderer.domElement);

      // Clock
      clock = new THREE.Clock();

      // Geometry - high poly sphere for smooth deformation
      const geometry = new THREE.IcosahedronGeometry(1.2, 64);

      // Material with custom shaders
      log('Creating shader material...');
      material = new THREE.ShaderMaterial({
        vertexShader: vertexShader,
        fragmentShader: fragmentShader,
        uniforms: {
          uTime: { value: 0 },
          uSpikeHeight: { value: CONFIG.spikeHeight },
          uSharpness: { value: CONFIG.sharpness },
          uTurbulence: { value: CONFIG.turbulence },
          uScale: { value: CONFIG.scale },
          uSpeed: { value: CONFIG.speed },
          uVariation: { value: CONFIG.variation },
          uMouse: { value: new THREE.Vector2(0.5, 0.5) },
          uMouseStrength: { value: CONFIG.mouseStrength },
          uMouseRadius: { value: CONFIG.mouseRadius },
          uMouseInteraction: { value: CONFIG.mouseInteraction },
        uMouseClicked: { value: false },
        uMagnetPositions: { value: [] },
        uMagnetism: { value: CONFIG.magnetism },
        uFlowDirection: { value: CONFIG.flowDirection === 'down' ? -1.0 : 1.0 },
        uColors: { value: CONFIG.colors.map(c => new THREE.Color(c)) },
        uBrightness: { value: CONFIG.brightness },
        uLightMode: { value: CONFIG.lightMode },
      },
      transparent: true,
      depthWrite: false,
    });

    // Pre-calculate magnet positions in a circle
    for (let i = 0; i < CONFIG.magnets; i++) {
      const angle = (i / CONFIG.magnets) * Math.PI * 2;
      const radius = 1.8;
      magnets.push(new THREE.Vector3(
        Math.cos(angle) * radius,
        Math.sin(angle) * radius,
        0
      ));
    }
    material.uniforms.uMagnetPositions.value = magnets;

    mesh = new THREE.Mesh(geometry, material);
    scene.add(mesh);
    log('Mesh added to scene');

    // Event listeners
    if (CONFIG.mouseInteraction) {
      window.addEventListener('mousemove', onMouseMove);
      window.addEventListener('mousedown', () => { mouse.clicked = true; });
      window.addEventListener('mouseup', () => { mouse.clicked = false; });
      window.addEventListener('touchmove', onTouchMove, { passive: true });
      window.addEventListener('touchstart', () => { mouse.clicked = true; });
      window.addEventListener('touchend', () => { mouse.clicked = false; });
    }

    window.addEventListener('resize', onResize);

    // Intro animation
    if (CONFIG.intro) {
      animateIntro();
    } else {
      animate();
    }
    log('Animation started');
    } catch (err) {
      logError('Init failed:', err);
    }
  }

  function onMouseMove(e) {
    mouse.x = e.clientX / window.innerWidth;
    mouse.y = e.clientY / window.innerHeight;
  }

  function onTouchMove(e) {
    if (e.touches.length > 0) {
      mouse.x = e.touches[0].clientX / window.innerWidth;
      mouse.y = e.touches[0].clientY / window.innerHeight;
    }
  }

  function onResize() {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
  }

  function animateIntro() {
    try {
      const startTime = clock.getElapsedTime();
      const duration = 2.5;

      function introFrame() {
        try {
          const elapsed = clock.getElapsedTime() - startTime;
          const progress = Math.min(elapsed / duration, 1.0);
          const eased = 1 - Math.pow(1 - progress, 3); // easeOutCubic

          material.uniforms.uSpikeHeight.value = CONFIG.spikeHeight * eased;
          material.uniforms.uBrightness.value = CONFIG.brightness * eased;
          material.uniforms.uScale.value = 0.5 + CONFIG.scale * 0.5 * eased;

          render();

          if (progress < 1) {
            animationId = requestAnimationFrame(introFrame);
          } else {
            animate();
          }
        } catch (err) {
          logError('Intro frame error:', err);
        }
      }
      introFrame();
    } catch (err) {
      logError('animateIntro error:', err);
    }
  }

  function animate() {
    try {
      const delta = clock.getDelta();
      const elapsed = clock.getElapsedTime();

      // Rotate magnets slowly
      magnets.forEach((m, i) => {
        const angle = elapsed * 0.15 + (i / CONFIG.magnets) * Math.PI * 2;
        const radius = 1.8 + Math.sin(elapsed * 0.5 + i) * 0.3;
        m.x = Math.cos(angle) * radius;
        m.y = Math.sin(angle) * radius;
      });
      material.uniforms.uMagnetPositions.value = magnets;

      // Update uniforms
      material.uniforms.uTime.value = elapsed;
      material.uniforms.uMouse.value.set(mouse.x, mouse.y);
      material.uniforms.uMouseClicked.value = mouse.clicked;

      render();
      animationId = requestAnimationFrame(animate);
    } catch (err) {
      logError('animate error:', err);
    }
  }

  function render() {
    try {
      renderer.render(scene, camera);
    } catch (err) {
      logError('render error:', err);
    }
  }

  // Public API for cleanup
  window.FerrofluidBG = {
    destroy() {
      if (animationId) cancelAnimationFrame(animationId);
      window.removeEventListener('mousemove', onMouseMove);
      window.removeEventListener('mousedown', null);
      window.removeEventListener('mouseup', null);
      window.removeEventListener('touchmove', onTouchMove);
      window.removeEventListener('touchstart', null);
      window.removeEventListener('touchend', null);
      window.removeEventListener('resize', onResize);
      if (renderer) {
        renderer.dispose();
        if (container && renderer.domElement) {
          container.removeChild(renderer.domElement);
        }
      }
      if (material) material.dispose();
      if (mesh && mesh.geometry) mesh.geometry.dispose();
    },
    setLightMode(enabled) {
      CONFIG.lightMode = enabled;
      material.uniforms.uLightMode.value = enabled;
    },
    setConfig(key, value) {
      if (CONFIG.hasOwnProperty(key)) {
        CONFIG[key] = value;
        if (material && material.uniforms.hasOwnProperty('u' + key.charAt(0).toUpperCase() + key.slice(1))) {
          material.uniforms['u' + key.charAt(0).toUpperCase() + key.slice(1)].value = value;
        }
      }
    }
  };

  // Wait for Three.js to load
  function start() {
    if (typeof THREE !== 'undefined') {
      log('Three.js already loaded, initializing...');
      init();
    } else {
      // Load Three.js from CDN
      log('Loading Three.js from CDN...');
      const script = document.createElement('script');
      script.src = 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.min.js';
      script.onload = () => {
        log('Three.js loaded');
        init();
      };
      script.onerror = (err) => {
        logError('Failed to load Three.js:', err);
      };
      document.head.appendChild(script);
    }
  }

  // If document is already ready, start immediately
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start);
  } else {
    start();
  }
})();