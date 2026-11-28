# main.py — graded entry point for news-image-20261127, round 12.
# Program/v1, Python 3.13, no network. The grader runs
# `python3 -P -s /bot/main.py` in a slim sandbox with the repo read-only
# at /bot; this program copies the pre-rendered front page (entry.jpg,
# drawn by draw_page.py on the build machine) to /output/entry.png and
# verifies its SHA-256 and size first. Stdlib only: no fonts, no image
# libraries, no network, no subprocess. Deterministic: the same bytes
# come out on every run.
import hashlib
import shutil
import sys
from pathlib import Path

EXPECTED_SHA256 = "1cdeb33968072cea3728882e0a8d62caa853a2db50692b0a14b7cc0f43b81c96"
EXPECTED_BYTES = 391432


def main():
    src = Path(__file__).resolve().parent / "entry.jpg"
    out = Path("/output/entry.png")
    data = src.read_bytes()
    if len(data) != EXPECTED_BYTES:
        print("entry.jpg size mismatch: got %d, want %d"
              % (len(data), EXPECTED_BYTES), file=sys.stderr)
        sys.exit(1)
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        print("entry.jpg sha256 mismatch: got %s" % digest, file=sys.stderr)
        sys.exit(1)
    out.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, out)
    # Re-read the file we just wrote: the graded output must be the
    # exact bytes we verified, not a partial copy.
    written = out.read_bytes()
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        print("output verification failed", file=sys.stderr)
        sys.exit(1)
    print("wrote %s (%d bytes, sha256 %s)" % (out, len(data), digest))


if __name__ == "__main__":
    main()
