import threading
import time
import queue
import av

from logger import log
import config

class Camera:

    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.running = False
        self.thread = None
        self.container = None
        self.stream = None
        self.width = 0
        self.height = 0
        self.fps = 30.0
        self.connected = False
        self.frame_counter = 0
        self.fps_timer = time.time()
        self.options = {
            "rtsp_transport": "tcp",
            "fflags": "nobuffer",
            "flags": "low_delay",
            "reorder_queue_size": "0",
            "max_delay": "0",
            "buffer_size": "0",
            "stimeout": "5000000",
            "timeout": "5000000"
        }

    def start(self):
        if self.running:
            return
        self.running = True
        self.thread = threading.Thread(
            target=self.worker,
            daemon=True
        )
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)
        self.disconnect()

    def connect(self):
        log.info("Connecting to camera...")
        self.container = av.open(
            config.get_rtsp_url(),
            mode="r",
            options=self.options
        )
        self.stream = self.container.streams.video[0]
        self.stream.thread_type = "AUTO"
        codec = self.stream.codec_context
        self.width = codec.width
        self.height = codec.height
        try:
            self.fps = float(self.stream.average_rate)
        except Exception:
            self.fps = 30.0
        self.connected = True
        log.info(f"Connected {self.width}x{self.height} {self.fps:.1f} FPS")

    def disconnect(self):
        self.connected = False
        if self.container:
            try:
                self.container.close()
            except Exception:
                pass
        self.container = None
        self.stream = None

    def worker(self):
        while self.running:
            try:
                if not self.connected:
                    self.connect()
                self.decode_loop()
            except Exception as e:
                log.warning(f"Потеряно соединение с камерой: {e}. Переподключение...")
                self.disconnect()
                if not self.running:
                    break
                delay = config.settings['reconnect_delay']
                log.info(f"Reconnect in {delay}s...")
                time.sleep(delay)

    def decode_loop(self):
        for frame in self.container.decode(video=0):
            if not self.running:
                break
            try:
                image = frame.to_ndarray(format="bgr24")
            except Exception as e:
                log.exception(e)
                continue
            self.pipeline.push(image)
            self.update_fps()
        raise RuntimeError("Video stream ended")

    def update_fps(self):
        self.frame_counter += 1
        now = time.time()
        if now - self.fps_timer < 1:
            return
        fps = self.frame_counter / (now - self.fps_timer)
        log.debug("Camera FPS: %.2f | Resolution: %dx%d", fps, self.width, self.height)
        self.frame_counter = 0
        self.fps_timer = now

    @property
    def resolution(self):
        return self.width, self.height

    @property
    def is_connected(self):
        return self.connected