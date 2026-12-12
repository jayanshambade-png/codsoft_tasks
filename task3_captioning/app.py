from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))

from PIL import Image, ImageOps
import streamlit as st
from captioner import load_model, generate_captions

HERE = Path(__file__).resolve().parent
st.set_page_config(page_title="VisionCaption Studio", page_icon="🖼️", layout="wide")
st.html('<style>[data-testid="stCaptionContainer"] { opacity: 1; }</style>')
st.title("VisionCaption Studio")
st.write("Turn an image into a caption. Compare the leading interpretations.")
source_mode = st.segmented_control("Input Source", ["Upload Image", "Sample Gallery"], default="Sample Gallery")


@st.cache_resource
def resources():
    return load_model()


col_img, col_out = st.columns(2, gap="large")
data = None
with col_img, st.container(border=True):
    if source_mode == "Upload Image":
        upload = st.file_uploader("Upload Image", type=["jpg", "jpeg", "png", "webp"])
        if upload:
            data = upload.getvalue()
    else:
        samples = sorted(p for p in (HERE / "sample_images").glob("*") if p.suffix.lower() in {".jpg", ".png", ".webp"})
        labels = {"astronaut": "Astronaut", "cat": "Chelsea the cat", "crowded_street": "Crowded street",
                  "low_light": "Low-light portrait", "optical_illusion": "Café Wall pattern"}
        sample = st.selectbox("Sample Image", samples, format_func=lambda p: labels.get(p.stem, p.stem)) if samples else None
        if sample:
            data = sample.read_bytes()
    if data:
        try:
            with Image.open(BytesIO(data)) as image:
                if image.width * image.height > 25_000_000:
                    raise ValueError("Image exceeds 25 megapixels")
                preview = ImageOps.exif_transpose(image).convert("RGB")
            st.image(preview, width="stretch")
        except (OSError, ValueError, Image.DecompressionBombError):
            st.error("Choose a valid JPG, PNG, or WebP image under 25 megapixels.")
            data = None
    else:
        st.info("Choose an image to begin.")

with col_out, st.container(border=True):
    st.subheader("Caption Results")
    if st.button("Generate Captions", type="primary", disabled=data is None, width="stretch"):
        st.session_state.pop("caption_result", None)
        try:
            with st.spinner("Generating captions…"):
                result = generate_captions(BytesIO(data), resources())
        except (OSError, RuntimeError, ValueError) as error:
            result = {"error": str(error)}
        st.session_state.caption_result = (data, result)

    saved = st.session_state.get("caption_result")
    if data and saved and saved[0] == data:
        result = saved[1]
        if result.get("error"):
            st.error(result["error"])
        else:
            st.markdown("**Primary Caption**")
            st.info(result["captions"][0])
            st.markdown("**Top-3 Beam Search Candidates**")
            for rank, text in enumerate(result["captions"], 1):
                st.write(f"**Rank {rank}** · {text}")
            st.markdown("**Generated Hashtags**")
            st.markdown(" ".join(f"`{tag}`" for tag in result["hashtags"]))
            st.caption(f"Inference time · {result['latency_sec']:.2f} seconds")
    else:
        st.write("Choose Generate Captions to see the primary caption and ranked candidates.")
