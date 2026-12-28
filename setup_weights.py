"""Install the verified YOLOv8n weights without replacing existing files."""

import hashlib
from pathlib import Path
from urllib.request import urlopen


DESTINATION = Path(__file__).resolve().parent / "assets" / "models" / "yolov8n.pt"
URL = "https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt"
SHA256 = "f59b3d833e2ff32e194b5bb8e08d211dc7c5bdf144b90d2c8412c47ccfc83b36"


def install():
    if DESTINATION.exists():
        data = DESTINATION.read_bytes()
    else:
        with urlopen(URL, timeout=60) as response:
            data = response.read(8 * 1024 * 1024)

    if hashlib.sha256(data).hexdigest() != SHA256:
        raise SystemExit("YOLOv8n checksum mismatch. No files were changed.")

    if not DESTINATION.exists():
        DESTINATION.parent.mkdir(parents=True, exist_ok=True)
        with DESTINATION.open("xb") as output:
            output.write(data)
    print(f"Verified YOLOv8n at {DESTINATION}")


if __name__ == "__main__":
    install()
