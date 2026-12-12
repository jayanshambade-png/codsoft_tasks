from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from captioner import extract_hashtags, generate_captions


def main():
    assert generate_captions(BytesIO(b"This is not an image"))["error"] == "Invalid or corrupted image file."
    with TemporaryDirectory() as temporary:
        fake = Path(temporary) / "corrupted.png"
        fake.write_text("A text file pretending to be a PNG.")
        assert generate_captions(fake)["error"] == "Invalid or corrupted image file."
    sample = Path(__file__).resolve().parent / "sample_images" / "astronaut.png"
    with patch("socket.socket.connect", side_effect=AssertionError("Network access forbidden during inference")):
        result = generate_captions(sample)
    assert result.get("error") is None, result
    assert len(result["captions"]) == 3 and all(isinstance(c, str) and c.strip() for c in result["captions"])
    assert result["latency_sec"] >= 0
    assert len(result["hashtags"]) == len(set(result["hashtags"]))
    assert extract_hashtags("A dog, with a DOG on the grass.") == ["#dog", "#grass"]
    print("PASS captioner: 3 real CPU beam captions; invalid image; hashtags; sockets blocked")
    print("Top caption: " + result["captions"][0])


if __name__ == "__main__":
    main()
