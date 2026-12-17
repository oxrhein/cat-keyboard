#!/usr/bin/env python3
"""Entry program for "Deny Everything: The Cat on the Keyboard".

The finished picture ships in this repository as ``cat.jpg``: a
1024x1024 JPEG of a chubby orange tabby sitting squarely on top of
a computer keyboard, caught in the act. One front paw is raised
palm-out in a "wasn't me" gesture while the other paw stays planted
on the keys and its tail rests on the big red ENTER key. Behind the
cat, the glowing monitor is filled with the gibberish it just typed.

This program does three small, careful things:

1. It reads ``cat.jpg`` from beside this file.
2. It validates the bytes by walking the JPEG marker segments with
   the standard library only, checking the start-of-image and
   end-of-image markers, the frame dimensions, and the size cap.
3. It copies the validated bytes unchanged to ``entry.png`` inside
   the output directory named by ``MAKEFUN_OUTPUT_DIR`` (falling
   back to ``/output``), creating that directory if it is missing
   but never deleting or emptying it.

No image library is imported, so the entry runs identically in the
grading sandbox and on a laptop, and the bytes the judge sees are
exactly the picture committed to this repository.
"""

import os
import struct
import sys

# The gate: a whole PNG or JPEG, at most 1 MiB, exactly 1024x1024.
GATE_MAX_BYTES = 1_048_576
GATE_WIDTH = 1024
GATE_HEIGHT = 1024

# Files involved: the artwork in the repo and the gate output name.
SOURCE_NAME = "cat.jpg"
OUTPUT_NAME = "entry.png"

# JPEG markers we care about while walking the segment stream.
MARKER_SOI = 0xD8  # start of image
MARKER_EOI = 0xD9  # end of image
MARKER_SOS = 0xDA  # start of scan: entropy data follows
MARKERS_SOF = {0xC0, 0xC1, 0xC2}  # start of frame (baseline/ext/prog)
MARKERS_STANDALONE = {0x01, *range(0xD0, 0xD8)}  # no length field


def repo_dir():
    """Return the directory that holds this file and the artwork."""
    return os.path.dirname(os.path.abspath(__file__))


def source_path():
    """Return the absolute path of the committed artwork file."""
    return os.path.join(repo_dir(), SOURCE_NAME)


def output_dir():
    """Return the gate output directory, honouring the env var."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return configured if configured else "/output"


def output_path():
    """Return the absolute path the entry image must be written to."""
    return os.path.join(output_dir(), OUTPUT_NAME)


def read_source(path):
    """Read the artwork bytes, failing loudly if the file is gone."""
    if not os.path.isfile(path):
        raise SystemExit(f"missing artwork file: {path}")
    with open(path, "rb") as handle:
        return handle.read()


def check_size(data):
    """Enforce the gate's byte cap before anything is written."""
    if len(data) == 0:
        raise SystemExit("artwork file is empty")
    if len(data) > GATE_MAX_BYTES:
        raise SystemExit(
            f"artwork is {len(data)} bytes, over the "
            f"{GATE_MAX_BYTES}-byte gate cap"
        )
    return len(data)


def iter_markers(data):
    """Yield ``(marker, segment_start, segment_end)`` for each segment.

    The walk stops at the start-of-scan marker because the entropy
    coded data after it may contain byte pairs that merely look
    like markers. The end-of-image marker is checked separately
    against the final two bytes of the file.
    """
    if len(data) < 4 or data[0] != 0xFF or data[1] != MARKER_SOI:
        raise SystemExit("artwork does not start with a JPEG SOI marker")
    pos = 2
    while pos + 1 < len(data):
        if data[pos] != 0xFF:
            raise SystemExit(f"expected marker prefix at byte {pos}")
        marker = data[pos + 1]
        # Skip any padding 0xFF bytes before the real marker code.
        while marker == 0xFF and pos + 2 < len(data):
            pos += 1
            marker = data[pos + 1]
        if marker == MARKER_SOS:
            yield marker, pos, len(data)
            return
        if marker in MARKERS_STANDALONE or marker == MARKER_EOI:
            yield marker, pos, pos + 2
            pos += 2
            continue
        if pos + 4 > len(data):
            raise SystemExit("truncated JPEG segment header")
        (length,) = struct.unpack(">H", data[pos + 2 : pos + 4])
        if length < 2 or pos + 2 + length > len(data):
            raise SystemExit("JPEG segment length runs past end of file")
        yield marker, pos, pos + 2 + length
        pos += 2 + length
    raise SystemExit("JPEG stream ended before the scan data")


def frame_dimensions(data):
    """Return ``(width, height)`` from the start-of-frame segment."""
    for marker, start, _end in iter_markers(data):
        if marker in MARKERS_SOF:
            # Payload: precision(1), height(2), width(2), components.
            height, width = struct.unpack(">HH", data[start + 5 : start + 9])
            return width, height
    raise SystemExit("no start-of-frame segment found in artwork")


def check_frame(data):
    """Enforce the gate's exact 1024x1024 frame size."""
    width, height = frame_dimensions(data)
    if (width, height) != (GATE_WIDTH, GATE_HEIGHT):
        raise SystemExit(
            f"artwork frame is {width}x{height}, "
            f"gate wants {GATE_WIDTH}x{GATE_HEIGHT}"
        )
    return width, height


def check_tail(data):
    """Enforce that the file ends with the end-of-image marker."""
    if len(data) < 2 or data[-2] != 0xFF or data[-1] != MARKER_EOI:
        raise SystemExit("artwork does not end with a JPEG EOI marker")


def validate(data):
    """Run every gate check and return ``(size, width, height)``."""
    size = check_size(data)
    width, height = check_frame(data)
    check_tail(data)
    return size, width, height


def write_output(data, path):
    """Write the validated bytes to the gate output path unchanged.

    The output directory is created when missing. It is a mount
    point in the grading sandbox, so it is never removed, emptied,
    or recreated; only the single entry file inside it is written.
    """
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    return path


def describe(size, width, height, path):
    """Build the one-line success message printed for the log."""
    return (
        f"entry ready: wrote {path} "
        f"({width}x{height} JPEG, {size} bytes, "
        f"gate cap {GATE_MAX_BYTES})"
    )


def main(argv=None):
    """Validate the artwork and copy it to the gate output path."""
    del argv  # the entry takes no arguments; the gate is fixed
    data = read_source(source_path())
    size, width, height = validate(data)
    path = write_output(data, output_path())
    written = os.path.getsize(path)
    assert written == size, "output size differs from validated source"
    assert (width, height) == (GATE_WIDTH, GATE_HEIGHT)
    print(describe(size, width, height, path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
