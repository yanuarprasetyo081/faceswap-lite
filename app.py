from flask import Flask, render_template, request, redirect, Response, jsonify
import os
import cv2
import threading
import queue
import time
import traceback
from core.swapper import FaceSwapper
from core.virtualcam import VirtualCam

app = Flask(__name__)
UPLOAD_FOLDER = "static/assets"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# GLOBAL STATE
running = False
frame_queue = queue.Queue(maxsize=1) # Hanya simpan 1 frame terbaru agar tidak delay
latest_frame = None
frame_lock = threading.Lock()

session_config = {"resolution": "640x360", "fps": 15}
camera_settings = {"orientation": "landscape", "mirror": False}

@app.route("/get_cameras")
def get_cameras():
    cameras = []
    for i in range(5):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            cameras.append(i)
            cap.release()
    return jsonify({"cameras": cameras})

@app.route("/")
def index(): return render_template("index.html")

@app.route("/studio")
def studio(): return render_template("studio.html", config=session_config)

@app.route("/update_settings", methods=["POST"])
def update_settings():
    global camera_settings
    data = request.json
    camera_settings.update({"orientation": data.get("orientation"), "mirror": data.get("mirror")})
    return jsonify({"status": "success"})

@app.route("/upload", methods=["POST"])
def upload():
    global running
    file = request.files.get("target_img")
    session_config.update({"resolution": request.form.get("resolution", "640x360"), 
                           "fps": int(request.form.get("fps", 15))})
    cam_id = int(request.form.get("camera_id", 0))

    if not file: return redirect("/")
    path = os.path.join(UPLOAD_FOLDER, "target.jpg")
    file.save(path)

    if not running:
        running = True
        threading.Thread(target=camera_worker, args=(cam_id,), daemon=True).start()
        threading.Thread(target=ai_worker, args=(path, session_config), daemon=True).start()
    return redirect("/studio")

def camera_worker(cam_id):
    cap = cv2.VideoCapture(cam_id, cv2.CAP_DSHOW)
    while running:
        ret, frame = cap.read()
        if ret:
            if not frame_queue.full():
                frame_queue.put(frame)
        else:
            time.sleep(0.01)
    cap.release()

def ai_worker(target_path, config):
    global running, latest_frame
    w, h = map(int, config["resolution"].split("x"))
    source_img = cv2.imread(target_path)
    swapper = FaceSwapper()
    virtual = VirtualCam(w, h, config["fps"])

    while running:
        if not frame_queue.empty():
            frame = frame_queue.get()
            
            # Proses transformasi
            if camera_settings["orientation"] == "portrait":
                frame = cv2.rotate(frame, cv2.ROTATE_90_CLOCKWISE)
            frame = cv2.resize(frame, (w, h))
            if camera_settings["mirror"]: frame = cv2.flip(frame, 1)

            # Proses AI
            frame = swapper.swap(frame, source_img)

            with frame_lock:
                latest_frame = frame.copy()
            virtual.send(frame)
        else:
            time.sleep(0.01)
    virtual.close()

@app.route("/video_feed")
def video_feed():
    def generate():
        while running:
            with frame_lock:
                if latest_frame is None: continue
                _, buffer = cv2.imencode(".jpg", latest_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 50])
            yield (b'--frame\r\n' b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
    return Response(generate(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/stop")
def stop():
    global running
    running = False
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, threaded=True)