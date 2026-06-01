class AppConfig:
    def __init__(self):
        self.WIDTH = 640
        self.HEIGHT = 360
        self.FPS = 15
        self.MODE = "fast"
        self.TARGET_FACE = "static/assets/target.jpg"

    def update(self, width, height, fps, mode, target_path):
        self.WIDTH = int(width)
        self.HEIGHT = int(height)
        self.FPS = int(fps)
        self.MODE = mode
        self.TARGET_FACE = target_path

# Buat satu instance global untuk diimpor ke file lain
config = AppConfig()