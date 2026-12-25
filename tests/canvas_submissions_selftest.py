#!/usr/bin/env python3
"""The submissions export keeps every picture (python3 tests/canvas_submissions_selftest.py).
Two pictures pasted into one answer under the same name both land on disk
(2026-12-25: the second used to overwrite the first)."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
import canvas_submissions as cs   # noqa: E402


def main():
    cs.cq.HOST = "https://canvas.test"
    cs.fetch = lambda url, auth: url.encode()
    with tempfile.TemporaryDirectory() as d:
        names = [cs.download_linked(fid, "v", "image.png", d, "q2_pasted") for fid in ("1", "2", "3")]
        assert names == ["q2_pasted_image.png", "q2_pasted_image_2.png", "q2_pasted_image_3.png"], names
        kept = {open(os.path.join(d, n)).read() for n in names}
        assert len(kept) == 3, "a picture was overwritten"
    print("canvas_submissions: 3 pictures of one name, 3 files kept")


if __name__ == "__main__":
    main()
