import threading
import queue
import cv2
import pyvirtualcam
import numpy as np

from logger import log
import config

class VirtualCamera:

    def __init__(self, pipeline, width, height, fps):
        self.queue = pipeline.subscribe(needs_copy=False)
        self.width = width
        self.height = height
        self.fps = max(1, int(fps))
        self.running = False
        self.thread = None
        self.cam = None

    def start(self):
        if self.running:
            return True
        try:
            self.cam = pyvirtualcam.Camera(
                width=self.width,
                height=self.height,
                fps=self.fps,
                fmt=pyvirtualcam.PixelFormat.BGR,
                device=config.settings.get('virtual_device', 'OBS Virtual Camera')
            )
        except Exception as e:
            log.error(f"Failed to start virtual camera: {e}")
            return False
        log.info("Virtual Camera: %s (%dx%d @ %d FPS)", self.cam.device, self.width, self.height, self.fps)
        self.running = True
        self.thread = threading.Thread(
            target=self.worker,
            daemon=True
        )
        self.thread.start()
        return True

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        if self.cam:
            self.cam.close()
        log.info("Virtual camera stopped")

    def worker(self):
        while self.running:
            try:
                frame = self.queue.get(timeout=1)
            except queue.Empty:
                continue
            if frame is None:
                continue
            h, w = frame.shape[:2]
            if w != self.width or h != self.height:
                frame = cv2.resize(
                    frame,
                    (self.width, self.height),
                    interpolation=cv2.INTER_LINEAR
                )
            frame = np.ascontiguousarray(frame)
            try:
                self.cam.send(frame)
                self.cam.sleep_until_next_frame()
            except Exception as e:
                log.exception(e)
                break