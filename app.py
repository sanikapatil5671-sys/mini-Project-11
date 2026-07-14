"""
Object Color Tracker - One Code Project
--------------------------------------
Single file Flask + OpenCV + NumPy + SQLite + HTML + CSS + JavaScript project.
Optional modules used safely: Pandas, Matplotlib, Tkinter.

Run:
    python app.py
Open:
    http://127.0.0.1:5000
GUI launcher:
    python app.py --gui
"""

import argparse
import csv
import io
import math
import os
import sqlite3
import sys
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path

try:
    import cv2
    import numpy as np
except Exception as exc:
    print("OpenCV/NumPy import error:", exc)
    print("Install: python -m pip install flask opencv-python numpy")
    raise

from flask import Flask, Response, jsonify, redirect, render_template_string, request, send_file

APP_DIR = Path(__file__).resolve().parent
DB_PATH = APP_DIR / "tracker_data.sqlite3"
app = Flask(__name__)

TRACKER_STATE = {
    "color": "red",
    "found": False,
    "area": 0,
    "x": 0,
    "y": 0,
    "width": 0,
    "height": 0,
    "fps": 0,
    "mode": "camera",
    "last_saved": 0,
    "frame_count": 0,
    "message": "Ready",
}
STATE_LOCK = threading.Lock()

COLOR_RANGES = {
    "red": [((0, 110, 60), (10, 255, 255)), ((170, 110, 60), (180, 255, 255))],
    "green": [((35, 70, 50), (85, 255, 255))],
    "blue": [((90, 80, 50), (130, 255, 255))],
    "yellow": [((20, 90, 80), (35, 255, 255))],
    "orange": [((10, 100, 80), (22, 255, 255))],
    "purple": [((130, 70, 50), (160, 255, 255))],
    "pink": [((160, 60, 80), (175, 255, 255))],
    "black": [((0, 0, 0), (180, 255, 55))],
    "white": [((0, 0, 190), (180, 45, 255))],
}

BGR_COLORS = {
    "red": (40, 40, 255),
    "green": (40, 220, 70),
    "blue": (255, 120, 40),
    "yellow": (30, 230, 255),
    "orange": (0, 150, 255),
    "purple": (220, 60, 180),
    "pink": (200, 80, 255),
    "black": (10, 10, 10),
    "white": (245, 245, 245),
}

HTML_PAGE = r"""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Object Color Tracker</title>
<style>
:root{
  --bg1:#080b18;--bg2:#132047;--card:#10162bcc;--text:#edf4ff;--muted:#9fb1ce;
  --line:#263a73;--accent:#5ee7df;--accent2:#b490ff;--danger:#ff6b6b;--ok:#45ff9a;
}
*{box-sizing:border-box} body{margin:0;min-height:100vh;color:var(--text);font-family:Segoe UI,Arial,sans-serif;
  background:radial-gradient(circle at 10% 10%,#263a73 0,#11182d 35%,#050711 100%);overflow-x:hidden}
body:before{content:"";position:fixed;inset:-120px;background:
  radial-gradient(circle at 20% 25%,rgba(94,231,223,.23),transparent 28%),
  radial-gradient(circle at 80% 15%,rgba(180,144,255,.22),transparent 30%),
  radial-gradient(circle at 45% 85%,rgba(255,107,107,.16),transparent 35%);filter:blur(8px);animation:bg 8s ease-in-out infinite alternate;z-index:-2}
@keyframes bg{from{transform:translate3d(0,0,0) scale(1)}to{transform:translate3d(20px,-18px,0) scale(1.04)}}
.header{padding:26px 5vw 10px;display:flex;justify-content:space-between;gap:20px;align-items:center;flex-wrap:wrap}
.logo{display:flex;gap:14px;align-items:center}.cube{width:54px;height:54px;border-radius:18px;background:linear-gradient(135deg,var(--accent),var(--accent2));box-shadow:0 18px 50px rgba(94,231,223,.25);transform-style:preserve-3d;animation:spin 4s linear infinite}.cube:after{content:"";display:block;width:22px;height:22px;border-radius:50%;background:#fff9;margin:16px}
@keyframes spin{0%{transform:rotateY(0) rotateX(8deg)}100%{transform:rotateY(360deg) rotateX(8deg)}}
h1{margin:0;font-size:clamp(24px,4vw,42px)}.sub{color:var(--muted);margin-top:5px}.badge{border:1px solid #ffffff2e;border-radius:999px;padding:10px 14px;background:#ffffff10;color:#dce8ff}.wrap{padding:18px 5vw 50px;display:grid;grid-template-columns:1.55fr .9fr;gap:22px}.card{background:var(--card);border:1px solid #ffffff1f;border-radius:26px;box-shadow:0 20px 70px #0008;backdrop-filter:blur(16px);overflow:hidden}.video-card{padding:16px}.video-top{display:flex;justify-content:space-between;gap:10px;align-items:center;margin-bottom:12px}.video-box{position:relative;border-radius:20px;overflow:hidden;border:1px solid var(--line);background:#02040a;min-height:350px}.video-box img{display:block;width:100%;height:auto;min-height:350px;object-fit:cover}.scanline{position:absolute;left:0;right:0;top:0;height:3px;background:linear-gradient(90deg,transparent,var(--accent),transparent);animation:scan 2.2s linear infinite;box-shadow:0 0 18px var(--accent)}@keyframes scan{0%{top:0}100%{top:100%}}.panel{padding:20px}.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px}.metric{padding:14px;border:1px solid #ffffff1f;border-radius:18px;background:#ffffff0c}.metric b{display:block;font-size:24px;margin-top:6px}.metric span{color:var(--muted);font-size:13px}.colors{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;margin:16px 0}.btn{border:0;border-radius:16px;padding:12px 10px;color:#fff;font-weight:700;cursor:pointer;box-shadow:0 10px 25px #0006;transform:translateY(0);transition:.2s}.btn:hover{transform:translateY(-3px)}.btn.active{outline:3px solid #fff;box-shadow:0 0 26px #fff7}.red{background:#ef4444}.green{background:#22c55e}.blue{background:#3b82f6}.yellow{background:#eab308;color:#111}.orange{background:#f97316}.purple{background:#a855f7}.pink{background:#ec4899}.black{background:#111827}.white{background:#f8fafc;color:#111}.actions{display:grid;grid-template-columns:1fr 1fr;gap:10px}.linkbtn{display:block;text-align:center;text-decoration:none;border-radius:16px;padding:12px;background:linear-gradient(135deg,#263a73,#6d5dfc);color:#fff;font-weight:700;border:1px solid #ffffff22}.small{color:var(--muted);font-size:13px;line-height:1.5}.status{padding:12px 14px;border-radius:16px;background:#ffffff10;border:1px solid #ffffff20;margin-top:12px}.ok{color:var(--ok)}.bad{color:var(--danger)}.chart{width:100%;border-radius:18px;border:1px solid #ffffff20;margin-top:14px;background:#fff}.footer{padding:0 5vw 30px;color:var(--muted);text-align:center}@media(max-width:920px){.wrap{grid-template-columns:1fr}.colors{grid-template-columns:repeat(2,1fr)}}
</style>
</head>
<body>
<header class="header"><div class="logo"><div class="cube"></div><div><h1>Object Color Tracker</h1><div class="sub">Python + OpenCV + NumPy + Flask + SQLite + HTML/CSS/JavaScript</div></div></div><div class="badge">VS Code Easy Project</div></header>
<main class="wrap"><section class="card video-card"><div class="video-top"><b>Live Tracking Camera</b><span class="small">Select color and show object to webcam</span></div><div class="video-box"><img id="video" src="/video_feed" alt="video feed"><div class="scanline"></div></div></section><aside class="card panel"><h2>Control Panel</h2><div class="colors" id="colors"></div><div class="grid"><div class="metric"><span>Object Found</span><b id="found">No</b></div><div class="metric"><span>Area</span><b id="area">0</b></div><div class="metric"><span>Center X</span><b id="x">0</b></div><div class="metric"><span>Center Y</span><b id="y">0</b></div></div><div class="status" id="msg">Loading...</div><h3>Database & Reports</h3><div class="actions"><a class="linkbtn" href="/export_csv">Export CSV</a><a class="linkbtn" href="/chart.png" target="_blank">Open Chart</a><button class="linkbtn" onclick="resetData()">Reset DB</button><button class="linkbtn" onclick="refreshChart()">Refresh Chart</button></div><img class="chart" id="chart" src="/chart.png" alt="chart"><p class="small">Pandas and Matplotlib are optional. If they fail, this app uses safe fallback, so project still runs.</p></aside></main><div class="footer">Tip: If camera is not available, app shows demo moving object automatically.</div>
<script>
const colorList=['red','green','blue','yellow','orange','purple','pink','black','white'];
const box=document.getElementById('colors');let current='red';
function buildButtons(){box.innerHTML='';colorList.forEach(c=>{const b=document.createElement('button');b.className='btn '+c+(c===current?' active':'');b.textContent=c.toUpperCase();b.onclick=()=>setColor(c);box.appendChild(b);});}
async function setColor(c){current=c;buildButtons();await fetch('/set_color',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({color:c})});document.getElementById('video').src='/video_feed?color='+c+'&t='+Date.now();}
async function updateStatus(){try{const r=await fetch('/status');const s=await r.json();document.getElementById('found').textContent=s.found?'Yes':'No';document.getElementById('found').className=s.found?'ok':'bad';document.getElementById('area').textContent=s.area;document.getElementById('x').textContent=s.x;document.getElementById('y').textContent=s.y;document.getElementById('msg').innerHTML='Color: <b>'+s.color+'</b> | FPS: <b>'+s.fps+'</b> | Mode: <b>'+s.mode+'</b><br>'+s.message;}catch(e){document.getElementById('msg').textContent='Server not responding';}}
async function resetData(){if(confirm('Delete all tracking records?')){await fetch('/reset',{method:'POST'});refreshChart();}}
function refreshChart(){document.getElementById('chart').src='/chart.png?t='+Date.now();}
buildButtons();setInterval(updateStatus,900);setInterval(refreshChart,10000);updateStatus();
</script>
</body></html>
"""


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS detections(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                color TEXT NOT NULL,
                found INTEGER NOT NULL,
                area INTEGER NOT NULL,
                x INTEGER NOT NULL,
                y INTEGER NOT NULL,
                width INTEGER NOT NULL,
                height INTEGER NOT NULL,
                fps REAL NOT NULL,
                mode TEXT NOT NULL
            )
            """
        )
        con.commit()


def save_detection_snapshot():
    now = time.time()
    with STATE_LOCK:
        if not TRACKER_STATE["found"] or now - TRACKER_STATE["last_saved"] < 1.0:
            return
        TRACKER_STATE["last_saved"] = now
        row = (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            TRACKER_STATE["color"],
            int(TRACKER_STATE["found"]),
            int(TRACKER_STATE["area"]),
            int(TRACKER_STATE["x"]),
            int(TRACKER_STATE["y"]),
            int(TRACKER_STATE["width"]),
            int(TRACKER_STATE["height"]),
            float(TRACKER_STATE["fps"]),
            TRACKER_STATE["mode"],
        )
    with sqlite3.connect(DB_PATH) as con:
        con.execute(
            "INSERT INTO detections(created_at,color,found,area,x,y,width,height,fps,mode) VALUES(?,?,?,?,?,?,?,?,?,?)",
            row,
        )
        con.commit()


def build_mask(hsv, color_name):
    ranges = COLOR_RANGES.get(color_name, COLOR_RANGES["red"])
    mask = None
    for lower, upper in ranges:
        low = np.array(lower, dtype=np.uint8)
        high = np.array(upper, dtype=np.uint8)
        part = cv2.inRange(hsv, low, high)
        mask = part if mask is None else cv2.bitwise_or(mask, part)
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
    mask = cv2.GaussianBlur(mask, (5, 5), 0)
    return mask


def analyze_frame(frame, color_name):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = build_mask(hsv, color_name)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    found = False
    x = y = w = h = area = 0
    if contours:
        largest = max(contours, key=cv2.contourArea)
        area = int(cv2.contourArea(largest))
        if area > 600:
            found = True
            x, y, w, h = cv2.boundingRect(largest)
            cx, cy = x + w // 2, y + h // 2
            draw_color = BGR_COLORS.get(color_name, (0, 255, 255))
            cv2.rectangle(frame, (x, y), (x + w, y + h), draw_color, 3)
            cv2.circle(frame, (cx, cy), 8, draw_color, -1)
            cv2.line(frame, (cx - 25, cy), (cx + 25, cy), draw_color, 2)
            cv2.line(frame, (cx, cy - 25), (cx, cy + 25), draw_color, 2)
            label = f"{color_name.upper()} Object | Area: {area} | ({cx},{cy})"
            cv2.putText(frame, label, (max(10, x), max(32, y - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.72, draw_color, 2)
            x, y = cx, cy
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (frame.shape[1], 76), (5, 8, 18), -1)
    frame = cv2.addWeighted(overlay, 0.55, frame, 0.45, 0)
    status = "TRACKING" if found else "SEARCHING"
    cv2.putText(frame, f"Object Color Tracker - {color_name.upper()} - {status}", (18, 32), cv2.FONT_HERSHEY_SIMPLEX, 0.82, (255, 255, 255), 2)
    cv2.putText(frame, "Press Ctrl+C in terminal to stop server", (18, 62), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (190, 210, 255), 1)
    return frame, {"found": found, "area": area, "x": x, "y": y, "width": w, "height": h}


def demo_frame(color_name, index):
    frame = np.zeros((480, 720, 3), dtype=np.uint8)
    for row in range(frame.shape[0]):
        shade = int(18 + row * 42 / frame.shape[0])
        frame[row, :] = (shade + 15, shade, shade // 2 + 24)
    cx = int(360 + 210 * math.sin(index / 28.0))
    cy = int(240 + 120 * math.cos(index / 35.0))
    color = BGR_COLORS.get(color_name, (40, 40, 255))
    cv2.circle(frame, (cx, cy), 58, color, -1)
    cv2.circle(frame, (cx - 18, cy - 18), 13, (255, 255, 255), -1)
    cv2.putText(frame, "DEMO MODE - webcam not found", (170, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return frame


def camera_frames():
    color_param = request.args.get("color")
    if color_param in COLOR_RANGES:
        with STATE_LOCK:
            TRACKER_STATE["color"] = color_param
    cap = cv2.VideoCapture(0)
    use_demo = not cap.isOpened()
    last_time = time.time()
    frame_index = 0
    while True:
        frame_index += 1
        with STATE_LOCK:
            color_name = TRACKER_STATE["color"]
        if use_demo:
            frame = demo_frame(color_name, frame_index)
            ok = True
            mode = "demo"
            time.sleep(0.035)
        else:
            ok, frame = cap.read()
            mode = "camera"
            if not ok:
                frame = demo_frame(color_name, frame_index)
                mode = "demo"
        frame = cv2.flip(frame, 1)
        frame, result = analyze_frame(frame, color_name)
        now = time.time()
        fps = 1.0 / max(now - last_time, 0.001)
        last_time = now
        with STATE_LOCK:
            TRACKER_STATE.update(result)
            TRACKER_STATE["fps"] = round(fps, 1)
            TRACKER_STATE["mode"] = mode
            TRACKER_STATE["frame_count"] += 1
            TRACKER_STATE["message"] = "Object detected and saved to SQLite." if result["found"] else "Move selected color object in front of camera."
        save_detection_snapshot()
        ok, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 82])
        if not ok:
            continue
        yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"


def read_rows():
    init_db()
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM detections ORDER BY id DESC LIMIT 250").fetchall()
    return [dict(r) for r in rows]


def create_chart_with_opencv(rows):
    width, height = 900, 420
    img = np.full((height, width, 3), 245, dtype=np.uint8)
    cv2.putText(img, "Object Color Tracker - Detections by Color", (30, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.95, (30, 30, 30), 2)
    counts = {c: 0 for c in COLOR_RANGES}
    for row in rows:
        counts[row.get("color", "red")] = counts.get(row.get("color", "red"), 0) + 1
    items = [(k, v) for k, v in counts.items() if v > 0] or [("no data", 0)]
    max_count = max([v for _, v in items] + [1])
    left, bottom = 70, 350
    bar_w = max(34, min(70, int((width - 130) / max(len(items), 1)) - 10))
    cv2.line(img, (left, 80), (left, bottom), (80, 80, 80), 2)
    cv2.line(img, (left, bottom), (width - 30, bottom), (80, 80, 80), 2)
    for i, (name, count) in enumerate(items):
        x1 = left + 25 + i * (bar_w + 28)
        bar_h = int((count / max_count) * 220) if max_count else 0
        bgr = BGR_COLORS.get(name, (120, 120, 120))
        cv2.rectangle(img, (x1, bottom - bar_h), (x1 + bar_w, bottom), bgr, -1)
        cv2.rectangle(img, (x1, bottom - bar_h), (x1 + bar_w, bottom), (40, 40, 40), 1)
        cv2.putText(img, str(count), (x1 + 5, bottom - bar_h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (20, 20, 20), 2)
        cv2.putText(img, name[:8], (x1 - 4, bottom + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (35, 35, 35), 1)
    cv2.putText(img, "Matplotlib fallback chart generated with OpenCV", (30, 395), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (90, 90, 90), 1)
    ok, png = cv2.imencode(".png", img)
    return io.BytesIO(png.tobytes()) if ok else io.BytesIO()


def create_chart(rows):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        counts = {}
        for row in rows:
            counts[row["color"]] = counts.get(row["color"], 0) + 1
        labels = list(counts.keys()) or ["no data"]
        values = list(counts.values()) or [0]
        fig, ax = plt.subplots(figsize=(9, 4.2))
        ax.bar(labels, values)
        ax.set_title("Object Color Tracker - Detections by Color")
        ax.set_xlabel("Color")
        ax.set_ylabel("Detection count")
        ax.grid(axis="y", alpha=0.25)
        fig.tight_layout()
        bio = io.BytesIO()
        fig.savefig(bio, format="png", dpi=130)
        plt.close(fig)
        bio.seek(0)
        return bio
    except Exception:
        return create_chart_with_opencv(rows)


@app.route("/")
def home():
    return render_template_string(HTML_PAGE)


@app.route("/video_feed")
def video_feed():
    return Response(camera_frames(), mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/set_color", methods=["POST"])
def set_color():
    data = request.get_json(silent=True) or {}
    color = data.get("color", "red")
    if color not in COLOR_RANGES:
        return jsonify({"ok": False, "error": "Invalid color"}), 400
    with STATE_LOCK:
        TRACKER_STATE["color"] = color
        TRACKER_STATE["message"] = f"Selected color changed to {color}."
    return jsonify({"ok": True, "color": color})


@app.route("/status")
def status():
    with STATE_LOCK:
        return jsonify(TRACKER_STATE.copy())


@app.route("/export_csv")
def export_csv():
    rows = read_rows()
    output = io.StringIO()
    try:
        import pandas as pd
        df = pd.DataFrame(rows)
        df.to_csv(output, index=False)
    except Exception:
        fields = ["id", "created_at", "color", "found", "area", "x", "y", "width", "height", "fps", "mode"]
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            writer.writerow({k: row.get(k, "") for k in fields})
    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="object_color_tracker_data.csv")


@app.route("/chart.png")
def chart_png():
    chart = create_chart(read_rows())
    chart.seek(0)
    return send_file(chart, mimetype="image/png")


@app.route("/reset", methods=["POST"])
def reset():
    with sqlite3.connect(DB_PATH) as con:
        con.execute("DELETE FROM detections")
        con.commit()
    return jsonify({"ok": True})


@app.route("/health")
def health():
    return jsonify({"ok": True, "app": "Object Color Tracker", "db": str(DB_PATH)})


def open_browser_later():
    time.sleep(1.2)
    webbrowser.open("http://127.0.0.1:5000")


def start_flask():
    init_db()
    print("\nObject Color Tracker running")
    print("Open: http://127.0.0.1:5000")
    print("Stop: Ctrl + C\n")
    app.run(host="127.0.0.1", port=5000, debug=False, threaded=True)


def start_gui():
    try:
        import tkinter as tk
        from tkinter import messagebox
    except Exception as exc:
        print("Tkinter not available:", exc)
        start_flask()
        return
    server_thread = threading.Thread(target=start_flask, daemon=True)
    server_thread.start()
    root = tk.Tk()
    root.title("Object Color Tracker Launcher")
    root.geometry("430x260")
    root.configure(bg="#10162b")
    tk.Label(root, text="Object Color Tracker", fg="white", bg="#10162b", font=("Segoe UI", 18, "bold")).pack(pady=18)
    tk.Label(root, text="Flask server is running at http://127.0.0.1:5000", fg="#9fb1ce", bg="#10162b", wraplength=360).pack(pady=6)
    tk.Button(root, text="Open Web App", command=lambda: webbrowser.open("http://127.0.0.1:5000"), width=22, height=2).pack(pady=10)
    tk.Button(root, text="Project Info", command=lambda: messagebox.showinfo("Info", "Python + OpenCV + NumPy + Flask + SQLite + HTML/CSS/JavaScript"), width=22).pack(pady=4)
    tk.Button(root, text="Exit", command=root.destroy, width=22).pack(pady=4)
    root.mainloop()


def main():
    parser = argparse.ArgumentParser(description="Object Color Tracker one-code project")
    parser.add_argument("--gui", action="store_true", help="start Tkinter launcher")
    parser.add_argument("--open", action="store_true", help="open browser automatically")
    args = parser.parse_args()
    if args.open:
        threading.Thread(target=open_browser_later, daemon=True).start()
    if args.gui:
        start_gui()
    else:
        start_flask()


if __name__ == "__main__":
    main()
