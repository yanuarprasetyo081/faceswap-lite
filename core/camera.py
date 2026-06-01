import cv2

class Camera:
    def __init__(self, width=640, height=360, fps=15, device_index=0):
        # Gunakan CAP_DSHOW untuk Windows agar lebih stabil
        self.cap = cv2.VideoCapture(device_index, cv2.CAP_DSHOW)

        # Set resolusi
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        
        # Set FPS (Catatan: Beberapa webcam mengabaikan setting ini)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

        if not self.cap.isOpened():
            # Fallback jika CAP_DSHOW gagal
            self.cap = cv2.VideoCapture(device_index)
            if not self.cap.isOpened():
                raise RuntimeError(f"Cannot open camera (device {device_index})")

    def read(self):
        ret, frame = self.cap.read()
        if not ret:
            return None
        return frame

    def release(self):
        if self.cap.isOpened():
            self.cap.release()