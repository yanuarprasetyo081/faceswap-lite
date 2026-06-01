import pyvirtualcam
import numpy as np
import cv2  # <--- INI YANG KURANG

class VirtualCam:
    def __init__(self, width=640, height=360, fps=15, device=None):
        try:
            self.cam = pyvirtualcam.Camera(width=width, height=height, fps=fps, device=device)
            print(f"VirtualCam started: {width}x{height} @ {fps} FPS, device={self.cam.device}")
        except Exception as e:
            print(f"Error initializing Virtual Camera: {e}")
            raise RuntimeError("Gagal menginisialisasi kamera virtual.")

    def send(self, frame):
        """Mengirim frame ke virtual camera dengan konversi warna yang aman."""
        if frame is None:
            return

        try:
            # Pastikan frame dalam format yang benar (BGR ke RGB untuk pyvirtualcam)
            if frame.ndim == 3 and frame.shape[2] == 3:
                # Sekarang cv2 sudah terdefinisi, fungsi ini akan berjalan lancar
                rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.cam.send(rgb)
                self.cam.sleep_until_next_frame()
        except Exception as e:
            print(f"VirtualCam send error: {e}")

    def close(self):
        """Menutup kamera virtual dengan aman."""
        if hasattr(self, 'cam'):
            self.cam.close()
            print("VirtualCam closed.")