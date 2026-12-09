"""Google Drive air-seat 폴더 (1iC0xWA2-U7XKRQed4g2bbTMewrWcxtv9) 자동 패키징 및 버전 보존 업로드 스크립트.

규칙:
1. 항상 최신 패키지는 SEAT.ZIP 으로 생성 및 업로드합니다.
2. 기존에 Google Drive 상에 SEAT.ZIP 이 존재하면 SEATXX.ZIP (최대 번호 + 1, 예: SEAT01.ZIP, SEAT02.ZIP...)
   으로 이름을 변경(Rename)하여 이전 버전을 안전 보존한 후 새 SEAT.ZIP 을 업로드합니다.
"""
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PARENT_FOLDER_ID = "1m-9Udv9vKzjBdIneSPc-2JpoRZLPsuUh"
GDRIVE_CMD = "gdrive"


def run_gdrive(args):
    cmd = [GDRIVE_CMD] + args
    res = subprocess.run(cmd, shell=False, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return res.returncode, res.stdout, res.stderr


def list_drive_files():
    code, out, err = run_gdrive(["readonly", "ls", PARENT_FOLDER_ID, "--json"])
    if code != 0:
        # Fallback to text parsing if json flag has issues
        code, out, err = run_gdrive(["readonly", "ls", PARENT_FOLDER_ID])
        lines = out.strip().splitlines()
        files = []
        for line in lines[2:]:
            parts = line.split(maxsplit=2)
            if len(parts) >= 2:
                file_id = parts[0]
                name = parts[1]
                files.append({"id": file_id, "name": name})
        return files
    import json
    try:
        data = json.loads(out)
        return data if isinstance(data, list) else data.get("files", [])
    except Exception:
        return []


def create_local_seat_zip():
    zip_path = BASE_DIR / "SEAT.ZIP"
    if zip_path.exists():
        zip_path.unlink()

    exclude_exts = {".pyc", ".zip"}
    exclude_dirs = {"__pycache__", ".git", ".idea", ".vscode"}

    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for root, dirs, files in os.walk(BASE_DIR):
            dirs[:] = [d for d in dirs if d not in exclude_dirs]
            for f in files:
                if any(f.lower().endswith(ext) for ext in exclude_exts):
                    continue
                full_path = Path(root) / f
                rel_path = full_path.relative_to(BASE_DIR)
                z.write(full_path, rel_path)

    print(f"📦 로컬 SEAT.ZIP 패키지 생성 완료: {zip_path.stat().st_size:,} bytes")
    return zip_path


def main():
    print(f"🔍 Google Drive 폴더({PARENT_FOLDER_ID}) 파일 목록 조회 중...")
    files = list_drive_files()

    existing_seat_zip = None
    seat_numbers = [0]

    for f in files:
        name = f.get("name", "")
        fid = f.get("id", "")
        if name.upper() == "SEAT.ZIP":
            existing_seat_zip = fid
        m = re.match(r"^SEAT(\d+)\.ZIP$", name, re.IGNORECASE)
        if m:
            seat_numbers.append(int(m.group(1)))

    # 기존 SEAT.ZIP이 있으면 번호 붙여 Rename 보존
    if existing_seat_zip:
        next_num = max(seat_numbers) + 1
        archived_name = f"SEAT{next_num:02d}.ZIP"
        print(f"🔄 기존 SEAT.ZIP 발견 -> {archived_name} 으로 안전 보존(Rename)...")
        code, out, err = run_gdrive(["mutate", "rename", existing_seat_zip, archived_name])
        if code == 0:
            print(f"   성공: 기존 파일이 {archived_name} 으로 보존되었습니다.")
        else:
            print(f"   경고: Rename 실패 ({err.strip()})")

    # 새 로컬 SEAT.ZIP 생성
    zip_path = create_local_seat_zip()

    # Google Drive 업로드
    print(f"🚀 최신 SEAT.ZIP 업로드 중...")
    code, out, err = run_gdrive(["mutate", "upload", str(zip_path), "--parent", PARENT_FOLDER_ID])
    if code == 0:
        print(f"✅ 구글 드라이브 업로드 완료:\n{out.strip()}")
    else:
        print(f"❌ 업로드 실패: {err.strip()}")
        sys.exit(1)


if __name__ == "__main__":
    main()
