import copy
from queue import Queue, Full, Empty
from threading import Lock

class Pipeline:

    def __init__(self):
        self.consumers = []
        self.lock = Lock()

    def subscribe(self, needs_copy=False, maxsize=1):
        q = Queue(maxsize=maxsize)
        with self.lock:
            self.consumers.append((q, needs_copy))
        return q

    def unsubscribe(self, q):
        with self.lock:
            self.consumers = [
                (queue, needs_copy)
                for queue, needs_copy in self.consumers
                if queue != q
            ]

    def push(self, frame):
        with self.lock:
            for q, needs_copy in self.consumers:
                out_frame = frame.copy() if needs_copy else frame
                if q.full():
                    try:
                        q.get_nowait()
                    except Empty:
                        pass
                try:
                    q.put_nowait(out_frame)
                except Full:
                    pass
