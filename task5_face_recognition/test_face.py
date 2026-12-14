import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np
from face_engine import FaceEngine, read_image


def main():
    root = Path(__file__).resolve().parent
    with TemporaryDirectory() as temporary:
        log = Path(temporary) / "attendance.csv"
        with patch("socket.socket.connect", side_effect=AssertionError("Network access forbidden during inference")):
            engine = FaceEngine(log_path=log)
            assert engine.embeddings and all(e.shape == (1, 128) for refs in engine.embeddings.values() for e in refs)
            blank = np.zeros((320, 320, 3), dtype=np.uint8)
            _, faces = engine.process_image(blank)
            assert faces == [] and not log.exists()
            reference = read_image(root / "known_faces/Demo_Astronaut/reference.png")
            original = reference.copy()
            annotated, faces = engine.process_image(reference)
            assert len(faces) == 1 and faces[0]["known"] and faces[0]["name"] == "Demo_Astronaut"
            assert faces[0]["score"] > 0.9 and len(faces[0]["landmarks"]) == 5
            assert np.array_equal(reference, original) and not np.array_equal(annotated, original)
            with log.open(newline="", encoding="utf-8") as stream:
                rows = list(csv.DictReader(stream))
            assert len(rows) == 1 and rows[0]["Name"] == "Demo_Astronaut" and rows[0]["Timestamp"]
            engine.process_image(reference, log_to_csv=False)
            with log.open(newline="", encoding="utf-8") as stream:
                assert len(list(csv.DictReader(stream))) == 1
            unknown = read_image(root / "sample_images/unknown_grace_hopper.jpg")
            _, faces = engine.process_image(unknown, log_to_csv=False)
            assert faces and all(not f["known"] for f in faces)
            unenrolled = FaceEngine(known_dir=Path(temporary) / "empty", log_path=log)
            _, faces = unenrolled.process_image(reference, log_to_csv=False)
            assert faces and faces[0]["score"] is None and not faces[0]["known"]
            try:
                engine.process_image(None)
            except ValueError:
                pass
            else:
                raise AssertionError("Invalid input must be rejected")
            engine.clear_log()
            assert log.read_text().strip() == "Name,Confidence,Timestamp"
    print("PASS face: real YuNet + SFace; 128-D enrollment; blank/known/unknown; landmarks; CSV; sockets blocked")


if __name__ == "__main__":
    main()
