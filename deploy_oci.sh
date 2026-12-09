#!/usr/bin/env bash
# ==============================================================================
# [AIR-SEAT] Oracle Cloud Infrastructure (OCI) 원샷 자동 배포 & 도메인 SSL 스크립트
# 대상 OS: Ubuntu 20.04/22.04/24.04 LTS 또는 Oracle Linux 8/9
# ==============================================================================

set -euo pipefail

APP_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "${APP_DIR}"

APP_PORT="${HOST_PORT:-8300}"
DOMAIN_NAME="${DOMAIN:-}"

echo "=========================================================="
echo "🛫 AIR-SEAT 3D 좌석 탐색기 OCI 실서버 배포 & 도메인 연동"
echo "=========================================================="

# 1. 도커 설치 확인 및 자동 설치
if ! command -v docker &> /dev/null; then
    echo "📦 Docker가 감지되지 않아 자동 설치를 진행합니다..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sudo sh get-docker.sh
    rm -f get-docker.sh
    sudo usermod -aG docker "${USER}" || true
    echo "✅ Docker 설치 완료"
fi

# 2. Docker Compose 플러그인 확인
if ! docker compose version &> /dev/null; then
    echo "📦 Docker Compose 플러그인을 설치합니다..."
    sudo apt-get update -y && sudo apt-get install -y docker-compose-plugin || true
fi

# 3. OCI 고유 OS 방화벽 (iptables / ufw / firewalld) 포트 개방
echo "🛡️ OCI OS 방화벽 포트 (80, 443, ${APP_PORT}) 개방 처리..."

open_port() {
    local port="$1"
    if command -v iptables &> /dev/null; then
        sudo iptables -D INPUT -p tcp --dport "${port}" -j ACCEPT 2>/dev/null || true
        sudo iptables -I INPUT 6 -p tcp --dport "${port}" -j ACCEPT 2>/dev/null || sudo iptables -I INPUT 1 -p tcp --dport "${port}" -j ACCEPT
    fi
    if command -v ufw &> /dev/null; then
        sudo ufw allow "${port}/tcp" 2>/dev/null || true
    fi
    if command -v firewall-cmd &> /dev/null; then
        sudo firewall-cmd --permanent --add-port="${port}/tcp" 2>/dev/null || true
    fi
}

open_port 80
open_port 443
open_port "${APP_PORT}"

if command -v netfilter-persistent &> /dev/null; then
    sudo netfilter-persistent save 2>/dev/null || true
fi
if command -v firewall-cmd &> /dev/null; then
    sudo firewall-cmd --reload 2>/dev/null || true
fi
echo "✅ OS 내부 방화벽 포트 (80, 443, ${APP_PORT}) 개방 완료"

# 4. 공인 IP 확인
PUBLIC_IP=$(curl -s -m 3 https://api.ipify.org || curl -s -m 3 https://ifconfig.me || echo "YOUR_OCI_PUBLIC_IP")

# 5. 도메인 연동 확인
if [ -z "${DOMAIN_NAME}" ]; then
    echo ""
    echo "🌐 [도메인 HTTPS 연결 설정]"
    echo "   보유 중인 도메인(예: seat.example.com)이 있으신가요?"
    echo "   (도메인이 없다면 Enter를 누르면 기본 포트 ${APP_PORT}로 즉시 실행됩니다)"
    read -r -p "👉 도메인 입력 (선택사항): " USER_DOMAIN || USER_DOMAIN=""
    DOMAIN_NAME="${USER_DOMAIN}"
fi

# 6. Docker Compose 컨테이너 실행
echo ""
echo "🚀 컨테이너 빌드 및 시작 중..."
docker compose down --remove-orphans || true

if [ -n "${DOMAIN_NAME}" ]; then
    echo "🔒 도메인 '${DOMAIN_NAME}'에 대해 Caddy 자동 SSL (HTTPS) 활성화..."
    export DOMAIN="${DOMAIN_NAME}"
    docker compose --profile https up -d --build
else
    echo "⚡ 기본 모드(포트 ${APP_PORT})로 실행..."
    docker compose up -d --build
fi

# 7. 헬스체크 확인 대기 (최대 30초)
echo "⏳ 서비스 기동 대기 및 헬스체크..."
MAX_RETRY=15
COUNTER=0
HEALTH_OK=0

while [ $COUNTER -lt $MAX_RETRY ]; do
    sleep 2
    COUNTER=$((COUNTER + 1))
    HTTP_CODE=$(curl -s -o /dev/null -w "%{http_code}" "http://127.0.0.1:${APP_PORT}/health" 2>/dev/null || echo "000")
    if [ "$HTTP_CODE" = "200" ]; then
        HEALTH_OK=1
        break
    fi
    echo "   확인 중... (${COUNTER}/${MAX_RETRY})"
done

echo "=========================================================="
if [ $HEALTH_OK -eq 1 ]; then
    echo "🎉 AIR-SEAT 서버가 성공적으로 실행되었습니다!"
    if [ -n "${DOMAIN_NAME}" ]; then
        echo "👉 도메인 접속: https://${DOMAIN_NAME}"
        echo "   (주의: 도메인의 DNS A 레코드가 OCI 공인 IP [${PUBLIC_IP}]를 가리켜야 SSL이 발급됩니다)"
    fi
    echo "👉 IP 직접 접속: http://${PUBLIC_IP}:${APP_PORT}"
else
    echo "⚠️ 서비스 응답 대기 중입니다. 상태를 확인하세요:"
    echo "   docker compose logs -f"
fi
echo "=========================================================="
echo "📌 OCI 클라우드 콘솔 필수 설정:"
echo "   VCN -> Security List (보안 목록) -> Ingress Rules (수신 규칙)에"
echo "   TCP 80, 443, ${APP_PORT} 포트가 Source CIDR 0.0.0.0/0 으로 허용되어 있어야 합니다."
echo "=========================================================="
