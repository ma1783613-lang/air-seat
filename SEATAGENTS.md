# SEATAGENTS.md — AIR-SEAT (항공기 3D 좌석 배치도 & 360° 실사 뷰어 · V1.8 OFFICIAL)

이 문서는 **Google Antigravity**와 AI 에이전트가 `air-seat-project`를 이어서 개발할 때 **모든 작업 전에 반드시 먼저 읽고**, 작업 완료 후 **SEATTODO.MD / SEATAGENTS.md / SEATCHANGELOG.md에 변경 내역을 반영**한 뒤 지정된 Google Drive 폴더(`1m-9Udv9vKzjBdIneSPc-2JpoRZLPsuUh`)에 `SEATVXX.ZIP`을 순번 보존하고 최신 `SEAT.ZIP`을 업로드해야 하는 단일 기준 문서입니다.

---

## 0. 실행 및 검증 명령어

- **문법 컴파일**:
  `python3 -m py_compile seat_map_page.py server.py`
- **단독 로컬 서버 실행 (포트 8300)**:
  `python3 server.py` 또는 `uvicorn server:app --host 0.0.0.0 --port 8300`
- **헬스 체크**:
  `curl http://localhost:8300/health` (응답: `{"status":"ok","service":"air-seat-3d","version":"v180"}`)
- **원클릭 OCI/도커 배포**:
  `bash deploy_oci.sh` (Caddy 자동 SSL + Uvicorn)

---

## 1. Gotchas & 개발 핵심 수칙 (수정 전 필독)

1. **메인 포털 서비스와 완전 분리 (독립 개발 원칙)**:
   - `air-seat-project`는 `ai-travel-news-test` 메인 서비스와 라우트를 공유하지 않는 **단독(Standalone) 웹 서비스**입니다.
   - 메인 `app/main.py`에 라우터를 강제로 병합하지 않고, `air-seat-project/server.py` 기반 독립성을 유지합니다.

2. **기종별 설명·클래스명·실사 갤러리 1:1 동적 바인딩 (`V1.8`)**:
   - 기종 변경 시 상단 서브타이틀(`plane-sub`)과 좌석 선택 시 클래스명(`vr-seat-code`, `vr-seat-class`), 실사 갤러리는 절대로 특정 항공사 명칭(Flagship First 등)으로 고정하지 말고, 반드시 `FLEET_DATA[currentAcKey]`의 실제 클래스명과 제원 스펙을 동적으로 연동합니다.
   - 에게안 항공(`A3_A20N`) 비즈니스 선택 시 중간석(B/E)은 칵테일 테이블 트레이(`🍸`)로 표시되며, 실제 실사 사진(`aegean_a320neo_real.jpg`)을 1:1 표출합니다.
   - 상단 로고 및 시뮬레이터 타이틀, VR 오버레이 상단 바에는 항상 최신 공식 버전(`V1.8 OFFICIAL`) 배지를 노출합니다.

3. **SeatMaps.com 정통 2D 유선형 동체 & 이모지 완전 제거 (`V1.8`)**:
   - 좌석 배치도 창문 표시는 장난감 같은 이모지(`🪟`, `🧱`)를 일체 사용하지 않고, SeatMaps.com 정통의 타원형 창문 캡슐(`.fuselage-win-pill` 및 결손열 `.fuselage-win-pill.missing`)과 윈드실드 노즈콘, 에어로 버튼을 적용합니다.

4. **"인기 항공기의 3D 객실 뷰" 8대 컬렉션 & 3D 영상 자동회전 (`V1.8`)**:
   - 우측 패널에 SeatMaps 공시 8대 글로벌 항공사(루프트한자, 글로벌 에어라인스, 위즈 에어, 인디고, 아메리칸, 사우스웨스트, 노스 애틀랜틱, 중국국제항공) 360° 객실 컬렉션 그리드를 제공합니다.
   - VR 오버레이에 `▶ 3D 영상 자동회전 (Auto-Rotate)` 시네마틱 모드를 탑재하여 Three.js 루프(`vrYaw += 0.0022`)로 부드럽게 360도 회전하는 3D 비디오처럼 객실을 감상할 수 있습니다.

5. **1인칭 실측 탑승 시뮬레이터(Seated Passenger POV) 실감성 개선 (`V1.8`)**:
   - `airplane_seat_simulator.html`은 통짜 원통 대신 실제 개방형 타원형 창문 프레임(Extrude Shape)과 비행 중인 주날개 및 3D 절차적 구름 표류를 구현합니다.
   - 60" 비즈니스 스위트 전환 시 옆자리(B/C석)가 사라지고 독립 프라이버시 파티션 셸, 사이드 칵테일 콘솔, 오토만 및 대형 IFE 모니터가 동적으로 전개되어 90년대 CAD 느낌을 탈피합니다.

6. **작업 완료 후 패키징 & Google Drive 업로드 규칙 (`SEAT.ZIP` / `SEATXX.ZIP`)**:
   - 모든 수정이 완료되면 `SEATTODO.MD`, `SEATAGENTS.md`, `SEATCHANGELOG.md` 3대 문서를 최신화합니다.
   - 작업 배포 파일은 항상 **`SEAT.ZIP`**으로 업로드합니다.
   - 구글 드라이브 지정 폴더(`1m-9Udv9vKzjBdIneSPc-2JpoRZLPsuUh`)에 기존 `SEAT.ZIP`이 이미 존재하면, 기존 파일을 **`SEATXX.ZIP`**(01, 02, 03... 순번)으로 이름을 변경(Rename)하여 보존한 후 최신 `SEAT.ZIP`을 업로드합니다.

7. **로컬 서버(8300) 테스트 생략 & GitHub Pages(`docs/`) 자동 배포 (`2026-12-09`)**:
   - 사용자 요청에 따라 로컬 서버(`server.py` 포트 8300) 기동/테스트는 생략하고, `py_compile` 및 `python build_github_pages.py`로 `docs/` 정적 번들을 생성한 뒤 `git push origin main`으로 GitHub Pages(`https://ma1783613-lang.github.io/air-seat/`)에 직접 반영합니다.
   - 배포 및 업로드 권한은 사용자가 전적으로 위임하였으므로 추가 허락 요청 없이 100% 무인 자동으로 수행합니다.

---

## 2. 프로젝트 아키텍처 & 파일 구성

- `server.py`: FastAPI 단독 웹 서버 (포트 8300, 정적 파일 서빙 `/static`)
- `seat_map_page.py`: 단독 HTML/JS/CSS 렌더링 모듈 (Three.js WebGL 3D 엔진, 2D SeatMaps 좌석표, 360° 파노라마 VR & 3D 영상 자동회전)
- `airplane_seat_simulator.html`: 실측 1인칭 기내 착석 시뮬레이터 (Eye-Level 1.15m, 31" 이코노미 / 36" 프리미엄 / 60" 비즈니스 스위트 셸 & 오토만)
- `static/seat_refs/`:
  - `aegean_a320neo_real.jpg`: 에게안 항공 A320neo 비즈니스 중간석 테이블 실사 사진
  - `biz_360.jpg`: 비즈니스 클래스 전방위 360 파노라마
  - `aft_cabin_360.jpg`: 메인 캐빈 / 이코노미 전방위 360 파노라마
  - `cabin_real_widebody.jpg`: 광동체 객실 통로 고화질 실사
  - `fwd_entry_360.jpg`: 기수 전방 엔트리 & 메인 도어 360 파노라마
  - `galley_360.jpg`: 비상구 및 승무원 갤리 360 파노라마
  - `lavatory_inside_360.jpg`: 기내 화장실 내부 360 파노라마
  - `a380_seatmap.png`, `b777_seatmap.png`, `cabin_real_widebody.jpg`: 도면 및 레퍼런스 이미지
- `deploy_oci.sh`, `Dockerfile`, `docker-compose.yml`, `Caddyfile`: OCI 클라우드 및 프로덕션 배포 스크립트
- `requirements.txt`: `fastapi`, `uvicorn` 최소 의존성

---

## 3. 지정 Google Drive 폴더 정보

- **폴더명**: `air-seat` (항공기 좌석 배치도 & 360 VR 뷰어)
- **URL**: `https://drive.google.com/drive/folders/1iC0xWA2-U7XKRQed4g2bbTMewrWcxtv9`
- **폴더 ID**: `1iC0xWA2-U7XKRQed4g2bbTMewrWcxtv9`
- **업로드 대상 파일**: `SEATTODO.MD`, `SEATAGENTS.md`, `SEATCHANGELOG.md`, `SEAT.ZIP` (기존본은 `SEATXX.ZIP`으로 보존)
