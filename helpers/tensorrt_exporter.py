from ultralytics import YOLO

YOLO('./checkpoints/zeyadcode.pt').export(
    format='engine', 
    device=0, 
    half=True, 
    imgsz=640,
    workspace=2  # Reduce from default 4GB to 2GB
)
