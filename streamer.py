import asyncio
import cv2
import uvicorn
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from contextlib import asynccontextmanager

# Import your corrected fake library
from open_gopro_fake import WiredGoPro, BufferlessVideoCapture
from open_gopro_fake import StreamType, WebcamStreamOptions, WebcamProtocol

# Global variable
gopro_capture = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global gopro_capture
    async with WiredGoPro() as gopro:
        # 1. Start the stream
        await gopro.start_stream(
            stream_type=StreamType.WEBCAM,
            options=WebcamStreamOptions(protocol=WebcamProtocol.TS),
        )
        
        # 2. Give the GoPro UDP stream 2 seconds to stabilize before connecting OpenCV
        print("Waiting for UDP stream to stabilize...")
        await asyncio.sleep(2)
        
        # 3. Initialize capture
        gopro_capture = BufferlessVideoCapture(
            source=gopro.url,
            protocol=BufferlessVideoCapture.Protocol.TS,
        )
        
        print("GoPro Stream Started. Server Ready.")
        yield
        
        # 4. Cleanup
        if gopro_capture:
            gopro_capture.release()
        await gopro.streaming.stop_active_stream()
        print("GoPro Stream Stopped.")

app = FastAPI(lifespan=lifespan)

async def generate_frames():
    """Async generator for max performance streaming."""
    while True:
        if gopro_capture:
            # Non-blocking read from our new method
            frame = gopro_capture.read()
            
            if frame is not None:
                # Encode to JPEG
                success, buffer = cv2.imencode('.jpg', frame)
                if success:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + buffer.tobytes() + b'\r\n')
            else:
                # No frame ready yet, tiny sleep to prevent CPU 100% lock
                await asyncio.sleep(0.001)
        else:
            await asyncio.sleep(0.1)

@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)