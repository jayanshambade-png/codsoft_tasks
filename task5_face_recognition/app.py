from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageOps
import streamlit as st
from face_engine import FaceEngine, LOG_PATH

HERE = Path(__file__).resolve().parent
st.set_page_config(page_title="VisionID", page_icon="🪪", layout="wide")
st.html('<style>[data-testid="stCaptionContainer"] { opacity: 1; }</style>')
st.title("VisionID")
st.write("Face detection, reference matching, and attendance in one workspace.")


@st.cache_resource
def resources():
    return FaceEngine()


image_control, match_control, reference_control = st.columns([2, 2, 1], gap="medium")
with image_control:
    upload = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"])
    fixtures = {
        "Enrolled astronaut": HERE / "known_faces/Demo_Astronaut/reference.png",
        "Unenrolled portrait": HERE / "sample_images/unknown_grace_hopper.jpg",
        "Degraded portrait": HERE / "sample_images/threshold_probe.png",
    }
    selected = st.selectbox("Bundled Sample", list(fixtures), disabled=upload is not None)
with match_control:
    threshold = st.slider("Match Threshold", 0.20, 0.70, 0.36, 0.02)
    log_enabled = st.toggle("Record Attendance", value=True)
with reference_control:
    if st.button("Reload Known Faces", width="stretch"):
        resources.clear()
        st.session_state.pop("face_result", None)

try:
    engine = resources()
except (OSError, RuntimeError, cv2.error) as error:
    st.error(str(error))
    st.stop()
reference_control.caption(f"{len(engine.embeddings)} enrolled labels")
for warning in engine.enrollment_notes:
    st.warning(warning)

data = upload.getvalue() if upload else fixtures[selected].read_bytes() if fixtures[selected].exists() else None
original = None
if data:
    try:
        with Image.open(BytesIO(data)) as image:
            if image.width * image.height > 25_000_000:
                raise ValueError("Image exceeds 25 megapixels")
            original = ImageOps.exif_transpose(image).convert("RGB")
            original.thumbnail((1600, 1600))
    except (OSError, ValueError, Image.DecompressionBombError):
        st.error("Choose a valid JPG, PNG, or WebP image under 25 megapixels.")
        data = None

with st.container(border=True):
    input_stage, output_stage = st.columns(2, gap="large")
    with input_stage:
        st.subheader("Input Image")
        st.space(40)
        if original:
            st.image(original, width="stretch")
        else:
            st.info("Upload an image or choose a bundled sample.")
    with output_stage:
        st.subheader("Detected Faces & 5-Point Landmarks")
        if st.button("Analyze Faces", type="primary", disabled=data is None):
            st.session_state.pop("face_result", None)
            try:
                with st.spinner("Detecting and matching faces…"):
                    image_bgr = cv2.cvtColor(np.array(original), cv2.COLOR_RGB2BGR)
                    annotated, detections = engine.process_image(image_bgr, threshold, log_enabled)
                st.session_state.face_result = (data, threshold, annotated, detections)
            except (OSError, ValueError, cv2.error) as error:
                st.error(f"Analysis could not finish. {error}")
        saved = st.session_state.get("face_result")
        current = data is not None and saved is not None and saved[0] == data and saved[1] == threshold
        if current:
            st.image(cv2.cvtColor(saved[2], cv2.COLOR_BGR2RGB), width="stretch")
        else:
            st.write("Choose Analyze Faces to view the annotated result.")

detections = saved[3] if current else []
count, recognized, unknown = st.columns(3)
count.metric("Faces Detected", len(detections), border=True)
recognized.metric("Recognized", sum(face["known"] for face in detections), border=True)
unknown.metric("Unknown", sum(not face["known"] for face in detections), border=True)
if current and not detections:
    st.info("No faces detected. Try a clear, front-facing portrait.")
for face in detections:
    score = f"{face['score']:.3f}" if face["score"] is not None else "—"
    st.caption(f"{face['name']} · Similarity {score} · Threshold {threshold:.2f}")

comparison = HERE / "sample_images/threshold_comparison.png"
if comparison.exists():
    with st.expander("Threshold comparison"):
        st.image(str(comparison), width="stretch")

st.subheader("Attendance Log")
try:
    frame = pd.read_csv(LOG_PATH) if LOG_PATH.exists() else pd.DataFrame(columns=["Name", "Confidence", "Timestamp"])
    st.dataframe(frame, hide_index=True, width="stretch")
    download, clear = st.columns([1, 1])
    download.download_button("Download CSV", frame.to_csv(index=False).encode("utf-8"), "attendance_log.csv", "text/csv")
    if clear.button("Clear Log", disabled=frame.empty):
        engine.clear_log()
        st.rerun()
except (OSError, pd.errors.ParserError, pd.errors.EmptyDataError) as error:
    st.error(f"The attendance log could not be read. {error}")
