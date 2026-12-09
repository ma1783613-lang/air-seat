# 항공기 3D 좌석 배치도 & 실사 로드뷰 (독립 패키지)

안티그래비티(Antigravity) 이관용 단독 실행 패키지입니다.

## 실행 방법
```bash
pip install -r requirements.txt
uvicorn server:app --host 0.0.0.0 --port 8300
```
브라우저에서 `http://localhost:8300` 접속.

## 포함 기능
- 글로벌 28+ 항공사 · 62개 기종 전체 좌석 2D/3D 시뮬레이터
- 기종별 창문 크기·간격·좌석 피치·창문 가림열 모델링
- 네이버 로드뷰 방식 6노드 실사 기내 투어 (`static/seat_refs/*360*.jpg`)
- 기종별 동체 단면도 & B777/A380 도면 갤러리
