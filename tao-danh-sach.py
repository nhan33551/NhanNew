#!/usr/bin/env python3
"""Quét các file đề .html ở thư mục gốc và tạo quizzes.json (tiêu đề, số câu, môn, ngày cập nhật) cho trang chủ.
Tự chạy mỗi khi bạn đưa file lên GitHub (workflow cap-nhat-web.yml). Chạy tay: python3 tao-danh-sach.py"""
import re, json, os, glob, html, subprocess, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
SUBJECTS = [("lịch sử", "Lịch sử"), ("địa", "Địa lí"), ("english", "Tiếng Anh"), ("tiếng anh", "Tiếng Anh"),
            ("công nghệ", "Công nghệ"), ("toán", "Toán"), ("vật lí", "Vật lí"), ("vật lý", "Vật lí"),
            ("hóa", "Hóa học"), ("sinh", "Sinh học"), ("tin học", "Tin học"), ("ngữ văn", "Ngữ văn"),
            ("giáo dục", "Giáo dục"), ("gdcd", "Giáo dục"), ("gdkt", "Giáo dục")]


def updated(path):
    try:
        r = subprocess.run(["git", "log", "-1", "--format=%cI", "--", path], cwd=ROOT, capture_output=True, text=True)
        if r.stdout.strip():
            return r.stdout.strip()
    except Exception:
        pass
    return datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc).isoformat()


items = []
for path in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
    if os.path.basename(path) == "index.html":
        continue
    s = open(path, encoding="utf-8", errors="ignore").read()
    if "const EXAMS = [" not in s:
        continue
    t = re.search(r"<title>(.*?)</title>", s, re.S)
    title = html.unescape(t.group(1)).strip() if t else os.path.basename(path)
    a = s.find("const EXAMS = [")
    b = s.find("\n];\n", a) if a >= 0 else -1
    n = len(re.findall(r'^\s*\{"type"', s[a:b], re.M)) if a >= 0 and b > a else 0
    low = title.lower()
    subject = next((name for key, name in SUBJECTS if key in low), "Khác")
    items.append({"file": os.path.basename(path), "title": title, "n": n, "subject": subject, "updated": updated(path)})
items.sort(key=lambda x: x["updated"], reverse=True)
json.dump(items, open(os.path.join(ROOT, "quizzes.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Đã tạo quizzes.json:", len(items), "đề,", sum(i["n"] for i in items), "câu")
