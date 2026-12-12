"""Only setup scripts import this module. Apps never download anything."""

import hashlib
from pathlib import Path
import time
from urllib.request import Request, urlopen


def download_file(url, destination, sha256=None):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        if sha256 is None or file_hash(destination) == sha256:
            print(f"Already present: {destination.name}", flush=True)
            return destination
    partial = destination.with_suffix(destination.suffix + ".part")
    for attempt in range(3):
        try:
            print(f"Downloading {destination.name} ...", flush=True)
            request = Request(url, headers={"User-Agent": "CodSoft-AI-Lab-Setup/1.0"})
            with urlopen(request, timeout=120) as response, partial.open("wb") as output:
                while chunk := response.read(1024 * 1024):
                    output.write(chunk)
            if sha256 and file_hash(partial) != sha256:
                raise ValueError(f"Checksum mismatch: {destination.name}")
            partial.replace(destination)
            return destination
        except (OSError, ValueError) as error:
            if attempt == 2:
                raise RuntimeError(f"Download failed: {destination.name}: {error}") from error
            time.sleep(2)


def file_hash(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()
