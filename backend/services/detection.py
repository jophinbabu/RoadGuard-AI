import io
from PIL import Image
from ultralytics import YOLO

def load_model(model_path: str):
    try:
        model = YOLO(model_path)
        return model
    except Exception as e:
        print(f"Error loading model from {model_path}: {e}")
        return None

def run_inference(model, image_bytes: bytes, confidence_threshold: float = 0.6):
    if not model:
        return []

    try:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
        results = model(image, conf=confidence_threshold)
        detections = []
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                cls_id = int(box.cls[0].item())
                class_name = result.names[cls_id]
                confidence = float(box.conf[0].item())
                xyxy = box.xyxy[0].tolist()
                
                detections.append({
                    "defect_type": class_name,
                    "confidence": confidence,
                    "bbox": xyxy
                })
        
        return detections
    except Exception as e:
        print(f"Error during inference: {e}")
        return []
