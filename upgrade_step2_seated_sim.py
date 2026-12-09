"""Implement Mode A: True Passenger First-Person Seated 3D Simulator in seat_map_page.py."""
import re
from pathlib import Path

path = Path("air-seat-project/seat_map_page.py")
content = path.read_text(encoding="utf-8")

# Let's inspect bottom bar buttons in HTML
old_bottom_bar = """  <!-- Bottom Navigation & View Angles in VR -->
  <div class="vr-bottom-bar">
    <button class="vr-nav-btn" onclick="navigateSeat(-1)">‹ 이전 좌석 (<span id="prev-seat-lbl">1D</span>)</button>
    <button class="vr-nav-btn primary" onclick="setVrCameraAngle('front')">👀 정면 IFE 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('window')">🪟 옆 창문 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('legroom')">📐 레그룸/무릎</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('bed')" id="btn-bed-mode">🛋️ 침대 모드</button>
    <button class="vr-nav-btn" onclick="navigateSeat(1)">다음 좌석 (<span id="next-seat-lbl">2B</span>) ›</button>
  </div>"""

new_bottom_bar = """  <!-- Bottom Navigation & 1인칭 인터랙션 컨트롤러 in VR -->
  <div class="vr-bottom-bar">
    <button class="vr-nav-btn" onclick="navigateSeat(-1)">‹ 이전 좌석 (<span id="prev-seat-lbl">1D</span>)</button>
    <button class="vr-nav-btn primary" onclick="setVrCameraAngle('front')">👀 정면 IFE 뷰</button>
    <button class="vr-nav-btn" onclick="toggleTrayTable()" id="btn-tray-toggle">🍽️ 트레이 펴기/접기</button>
    <button class="vr-nav-btn" onclick="toggleIfeMode()" id="btn-ife-toggle">📺 IFE 맵/영화 전환</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('window')">🪟 옆 창문·하늘 뷰</button>
    <button class="vr-nav-btn" onclick="setVrCameraAngle('legroom')">📐 무릎 레그룸 뷰</button>
    <button class="vr-nav-btn" onclick="navigateSeat(1)">다음 좌석 (<span id="next-seat-lbl">2B</span>) ›</button>
  </div>"""

content = content.replace(old_bottom_bar, new_bottom_bar)

# Now let's inspect Three.js simulation script in seat_map_page.py
# We will create the rich 3D Seated Passenger Simulator
seated_script = """// =========================================================================
// [Mode A] True Passenger First-Person Seated 3D Engine (착석 눈높이 1.15m 실측)
// =========================================================================
let vrScene, vrCamera, vrRenderer, vrSphere;
let seatBackGroup, trayTableMesh, ifeScreenMesh, windowWallGroup, armrestsGroup;
let vrYaw = 0, vrPitch = -0.05, vrFov = 75;
let isVrDragging = false, vrStartX = 0, vrStartY = 0;
let amenitiesVisible = true;
let isTrayOpen = false, ifeMode = 'map';
let ifeCanvas, ifeCtx, ifeTexture;
const texLoader = new THREE.TextureLoader();

function createIfeCanvasTexture() {
  ifeCanvas = document.createElement('canvas');
  ifeCanvas.width = 1024;
  ifeCanvas.height = 640;
  ifeCtx = ifeCanvas.getContext('2d');
  updateIfeCanvas();
  ifeTexture = new THREE.CanvasTexture(ifeCanvas);
  ifeTexture.encoding = THREE.sRGBEncoding;
  return ifeTexture;
}

function updateIfeCanvas() {
  if (!ifeCtx) return;
  const ctx = ifeCtx;
  const w = 1024, h = 640;

  if (ifeMode === 'map') {
    // Flight Map Screen
    ctx.fillStyle = '#061325';
    ctx.fillRect(0, 0, w, h);

    // Top Header
    ctx.fillStyle = '#0F2744';
    ctx.fillRect(0, 0, w, 70);
    ctx.fillStyle = '#38BDF8';
    ctx.font = 'bold 26px sans-serif';
    ctx.fillText('✈️ FLIGHT IN-AIR MOVING MAP · B777-300ER', 30, 45);
    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 24px sans-serif';
    ctx.fillText('ICN ➔ JFK', w - 160, 45);

    // Grid lines
    ctx.strokeStyle = 'rgba(56, 189, 248, 0.15)';
    ctx.lineWidth = 1;
    for (let x = 0; x < w; x += 80) { ctx.beginPath(); ctx.moveTo(x, 70); ctx.lineTo(x, h - 100); ctx.stroke(); }
    for (let y = 70; y < h - 100; y += 60) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke(); }

    // Flight Path Arc
    ctx.strokeStyle = '#FBBF24';
    ctx.lineWidth = 4;
    ctx.setLineDash([8, 8]);
    ctx.beginPath();
    ctx.moveTo(150, 380);
    ctx.quadraticCurveTo(512, 160, 870, 320);
    ctx.stroke();
    ctx.setLineDash([]);

    // Plane Icon
    ctx.fillStyle = '#FFFFFF';
    ctx.font = '36px sans-serif';
    ctx.fillText('✈️', 500, 240);

    // Bottom Flight Stats Bar
    ctx.fillStyle = '#0B1A2E';
    ctx.fillRect(0, h - 110, w, 110);
    ctx.fillStyle = '#94A3B8';
    ctx.font = '18px sans-serif';
    ctx.fillText('비행 고도 (ALTITUDE)', 50, h - 70);
    ctx.fillText('대지 속도 (GROUND SPEED)', 280, h - 70);
    ctx.fillText('바깥 기온 (TEMP)', 560, h - 70);
    ctx.fillText('남은 비행 시간 (TIME REMAINING)', 760, h - 70);

    ctx.fillStyle = '#FFFFFF';
    ctx.font = 'bold 28px sans-serif';
    ctx.fillText('37,000 FT', 50, h - 30);
    ctx.fillText('915 KM/H (570 MPH)', 280, h - 30);
    ctx.fillText('-54 °C', 560, h - 30);
    ctx.fillStyle = '#38BDF8';
    ctx.fillText('03 HR 45 MIN', 760, h - 30);
  } else {
    // In-flight Movie / Entertainment Screen
    ctx.fillStyle = '#0A0A0A';
    ctx.fillRect(0, 0, w, h);
    ctx.fillStyle = '#E11D48';
    ctx.fillRect(0, 0, w, 60);
    ctx.fillStyle = '#FFF';
    ctx.font = 'bold 24px sans-serif';
    ctx.fillText('🎬 IN-FLIGHT ENTERTAINMENT · CINEMA HD', 30, 40);

    // Movie Poster Placeholder
    ctx.fillStyle = '#1E293B';
    ctx.fillRect(60, 100, 340, 460);
    ctx.fillStyle = '#F8FAFC';
    ctx.font = 'bold 32px sans-serif';
    ctx.fillText('TOP GUN: MAVERICK', 440, 160);
    ctx.font = '22px sans-serif';
    ctx.fillStyle = '#94A3B8';
    ctx.fillText('2022 · 액션/드라마 · 130분 · 한국어 자막', 440, 205);
    ctx.fillStyle = '#CBD5E1';
    ctx.font = '20px sans-serif';
    ctx.fillText('최고의 파일럿 매버릭과 젊은 팀원들의 한계를 넘는 비행.', 440, 260);

    // Play Button
    ctx.fillStyle = '#FBBF24';
    ctx.beginPath();
    ctx.arc(600, 400, 48, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#000';
    ctx.font = 'bold 36px sans-serif';
    ctx.fillText('▶', 588, 412);
    ctx.fillStyle = '#FBBF24';
    ctx.font = 'bold 22px sans-serif';
    ctx.fillText('터치하여 재생 (HD)', 670, 408);
  }

  if (ifeTexture) ifeTexture.needsUpdate = true;
}

function buildSeatedCabinObjects() {
  // 1. Group for Front Seat Back
  seatBackGroup = new THREE.Group();

  // Seat Back Body (고급 네이비 패브릭)
  const backGeo = new THREE.BoxGeometry(0.52, 0.72, 0.12);
  const backMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.85, metalness: 0.1 });
  const backMesh = new THREE.Mesh(backGeo, backMat);
  backMesh.position.set(0, 1.16, 0);
  seatBackGroup.add(backMesh);

  // Headrest Cushion
  const headGeo = new THREE.BoxGeometry(0.38, 0.20, 0.14);
  const headMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.9 });
  const headMesh = new THREE.Mesh(headGeo, headMat);
  headMesh.position.set(0, 1.54, 0);
  seatBackGroup.add(headMesh);

  // IFE Touch Monitor Frame & Screen
  const ifeFrameGeo = new THREE.BoxGeometry(0.32, 0.22, 0.02);
  const ifeFrameMat = new THREE.MeshStandardMaterial({ color: 0x020617, roughness: 0.3, metalness: 0.8 });
  const ifeFrame = new THREE.Mesh(ifeFrameGeo, ifeFrameMat);
  ifeFrame.position.set(0, 1.28, 0.065);
  seatBackGroup.add(ifeFrame);

  // IFE Screen with dynamic canvas
  const ifeTex = createIfeCanvasTexture();
  const ifeScreenGeo = new THREE.PlaneGeometry(0.30, 0.20);
  const ifeScreenMat = new THREE.MeshBasicMaterial({ map: ifeTex });
  ifeScreenMesh = new THREE.Mesh(ifeScreenGeo, ifeScreenMat);
  ifeScreenMesh.position.set(0, 1.28, 0.076);
  seatBackGroup.add(ifeScreenMesh);

  // Folding Tray Table
  const trayGeo = new THREE.BoxGeometry(0.44, 0.025, 0.28);
  const trayMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.6, metalness: 0.2 });
  trayTableMesh = new THREE.Mesh(trayGeo, trayMat);
  // Default folded position
  trayTableMesh.position.set(0, 0.94, 0.065);
  seatBackGroup.add(trayTableMesh);

  // Safety Magazine Pocket & Lower Seatback
  const pocketGeo = new THREE.BoxGeometry(0.44, 0.28, 0.06);
  const pocketMat = new THREE.MeshStandardMaterial({ color: 0x0F172A, roughness: 0.95 });
  const pocketMesh = new THREE.Mesh(pocketGeo, pocketMat);
  pocketMesh.position.set(0, 0.68, 0.04);
  seatBackGroup.add(pocketMesh);

  // Legroom Floor Outlet (110V & USB)
  const outletGeo = new THREE.BoxGeometry(0.12, 0.06, 0.04);
  const outletMat = new THREE.MeshStandardMaterial({ color: 0x475569, metalness: 0.5 });
  const outletMesh = new THREE.Mesh(outletGeo, outletMat);
  outletMesh.position.set(0, 0.40, 0.02);
  seatBackGroup.add(outletMesh);

  vrScene.add(seatBackGroup);

  // 2. Armrests at my seat (좌우 팔걸이)
  armrestsGroup = new THREE.Group();
  const armGeo = new THREE.BoxGeometry(0.06, 0.18, 0.46);
  const armMat = new THREE.MeshStandardMaterial({ color: 0x1E293B, roughness: 0.7 });

  const armL = new THREE.Mesh(armGeo, armMat);
  armL.position.set(-0.28, 0.78, -0.05);
  armrestsGroup.add(armL);

  const armR = new THREE.Mesh(armGeo, armMat);
  armR.position.set(0.28, 0.78, -0.05);
  armrestsGroup.add(armR);

  vrScene.add(armrestsGroup);

  // 3. Aircraft Window Wall (창가석 옆 창문 & 구름 하늘 뷰)
  windowWallGroup = new THREE.Group();
  const wallGeo = new THREE.BoxGeometry(0.05, 1.8, 1.6);
  const wallMat = new THREE.MeshStandardMaterial({ color: 0xF1F5F9, roughness: 0.9 });
  const wallMesh = new THREE.Mesh(wallGeo, wallMat);
  wallMesh.position.set(-0.52, 1.15, -0.2);
  windowWallGroup.add(wallMesh);

  // Window Hole & Outer Sky Canvas
  const skyCanvas = document.createElement('canvas');
  skyCanvas.width = 512; skyCanvas.height = 512;
  const sCtx = skyCanvas.getContext('2d');
  // Gradient sky & clouds
  const grd = sCtx.createLinearGradient(0, 0, 0, 512);
  grd.addColorStop(0, '#0284C7');
  grd.addColorStop(0.5, '#38BDF8');
  grd.addColorStop(1, '#E0F2FE');
  sCtx.fillStyle = grd;
  sCtx.fillRect(0, 0, 512, 512);
  // Fluffy clouds
  sCtx.fillStyle = 'rgba(255, 255, 255, 0.85)';
  for (let i = 0; i < 6; i++) {
    sCtx.beginPath();
    sCtx.arc(100 + i * 70, 360 + (i % 2) * 30, 60, 0, Math.PI * 2);
    sCtx.fill();
  }
  const skyTex = new THREE.CanvasTexture(skyCanvas);
  skyTex.encoding = THREE.sRGBEncoding;

  const skyGeo = new THREE.PlaneGeometry(0.36, 0.52);
  const skyMat = new THREE.MeshBasicMaterial({ map: skyTex });

  // Window 1
  const win1 = new THREE.Mesh(skyGeo, skyMat);
  win1.position.set(-0.50, 1.25, -0.35);
  win1.rotation.y = Math.PI / 2;
  windowWallGroup.add(win1);

  // Window 2
  const win2 = new THREE.Mesh(skyGeo, skyMat);
  win2.position.set(-0.50, 1.25, 0.25);
  win2.rotation.y = Math.PI / 2;
  windowWallGroup.add(win2);

  vrScene.add(windowWallGroup);
}

function initVrEngine() {
  const container = document.getElementById('vr-canvas-container');
  vrScene = new THREE.Scene();
  vrCamera = new THREE.PerspectiveCamera(vrFov, window.innerWidth / window.innerHeight, 0.05, 1000);
  // 실제 탑승자 앉은 키 눈높이 1.16m
  vrCamera.position.set(0, 1.16, 0);

  vrRenderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  vrRenderer.setSize(window.innerWidth, window.innerHeight);
  vrRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  vrRenderer.outputEncoding = THREE.sRGBEncoding;
  vrRenderer.toneMapping = THREE.ACESFilmicToneMapping;
  vrRenderer.toneMappingExposure = 1.35;
  container.appendChild(vrRenderer.domElement);

  // Lighting
  const ambLight = new THREE.AmbientLight(0xFFFFFF, 0.95);
  vrScene.add(ambLight);
  const dirLight = new THREE.DirectionalLight(0xFFFBEB, 0.9);
  dirLight.position.set(1, 3, 2);
  vrScene.add(dirLight);

  // 360 Cabin Sphere (Background)
  const geo = new THREE.SphereGeometry(45, 60, 40);
  const mat = new THREE.MeshBasicMaterial({ side: THREE.BackSide, color: 0xFFFFFF });
  vrSphere = new THREE.Mesh(geo, mat);
  vrScene.add(vrSphere);

  // Build Real Seated Passenger Cabin Models
  buildSeatedCabinObjects();

  // Resize
  window.addEventListener('resize', () => {
    if (!vrRenderer || !vrCamera) return;
    vrCamera.aspect = window.innerWidth / window.innerHeight;
    vrCamera.updateProjectionMatrix();
    vrRenderer.setSize(window.innerWidth, window.innerHeight);
  });

  // Mouse Drag
  container.addEventListener('mousedown', (e) => {
    isVrDragging = true;
    vrStartX = e.clientX;
    vrStartY = e.clientY;
  });
  window.addEventListener('mousemove', (e) => {
    if (!isVrDragging) return;
    const dx = e.clientX - vrStartX;
    const dy = e.clientY - vrStartY;
    vrStartX = e.clientX;
    vrStartY = e.clientY;
    vrYaw += dx * 0.0035;
    vrPitch = Math.max(-Math.PI * 0.44, Math.min(Math.PI * 0.44, vrPitch + dy * 0.0035));
  });
  window.addEventListener('mouseup', () => { isVrDragging = false; });

  // Touch Drag
  container.addEventListener('touchstart', (e) => {
    if (e.touches.length === 1) {
      isVrDragging = true;
      vrStartX = e.touches[0].clientX;
      vrStartY = e.touches[0].clientY;
    }
  });
  window.addEventListener('touchmove', (e) => {
    if (!isVrDragging || e.touches.length !== 1) return;
    const dx = e.touches[0].clientX - vrStartX;
    const dy = e.touches[0].clientY - vrStartY;
    vrStartX = e.touches[0].clientX;
    vrStartY = e.touches[0].clientY;
    vrYaw += dx * 0.0035;
    vrPitch = Math.max(-Math.PI * 0.44, Math.min(Math.PI * 0.44, vrPitch + dy * 0.0035));
  });
  window.addEventListener('touchend', () => { isVrDragging = false; });

  // Wheel Zoom
  container.addEventListener('wheel', (e) => {
    e.preventDefault();
    vrFov = Math.max(50, Math.min(88, vrFov + e.deltaY * 0.04));
    vrCamera.fov = vrFov;
    vrCamera.updateProjectionMatrix();
  }, { passive: false });

  animateVr();
}

function animateVr() {
  requestAnimationFrame(animateVr);
  if (!document.getElementById('vr-overlay').classList.contains('active')) return;

  // Camera look target (정면은 -Z 방향)
  const target = new THREE.Vector3(
    vrCamera.position.x - Math.sin(vrYaw) * Math.cos(vrPitch) * 10,
    vrCamera.position.y + Math.sin(vrPitch) * 10,
    vrCamera.position.z - Math.cos(vrYaw) * Math.cos(vrPitch) * 10
  );
  vrCamera.lookAt(target);
  vrRenderer.render(vrScene, vrCamera);

  // Fade hotspots when looking towards back/rear
  const cosYaw = Math.cos(vrYaw);
  const hsLayer = document.getElementById('vr-hotspots-layer');
  if (hsLayer && amenitiesVisible) {
    if (cosYaw > 0.2) {
      hsLayer.style.opacity = '1';
      hsLayer.style.pointerEvents = 'auto';
    } else {
      hsLayer.style.opacity = '0.05';
      hsLayer.style.pointerEvents = 'none';
    }
  }
}

function toggleTrayTable() {
  isTrayOpen = !isTrayOpen;
  if (!trayTableMesh) return;
  if (isTrayOpen) {
    // Unfold tray down flat towards passenger
    trayTableMesh.position.set(0, 0.86, 0.16);
    trayTableMesh.rotation.x = 0;
    document.getElementById('btn-tray-toggle').textContent = '🍽️ 트레이 접기 (Fold)';
  } else {
    // Fold tray upright against seatback
    trayTableMesh.position.set(0, 0.94, 0.065);
    trayTableMesh.rotation.x = 0;
    document.getElementById('btn-tray-toggle').textContent = '🍽️ 트레이 펴기 (Unfold)';
  }
}

function toggleIfeMode() {
  ifeMode = (ifeMode === 'map') ? 'movie' : 'map';
  updateIfeCanvas();
  document.getElementById('btn-ife-toggle').textContent = (ifeMode === 'map') ? '🎬 IFE 영화 전환' : '✈️ IFE 비행맵 전환';
}

function openVrForSeat(seat) {
  selectedSeatObj = seat;
  const overlay = document.getElementById('vr-overlay');
  overlay.classList.add('active');

  // 좌석 코드 및 명확한 클래스/특징 표기
  let classDisplayName = seat.className || '좌석';
  let classSubInfo = '';
  let pitchMeters = 0.79; // Default 31"

  if (seat.classKey === 'first') {
    classDisplayName = 'Flagship First';
    classSubInfo = '180° 풀플랫 프라이빗 스위트 (피치 64")';
    pitchMeters = 1.62;
  } else if (seat.classKey === 'business') {
    classDisplayName = 'Flagship Business';
    classSubInfo = '1-2-1 역헤링본 전석 통로 풀플랫 (피치 60~61")';
    pitchMeters = 1.52;
  } else if (seat.classKey === 'peco') {
    classDisplayName = 'Premium Economy';
    classSubInfo = '2-4-2 가죽 레그레스트 시트 (피치 38")';
    pitchMeters = 0.97;
  } else if (seat.classKey === 'mextra') {
    classDisplayName = 'Main Cabin Extra';
    classSubInfo = seat.isExit ? '비상구 엑스트라 레그룸 (40"+)' : '추가 레그룸 전용 오버헤드 빈 (피치 36")';
    pitchMeters = seat.isExit ? 1.05 : 0.91;
  } else {
    classDisplayName = 'Main Cabin';
    classSubInfo = '고밀도 3-4-3 터치 IFE 스크린 (피치 31~32")';
    pitchMeters = 0.79;
  }

  const seatType = seat.isExit ? '비상구석' : (seat.isWindow ? '창가석' : (seat.isAisle ? '통로석' : '중간석'));
  document.getElementById('vr-seat-code').textContent = `${seat.code} (${classDisplayName})`;
  document.getElementById('vr-seat-class').textContent = `${classSubInfo} · ${seatType}`;

  // 실측 피치(앞좌석 거리) 실시간 반영
  if (seatBackGroup) {
    seatBackGroup.position.z = -pitchMeters;
    seatBackGroup.visible = true;
  }

  // 창가석 여부에 따른 창문 벽면 표시
  if (windowWallGroup) {
    windowWallGroup.visible = seat.isWindow && !seat.isMissingWin;
    if (seat.col === 'A') {
      windowWallGroup.position.x = 0; // Left side
      windowWallGroup.rotation.y = 0;
    } else {
      windowWallGroup.position.x = 1.04; // Right side
      windowWallGroup.rotation.y = Math.PI;
    }
  }

  // 중앙 핫스팟 태그
  const hsCenter = document.getElementById('hotspot-center-tag');
  if (hsCenter) {
    hsCenter.style.display = 'flex';
    document.getElementById('hs-seat-label').textContent = `${seat.code} (${classDisplayName})`;
  }

  // Update Neighbor Seat Buttons
  const currIdx = allSeatList.findIndex(s => s.code === seat.code);
  const prevSeat = allSeatList[(currIdx - 1 + allSeatList.length) % allSeatList.length];
  const nextSeat = allSeatList[(currIdx + 1) % allSeatList.length];
  document.getElementById('prev-seat-lbl').textContent = prevSeat ? prevSeat.code : '';
  document.getElementById('next-seat-lbl').textContent = nextSeat ? nextSeat.code : '';

  // Background 360 Texture
  let texUrl = (seat.classKey === 'first' || seat.classKey === 'business') ? '/static/seat_refs/biz_360.jpg' : '/static/seat_refs/aft_cabin_360.jpg';
  texLoader.load(texUrl, (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    vrSphere.material.color.setHex(0xFFFFFF);
    vrSphere.material.map = tex;
    vrSphere.material.needsUpdate = true;
  });

  // Reset Camera Angle to Front IFE
  setVrCameraAngle('front');
  updateHotspotsPositions(seat);
}

function setVrCameraAngle(angle) {
  if (angle === 'front') {
    vrYaw = 0; vrPitch = -0.05; // 정면 앞좌석 IFE 모니터 응시
  } else if (angle === 'window') {
    vrYaw = (selectedSeatObj && selectedSeatObj.col === 'L') ? -Math.PI / 2 : Math.PI / 2;
    vrPitch = 0.05; // 옆 창문 & 하늘
  } else if (angle === 'legroom') {
    vrYaw = 0; vrPitch = -0.55; // 아래 무릎 레그룸 & 트레이
  } else if (angle === 'bed') {
    vrYaw = 0; vrPitch = 0.45; // 천장 오버헤드 빈 & 독서등
  }
}

function switchVrZone(zone) {
  let url = '/static/seat_refs/aft_cabin_360.jpg';
  let title = '메인 캐빈 / 이코노미';
  if (zone === 'biz') { url = '/static/seat_refs/biz_360.jpg'; title = '비즈니스 클래스 (전방 360°)'; }
  else if (zone === 'fwd') { url = '/static/seat_refs/fwd_entry_360.jpg'; title = '전방 엔트리 & 메인 도어 360°'; }
  else if (zone === 'galley') { url = '/static/seat_refs/galley_360.jpg'; title = '비상구 & 승무원 갤리 360°'; }
  else if (zone === 'lav') { url = '/static/seat_refs/lavatory_inside_360.jpg'; title = '기내 화장실 내부 360°'; }

  texLoader.load(url, (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    vrSphere.material.color.setHex(0xFFFFFF);
    vrSphere.material.map = tex;
    vrSphere.material.needsUpdate = true;
  });

  if (seatBackGroup) seatBackGroup.visible = false;
  if (windowWallGroup) windowWallGroup.visible = false;

  document.getElementById('vr-seat-code').textContent = 'ZONE VIEW';
  document.getElementById('vr-seat-class').textContent = `${title} · 360° 실사 로드뷰`;
  const hsCenter = document.getElementById('hotspot-center-tag');
  if (hsCenter) hsCenter.style.display = 'none';

  toggleZoneMenu(false);
}
"""

# Replace from `let vrScene, vrCamera` up to `function switchVrZone`
start_marker = "let vrScene, vrCamera, vrRenderer, vrSphere;"
end_marker = "function toggleZoneMenu(forceState) {"

s_idx = content.find(start_marker)
e_idx = content.find(end_marker)

if s_idx != -1 and e_idx != -1:
    content = content[:s_idx] + seated_script + "\n\n" + content[e_idx:]
    print("Replaced 3D engine with Mode A Seated Passenger Engine!")
else:
    print(f"Markers not found: s_idx={s_idx}, e_idx={e_idx}")

path.write_text(content, encoding="utf-8")
print("Update complete!")
