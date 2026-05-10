import cv2
import numpy as np
import onnxruntime as ort
from ultralytics import YOLO
from fast_alpr import ALPR

CHARSET = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_'
PAD_CHAR = '_'

class PlateDetector:
    def __init__(self, cfg):
        self.vehicle_detector = YOLO(cfg["models"]["vehicle"])
        self.plate_detector = ALPR(
            detector_model="yolo-v9-t-384-license-plate-end2end",
            ocr_model="global-plates-mobile-vit-v2-model",
        )
        self.ort = ort.InferenceSession(
            cfg["models"]["onnx"],
            providers=['CUDAExecutionProvider', 'CPUExecutionProvider']
        )
        self.ort_input = self.ort.get_inputs()[0].name
        self.conf = cfg["confidence_threshold"]

    def read_plate(self, plate_image):
        plate_rgb = cv2.cvtColor(plate_image, cv2.COLOR_BGR2RGB)
        plate_resized = cv2.resize(plate_rgb, (128, 64))
        plate_float = plate_resized.astype(np.float32)
        input_tensor = np.expand_dims(plate_float, axis=0)
        output = self.ort.run(None, {self.ort_input: input_tensor})[0]
        best_indices = np.argmax(output[0], axis=-1)
        result = ""
        for idx in best_indices:
            char = CHARSET[idx]
            if char != PAD_CHAR:
                result += char
        return result

    def correct_text(self, text):
        text = text.upper().replace(" ", "").replace("-", "").replace("_", "")
        corrections = {'O': '0', 'I': '1', 'S': '5', 'B': '8', 'Z': '2', 'G': '6'}
        result = list(text)
        for i in range(min(2, len(result))):
            result[i] = corrections.get(result[i], result[i])
        return ''.join(result)

    def process_frame(self, img):
        vehicle_classes = [2, 3, 5, 7]
        results = self.vehicle_detector.predict(img, conf=self.conf, verbose=False)

        vehicles = []
        plates = []

        for box in results[0].boxes:
            cls = int(box.cls[0])
            if cls not in vehicle_classes:
                continue

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            vehicles.append((x1, y1, x2, y2))

            crop = img[y1:y2, x1:x2]
            preds = self.plate_detector.predict(crop)
            if not preds:
                continue

            for pred in preds:
                det = pred.detection
                px1, py1 = int(det.bounding_box.x1), int(det.bounding_box.y1)
                px2, py2 = int(det.bounding_box.x2), int(det.bounding_box.y2)

                plate_crop = crop[py1:py2, px1:px2]
                if plate_crop.size == 0:
                    continue

                raw = self.correct_text(self.read_plate(plate_crop))
                plates.append((x1+px1, y1+py1, x1+px2, y1+py2, raw))

        return vehicles, plates