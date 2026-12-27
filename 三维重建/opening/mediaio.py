"""Write frame proofs to Unicode Windows paths with OpenCV."""
from pathlib import Path
def save_png(file,pixels):
    import cv2
    ok,stream=cv2.imencode('.png',pixels)
    if not ok:raise IOError(file)
    Path(file).write_bytes(stream.tobytes())
