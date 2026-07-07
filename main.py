import signal
import sys
import time
import argparse

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QTimer

from camera import Camera
from pipeline import Pipeline
from logger import log
from gui import MainWindow
from virtual_camera import VirtualCamera
import config

def parse_args():
    parser = argparse.ArgumentParser(description="SecurityCam2Webcam")
    parser.add_argument("--headless", action="store_true", help="Run without GUI")
    return parser.parse_args()

def main():
    args = parse_args()
    pipeline = Pipeline()
    camera = Camera(pipeline)
    virtual = VirtualCamera(
        pipeline,
        1920,
        1080,
        30
    )
    if args.headless:
        camera.start()
        virtual.start()
        log.info("Running in HEADLESS mode... Press Ctrl+C to exit.")
        running = True
        def shutdown(*_):
            nonlocal running
            running = False
            log.info("Stopping...")
            virtual.stop()
            camera.stop()
        signal.signal(signal.SIGINT, shutdown)
        signal.signal(signal.SIGTERM, shutdown)
        try:
            while running:
                time.sleep(1)
        except KeyboardInterrupt:
            shutdown()
    else:
        app = QApplication(sys.argv)
        from style import get_style
        app.setStyleSheet(get_style(config.settings.get('theme', 'dark')))
        window = MainWindow(pipeline, camera, virtual)
        window.show()
        
        virtual.start()
        
        if not config.settings.get('password'):
            log.info("First launch detected. Waiting for user to configure settings.")
            QTimer.singleShot(500, window.open_settings)
        else:
            camera.start()

        def shutdown_gui(*_):
            log.info("Stopping...")
            window.close()
            virtual.stop()
            camera.stop()
            QApplication.quit()
        signal.signal(signal.SIGINT, shutdown_gui)
        signal.signal(signal.SIGTERM, shutdown_gui)
        timer = QTimer()
        timer.start(500)
        timer.timeout.connect(lambda: None)
        log.info("Running GUI mode... Press Ctrl+C or close the window to exit.")
        sys.exit(app.exec())

if __name__ == "__main__":
    main()