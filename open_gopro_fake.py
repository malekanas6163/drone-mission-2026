import asyncio  
import requests  
import cv2  
import threading  
import collections
import time  
  
# Mocking the models/types your script expects  
class StreamType: WEBCAM = "webcam"  
class WebcamProtocol: TS = "ts"  
class WebcamStreamOptions:  
    def __init__(self, protocol): self.protocol = protocol  
  
class WiredGoPro:  
    def __init__(self):  
        # Use the correct IP from your previous logs  
        self.ip = "172.20.191.51"  # Changed from 172.26.126.51  
        self.base_url = f"http://{self.ip}:8080"  
        self.streaming = self  
        self.url = "udp://@0.0.0.0:8554"  
        self.stop_event = None  # Initialize to None  
        self.keep_alive_thread = None  
  
    async def __aenter__(self):  
        return self  
  
    async def __aexit__(self, exc_type, exc, tb):  
        await self.stop_active_stream()  
  
    async def start_stream(self, stream_type, options):  
        print(f"Connecting to GoPro at {self.ip}...")  
        try:  
            # Enable wired USB control first  
            requests.get(f"{self.base_url}/gopro/camera/control/wired_usb?p=1", timeout=5)  
            # Start webcam with TS protocol  
            requests.get(f"{self.base_url}/gopro/webcam/start?protocol=TS", timeout=5)  
              
            # Initialize keep-alive only after successful start  
            self.stop_event = threading.Event()  
            self.keep_alive_thread = threading.Thread(target=self._keep_alive, daemon=True)  
            self.keep_alive_thread.start()  
            print("Stream started.")  
        except Exception as e:  
            print(f"Failed to start stream: {e}")  
            raise  
  
    def _keep_alive(self):  
        while not self.stop_event.is_set():  
            try:  
                requests.get(f"{self.base_url}/gopro/webcam/keep_alive", timeout=5)  
                time.sleep(3)  
            except:  
                break  
  
    async def stop_active_stream(self):  
        if self.stop_event:  # Check if initialized  
            self.stop_event.set()  
        try:  
            requests.get(f"{self.base_url}/gopro/webcam/stop", timeout=5)  
            print("Stream stopped.")  
        except:  
            pass  
  
class BufferlessVideoCapture:
    class Protocol: TS = "ts"
    def __init__(self, source, protocol=None):
        # Enforce FFMPEG backend for faster stream opening
        self.cap = cv2.VideoCapture(source, cv2.CAP_FFMPEG)
        self.q = collections.deque(maxlen=1)
        self.running = True
        self.thread = threading.Thread(target=self._update, daemon=True)
        self.thread.start()

    def _update(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                # If stream drops, wait briefly to save CPU then retry
                time.sleep(0.005) 
                continue
            self.q.append(frame)

    def read(self):
        """Non-blocking read. Returns None if no frame is ready."""
        try:
            return self.q[-1] # Always take the newest frame
        except IndexError:
            return None
            
    def release(self):
        self.running = False
        if self.cap.isOpened():
            self.cap.release()