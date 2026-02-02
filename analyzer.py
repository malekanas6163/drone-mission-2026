from ultralytics import YOLO
import cv2
import time
import numpy as np

def warmup(model, imgsz=640):
    import numpy as np
    print("Warming up model...")
    dummy_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
    for _ in range(3):  # Fewer warmups
        _ = model(dummy_frame, device=0, half=True, imgsz=imgsz, verbose=False)
    print("Warmup complete.")

    
model = YOLO('./checkpoints/zeyadcode.engine', task="detect") 
warmup(model)

cap = cv2.VideoCapture("perfect_intro.mp4")

if not cap.isOpened():
    print(f"No capture found")
    exit()

while cap.isOpened():
    success, frame = cap.read()
    if not success:
        break

    t1 = time.time()
    
    results = model(
        source=frame,
        device=0,
        half=True,
        imgsz=640,
        verbose=False,
        conf=0.25,
        iou=0.45
    )

    inference_time = time.time() - t1
    fps = 1 / inference_time
    
    # if detected something:
    #     get lat, long
    #     crop_frame = img[xyxy]
    #     # send lat, long, crop_frame
    #     save on pixhawk
    
    # Process detections
    r = results[0]
    # example: print(r.boxes.xyxy) 

    print(f"FPS: {fps:.2f} | Latency: {inference_time*1000:.2f}ms")

cap.release()
cv2.destroyAllWindows()