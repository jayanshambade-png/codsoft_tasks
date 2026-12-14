"""YuNet detection and SFace comparison, using only local ONNX files."""

import csv
from datetime import datetime
from functools import lru_cache
from pathlib import Path
from threading import RLock
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
LOG_PATH = HERE / "attendance_log.csv"
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


def read_image(path):
    # imdecode handles Windows paths containing non-ASCII names.
    try:
        return cv2.imdecode(np.fromfile(str(path), dtype=np.uint8), cv2.IMREAD_COLOR)
    except (OSError, cv2.error):
        return None


class FaceEngine:
    def __init__(self, known_dir=None, log_path=None):
        models = HERE / "models"
        detector_file = models / "face_detection_yunet_2023mar.onnx"
        recognizer_file = models / "face_recognition_sface_2021dec.onnx"
        if not detector_file.is_file() or not recognizer_file.is_file():
            raise FileNotFoundError("Face models are missing. Run task5_face_recognition/download_models.py once while online.")
        self.detector = cv2.FaceDetectorYN.create(str(detector_file), "", (320, 320), 0.85, 0.3, 5000)
        self.recognizer = cv2.FaceRecognizerSF.create(str(recognizer_file), "")
        self.log_path = Path(log_path) if log_path is not None else LOG_PATH
        self.embeddings = {}
        self.enrollment_notes = []
        self.lock = RLock()  # OpenCV objects change their input buffers during inference.
        directory = Path(known_dir) if known_dir is not None else HERE / "known_faces"
        for person in sorted(directory.iterdir()) if directory.exists() else []:
            if not person.is_dir():
                continue
            for path in sorted(person.iterdir()):
                if path.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                image = read_image(path)
                if image is None:
                    self.enrollment_notes.append(f"Skipped unreadable reference: {person.name}/{path.name}")
                    continue
                faces = self.detect(image)
                if len(faces) != 1:
                    self.enrollment_notes.append(f"Skipped {person.name}/{path.name}: reference must contain exactly one face.")
                    continue
                self.embeddings.setdefault(person.name, []).append(self.feature(image, faces[0]))

    def detect(self, image):
        self.detector.setInputSize((image.shape[1], image.shape[0]))
        _, faces = self.detector.detect(image)
        return [] if faces is None else faces

    def feature(self, image, face):
        return self.recognizer.feature(self.recognizer.alignCrop(image, face)).copy()

    def process_image(self, image_bgr, threshold=0.36, log_to_csv=True):
        if (not isinstance(image_bgr, np.ndarray) or image_bgr.dtype != np.uint8
                or image_bgr.ndim != 3 or image_bgr.shape[2] != 3 or image_bgr.size == 0):
            raise ValueError("Use a nonempty uint8 BGR image with three color channels.")
        if image_bgr.shape[0] * image_bgr.shape[1] > 25_000_000:
            raise ValueError("Use an image under 25 megapixels.")
        if not isinstance(threshold, (int, float)) or not np.isfinite(threshold) or not 0 <= threshold <= 1:
            raise ValueError("Cosine threshold must be between 0 and 1.")
        with self.lock:
            annotated, detections = image_bgr.copy(), []
            for face in self.detect(image_bgr):
                feature = self.feature(image_bgr, face)
                best_name, best_score = None, -float("inf")
                for name, references in self.embeddings.items():
                    for reference in references:
                        score = float(self.recognizer.match(feature, reference, cv2.FaceRecognizerSF_FR_COSINE))
                        if score > best_score:
                            best_name, best_score = name, score
                known = best_name is not None and best_score >= threshold
                name = best_name if known else "Unknown"
                score = best_score if best_name is not None else None
                label = f"{name} ({score:.2f})" if score is not None else "Unknown (no references)"
                color = (63, 143, 30) if known else (0, 150, 230)
                x, y, width, height = face[:4].astype(int)
                cv2.rectangle(annotated, (x, y), (x + width, y + height), color, 2)
                for lx, ly in face[4:14].reshape(5, 2).astype(int):
                    cv2.circle(annotated, (lx, ly), 3, (220, 60, 190), -1)
                cv2.putText(annotated, label, (max(0, x), max(18, y - 8)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, color, 2)
                detections.append(dict(name=name, score=score, known=known,
                                       detection_score=float(face[14]), bbox=[int(v) for v in face[:4]],
                                       landmarks=face[4:14].reshape(5, 2).tolist()))
            if log_to_csv:
                self.append_log(detections)
            return annotated, detections

    def append_log(self, detections):
        # One row per known name per explicit analysis, even if duplicate faces appear.
        known = {}
        for face in detections:
            if face["known"]:
                known[face["name"]] = max(known.get(face["name"], -1), face["score"])
        if not known:
            return
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        needs_header = not self.log_path.exists() or self.log_path.stat().st_size == 0
        with self.log_path.open("a", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            if needs_header:
                writer.writerow(["Name", "Confidence", "Timestamp"])
            timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
            for name, score in known.items():
                writer.writerow([name, round(score, 3), timestamp])

    def clear_log(self):
        with self.lock:
            self.log_path.write_text("Name,Confidence,Timestamp\n", encoding="utf-8")


@lru_cache(maxsize=1)
def load_engine():
    return FaceEngine()


def process_image(image_bgr, threshold=0.36, log_to_csv=True):
    return load_engine().process_image(image_bgr, threshold, log_to_csv)
