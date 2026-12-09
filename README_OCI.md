# ☁️ AIR-SEAT 3D 좌석 탐색기 - 오라클 클라우드(OCI) 실서버 배포 & 도메인 연동 가이드

본 문서는 **Oracle Cloud Infrastructure (OCI)** 무료 티어(Always Free - AMD Micro 또는 ARM A1.Flex)에 **AIR-SEAT** 서비스를 24시간 안정적으로 배포하고, **보유 중인 도메인(HTTPS)** 또는 **Cloudflare Tunnel**을 연결하여 서비스하는 전체 절차를 안내합니다.

---

## 📋 목차
1. [OCI 사전 준비 (인스턴스 생성 & 방화벽 포트 개방)](#1-oci-사전-준비-인스턴스-생성--방화벽-포트-개방)
2. [서버에 소스코드 배치](#2-서버에-소스코드-배치)
3. [도메인(DNS A 레코드) 설정](#3-도메인dns-a-레코드-설정)
4. [원클릭 자동 배포 & SSL 인증서 발급 (`deploy_oci.sh`)](#4-원클릭-자동-배포--ssl-인증서-발급-deploy_ocish)
5. [대안: Cloudflare Tunnel을 활용한 무포트포워딩 HTTPS 연동](#5-대안-cloudflare-tunnel을-활용한-무포트포워딩-https-연동)
6. [운영 관리 명령어](#6-운영-관리-명령어)

---

## 1. OCI 사전 준비 (인스턴스 생성 & 방화벽 포트 개방)

### ① OCI 웹 콘솔 Ingress Rule 추가 (필수)
OCI는 가상 방화벽(Security List)에서 포트를 열어주지 않으면 외부 접속이 차단됩니다.

1. **OCI 콘솔** → **네트워킹 (Networking)** → **가상 클라우드 네트워크 (VCN)** 이동
2. VCN 선택 → 연결된 **공용 서브넷 (Public Subnet)** 클릭
3. **기본 보안 목록 (Default Security List)** → **수신 규칙 추가 (Add Ingress Rules)** 클릭
4. 아래 3개 포트 규칙을 추가합니다:
   - **소스 CIDR**: `0.0.0.0/0`, **IP 프로토콜**: `TCP`, **대상 포트**: `8300` (기본 웹 포트)
   - **소스 CIDR**: `0.0.0.0/0`, **IP 프로토콜**: `TCP`, **대상 포트**: `80` (HTTP / Let's Encrypt 인증용)
   - **소스 CIDR**: `0.0.0.0/0`, **IP 프로토콜**: `TCP`, **대상 포트**: `443` (HTTPS 보안 접속용)

---

## 2. 서버에 소스코드 배치

SSH를 통해 OCI 서버에 접속한 후:

```bash
# 1. 작업 디렉토리 생성
mkdir -p ~/air-seat && cd ~/air-seat

# 2. 구글 드라이브 전용 폴더에서 다운받은 최신 seat-map-standalone-v180.zip 업로드 후 압축 해제
unzip -o seat-map-standalone-v180.zip
chmod +x deploy_oci.sh
```

---

## 3. 도메인(DNS A 레코드) 설정

보유 중인 도메인(예: `seat.yourdomain.com`)을 OCI 인스턴스의 **공인 IP(Public IP)**로 연결합니다.

1. 도메인 구입처(가비아, 호스팅KR, Cloudflare, Namecheap 등)의 **DNS 관리** 페이지 접속
2. **A 레코드** 추가:
   - **호스트 / 서브도메인**: `seat` (또는 `@`)
   - **값 (IP 주소)**: `OCI 서버의 공인 IP`
   - **TTL**: 300초 또는 기본값

---

## 4. 원클릭 자동 배포 & SSL 인증서 발급 (`deploy_oci.sh`)

서버 터미널에서 아래 명령어를 실행합니다:

```bash
./deploy_oci.sh
```

### 🛠️ 실행 과정 안내:
1. Docker 및 Docker Compose 자동 설치 및 OS 방화벽(`iptables`, `ufw`) 포트(80, 443, 8300) 자동 개방.
2. 스크립트 실행 중 도메인 입력 프롬프트가 표시됩니다:
   ```text
   👉 도메인 입력 (선택사항): seat.yourdomain.com
   ```
   - **도메인 입력 시**: Caddy 리버스 프록시가 함께 가동되어 **Let's Encrypt 무료 SSL 인증서를 자동 발급받고 `https://seat.yourdomain.com`으로 즉시 서비스**됩니다!
   - **Enter 누를 시**: 도메인 없이 `http://<공인IP>:8300`으로 즉시 구동됩니다.

---

## 5. 대안: Cloudflare Tunnel을 활용한 무포트포워딩 HTTPS 연동

도메인이 Cloudflare에 등록되어 있다면, OCI 방화벽 개방 없이도 가장 안전하게 HTTPS 도메인을 연결할 수 있습니다.

```bash
# 1. cloudflared 설치
curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
sudo dpkg -i cloudflared.deb

# 2. 터널 로그인 및 생성
cloudflared tunnel login
cloudflared tunnel create air-seat-tunnel

# 3. 도메인 라우팅 (예: seat.yourdomain.com -> localhost:8300)
cloudflared tunnel route dns air-seat-tunnel seat.yourdomain.com

# 4. 백그라운드 실행
cloudflared tunnel run --url http://localhost:8300 air-seat-tunnel
```
> OCI 포트포워딩이나 고정 IP 없이도 전 세계 CDN 가속과 무료 SSL 보호를 받을 수 있습니다.

---

## 6. 운영 관리 명령어

```bash
# 컨테이너 상태 확인
docker compose ps

# 실시간 접속 로그 확인
docker compose logs -f

# 서비스 재시작
docker compose restart

# 소스 업데이트 후 재빌드
docker compose up -d --build
```
