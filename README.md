# I Was Just Warming It — Deny Everything: The Cat on the Keyboard

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/oxrhein/cat-keyboard/rank.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/oxrhein/cat-keyboard/reward.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

An entry for the make.fun bounty
["Deny Everything: The Cat on the Keyboard"](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
(competition page:
https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

## The alibi

He was just warming it. That is the whole defence, and the picture
is the evidence against it: a chubby orange tabby sits squarely on
top of a computer keyboard, caught in the act, staring straight at
the viewer with huge round innocent eyes and a tiny guilty mouth.

One front paw is raised palm-out in a "wasn't me" gesture. The
other paw never left the keys. His tail is resting on the big red
ENTER key, and the monitor behind him glows line after line with
the gibberish he just typed.

There is no caption, no speech bubble, and no text overlay — the
denial lands faster without them. The only letters in the frame
are the typed gibberish on the screen and the key caps underneath
the cat, which is exactly the proof he is trying to deny.

## How it runs

```sh
python3 main.py
```

The finished artwork ships in this repository as `cat.jpg`: a
1024x1024 JPEG comfortably under the 1 MiB gate cap. The program
reads that file, validates it with the Python standard library
only — start-of-image and end-of-image markers, the frame header
that declares the dimensions, and the size cap — then copies the
validated bytes unchanged, byte for byte, to `entry.png`.

The entry is written to `$MAKEFUN_OUTPUT_DIR/entry.png`, or to
`/output/entry.png` when that variable is not set. The output
folder is created if missing, but never deleted or emptied.

No image library is imported and there is no PIL dependency, so
the entry runs identically in the grading environment and on a
laptop, and the bytes the judge sees are exactly the picture
committed to this repository.
