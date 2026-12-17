#!/usr/bin/env python3
"""Gate runner for "I Was Just Warming It", a one-image entry.

The artwork itself is committed next to this script as ``cat.jpg``.
It shows a round orange tabby planted squarely on a keyboard,
staring at the viewer with wide, denying eyes. One front paw is
lifted, palm out, in the universal "wasn't me" pose; the other paw
is still pressing keys, the tail has landed on a big red ENTER
key, and the monitor behind the cat glows with rows of fresh
gibberish. There is no caption, because the alibi in the title is
the whole joke and the picture already tells it.

This script is deliberately small and dependency-free. Its job is
only to move that committed picture to the place the gate reads,
after proving the bytes really satisfy the gate:

* the file is a complete JPEG, opening with the start-of-image
  marker and closing with the end-of-image marker;
* the start-of-frame header inside it declares exactly
  1024 by 1024 pixels;
* the whole file fits under the one-mebibyte size cap.

Validation walks the JPEG marker segments by hand using nothing
but the standard library, so no imaging package has to exist in
the grading sandbox. The validated bytes are then written
unchanged -- byte for byte, no re-encoding -- to ``entry.png``
inside ``$MAKEFUN_OUTPUT_DIR`` (or ``/output`` when the variable
is unset). The output directory is created if needed and is
otherwise left alone: in the sandbox it is a mount point, so it
must never be removed or emptied.
"""

import os
import struct
import sys

# --- Gate contract ---------------------------------------------------
# A whole PNG or JPEG image, no larger than 1 MiB, exactly square
# at 1024x1024. Our committed artwork is a JPEG, so the checks
# below speak JPEG.
MAX_BYTES = 1_048_576
WANTED_WIDTH = 1024
WANTED_HEIGHT = 1024

# --- File names ------------------------------------------------------
# The picture as committed, and the name the gate expects out.
ARTWORK_NAME = "cat.jpg"
ENTRY_NAME = "entry.png"
DEFAULT_OUTPUT_DIR = "/output"

# --- JPEG marker codes ----------------------------------------------
# Every segment begins with 0xFF followed by one of these codes.
SOI = 0xD8  # start of image: the first two bytes of the file
EOI = 0xD9  # end of image: the last two bytes of the file
SOS = 0xDA  # start of scan: compressed picture data follows
SOF_CODES = (0xC0, 0xC1, 0xC2)  # start of frame, three flavours
# Restart markers and the temporary marker carry no length field
# and no payload; they are just the two marker bytes.
LENGTHLESS_CODES = frozenset([0x01, *range(0xD0, 0xD8)])


def script_dir():
    """Return the folder containing this script and the artwork.

    Resolving relative to ``__file__`` (rather than the current
    working directory) means the entry works no matter where the
    grader chooses to launch it from.
    """
    return os.path.dirname(os.path.abspath(__file__))


def artwork_path():
    """Return the absolute path of the committed picture."""
    return os.path.join(script_dir(), ARTWORK_NAME)


def gate_dir():
    """Return where the entry image belongs.

    ``MAKEFUN_OUTPUT_DIR`` wins when it is set to something
    non-blank; otherwise the conventional ``/output`` is used.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    if configured:
        return configured
    return DEFAULT_OUTPUT_DIR


def gate_path():
    """Return the full path of the file the gate will read."""
    return os.path.join(gate_dir(), ENTRY_NAME)


def load_artwork(path):
    """Read the artwork bytes, or stop with a clear message.

    A missing picture is a build error, not something to paper
    over with a placeholder, so this fails loudly and early.
    """
    if not os.path.isfile(path):
        raise SystemExit("artwork not found: " + path)
    with open(path, "rb") as stream:
        return stream.read()


def check_byte_cap(data):
    """Enforce the size cap and return the byte count.

    Both an empty file and an over-cap file are rejected before
    any output is produced.
    """
    size = len(data)
    if size == 0:
        raise SystemExit("artwork file is empty")
    if size > MAX_BYTES:
        raise SystemExit(
            "artwork is %d bytes; gate cap is %d" % (size, MAX_BYTES)
        )
    return size


def check_bookends(data):
    """Enforce the JPEG start-of-image and end-of-image markers.

    A complete JPEG begins ``FF D8`` and ends ``FF D9``. Checking
    both ends catches truncated files that a header-only check
    would happily wave through.
    """
    if len(data) < 4:
        raise SystemExit("artwork is too short to be a JPEG")
    if data[0] != 0xFF or data[1] != SOI:
        raise SystemExit("artwork lacks the JPEG start-of-image marker")
    if data[-2] != 0xFF or data[-1] != EOI:
        raise SystemExit("artwork lacks the JPEG end-of-image marker")


def walk_segments(data):
    """Yield ``(code, start, end)`` for each JPEG header segment.

    ``start`` is the offset of the 0xFF prefix and ``end`` is one
    past the last payload byte. The walk stops when it reaches
    the start-of-scan segment: everything after that is entropy
    coded picture data, where 0xFF bytes occur naturally and must
    not be mistaken for markers. Padding 0xFF bytes before a real
    marker code are skipped, as the format allows.
    """
    pos = 2  # the SOI marker has already been verified
    total = len(data)
    while pos + 1 < total:
        if data[pos] != 0xFF:
            raise SystemExit("expected a marker at byte %d" % pos)
        code = data[pos + 1]
        while code == 0xFF and pos + 2 < total:
            pos += 1
            code = data[pos + 1]
        if code == SOS:
            yield code, pos, total
            return
        if code in LENGTHLESS_CODES or code == EOI:
            yield code, pos, pos + 2
            pos += 2
            continue
        if pos + 4 > total:
            raise SystemExit("truncated JPEG segment header")
        (length,) = struct.unpack(">H", data[pos + 2:pos + 4])
        if length < 2 or pos + 2 + length > total:
            raise SystemExit("JPEG segment runs past end of file")
        yield code, pos, pos + 2 + length
        pos += 2 + length
    raise SystemExit("JPEG ended before any scan data")


def frame_size(data):
    """Return ``(width, height)`` declared by the frame header.

    The start-of-frame payload is laid out as: sample precision
    (1 byte), height (2 bytes, big-endian), width (2 bytes,
    big-endian), then the component list. Only the dimensions
    matter here.
    """
    for code, start, _end in walk_segments(data):
        if code in SOF_CODES:
            height, width = struct.unpack(
                ">HH", data[start + 5:start + 9]
            )
            return width, height
    raise SystemExit("no start-of-frame segment in artwork")


def check_dimensions(data):
    """Enforce the exact 1024x1024 frame and return the size."""
    width, height = frame_size(data)
    if width != WANTED_WIDTH or height != WANTED_HEIGHT:
        raise SystemExit(
            "artwork frame is %dx%d; gate wants %dx%d"
            % (width, height, WANTED_WIDTH, WANTED_HEIGHT)
        )
    return width, height


def validate(data):
    """Run every gate check; return ``(size, width, height)``.

    Order matters only for the clarity of the error message:
    size first, then the marker bookends, then the dimensions
    read from inside the frame header.
    """
    size = check_byte_cap(data)
    check_bookends(data)
    width, height = check_dimensions(data)
    return size, width, height


def emit(data, destination):
    """Write the validated bytes to the gate path, unchanged.

    The parent directory is created when missing. It is never
    deleted, emptied, or recreated -- in the grading sandbox it
    is a mount point, and only the single entry file inside it
    is ours to write.
    """
    folder = os.path.dirname(destination)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(destination, "wb") as stream:
        stream.write(data)
    return destination


def report(size, width, height, destination):
    """Format the one-line summary printed after a good run."""
    return (
        "entry ready: wrote %s (%dx%d JPEG, %d bytes, "
        "gate cap %d)" % (destination, width, height, size, MAX_BYTES)
    )


def main(argv=None):
    """Validate the committed artwork and emit it for the gate."""
    del argv  # fixed gate, no arguments to honour
    data = load_artwork(artwork_path())
    size, width, height = validate(data)
    destination = emit(data, gate_path())
    # The copy must be exact: same length as the validated source,
    # identical bytes when read back, and still the dimensions
    # the gate demands.
    assert os.path.getsize(destination) == size
    with open(destination, "rb") as stream:
        assert stream.read() == data, "written entry differs from source"
    assert (width, height) == (WANTED_WIDTH, WANTED_HEIGHT)
    print(report(size, width, height, destination))
    return 0


if __name__ == "__main__":
    sys.exit(main())
