import insightface
import cv2
import numpy as np

class FaceSwapper:
    def __init__(self):
        # Menggunakan mode CPU, det_size kecil agar lancar
        self.app = insightface.app.FaceAnalysis(name='buffalo_s', providers=['CPUExecutionProvider'])
        self.app.prepare(ctx_id=0, det_size=(320, 320))
        # Memuat model AI yang sudah Anda download
        self.swapper = insightface.model_zoo.get_model('inswapper_128.onnx')

    def swap(self, frame, source_img):
        source_faces = self.app.get(source_img)
        if not source_faces: return frame
        
        faces = self.app.get(frame)
        if not faces: return frame
        
        # Proses AI melakukan blending otomatis
        res = self.swapper.get(frame, faces[0], source_faces[0], paste_back=True)
        return res