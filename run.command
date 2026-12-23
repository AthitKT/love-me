#!/bin/bash
# ดับเบิลคลิกเพื่อติดตั้ง (เฉพาะครั้งแรก) แล้วเปิดเกม
cd "$(dirname "$0")" || exit 1

fail() { echo; echo "ERROR: $1"; read -r -p "กด Enter เพื่อปิด..."; exit 1; }

# หา Python 3.9 ขึ้นไป
PY=""
for c in /opt/homebrew/bin/python3 /usr/local/bin/python3 python3; do
  if "$c" -c 'import sys; sys.exit(sys.version_info < (3, 9))' 2>/dev/null; then PY="$c"; break; fi
done
[ -n "$PY" ] || fail "ไม่พบ Python 3.9 ขึ้นไป ติดตั้งจาก https://www.python.org/downloads/ แล้วลองใหม่"

# ติดตั้ง pygame-ce ไว้ใน .venv ของ folder นี้เท่านั้น
if ! .venv/bin/python -c 'import pygame' >/dev/null 2>&1; then
  echo "กำลังติดตั้งครั้งแรก รอสักครู่..."
  "$PY" -m venv --clear .venv || fail "สร้าง .venv ไม่สำเร็จ"
  .venv/bin/python -m pip install --upgrade pip pygame-ce || fail "ติดตั้ง pygame-ce ไม่สำเร็จ เช็กอินเทอร์เน็ตแล้วลองใหม่"
fi

echo "กำลังเปิดเกม... (Esc = ออก)"
.venv/bin/python loves_me.py || fail "เกมปิดตัวผิดปกติ ก๊อปข้อความด้านบนส่งให้ Claude ได้เลย"
