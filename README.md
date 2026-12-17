# I Was Just Warming It — Deny Everything: The Cat on the Keyboard

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/oxrhein/cat-keyboard/rank.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/oxrhein/cat-keyboard/reward.svg)](https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

An entry for the make.fun bounty
["Deny Everything: The Cat on the Keyboard"](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
(competition page:
https://make.fun/c/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

## The picture

A chubby orange tabby sits squarely on top of a computer keyboard,
caught in the act. Its huge round eyes stare straight at the viewer
with an innocent, denying expression and a tiny guilty open mouth.

One front paw is raised palm-out in a "wasn't me" gesture, while the
other paw is still planted on the keys and its fluffy tail rests on
the big red ENTER key. Behind the cat, the glowing monitor is filled
line after line with the gibberish it just typed.

The joke needs no caption, so there is none: no speech bubble, no
text overlay, no panels. The only letters are the typed gibberish on
the screen and the key caps under the cat.

## How it runs

```sh
python3 main.py
```

The finished artwork ships in this repository as `cat.jpg`, a
1024x1024 JPEG under the 1 MiB gate cap. The program reads that
file, validates it by walking its JPEG markers (start of image, end
of image, and the start-of-frame header that holds the dimensions),
and then copies the validated bytes unchanged to `entry.png`.

The entry is written to `$MAKEFUN_OUTPUT_DIR/entry.png`, or to
`/output/entry.png` when that variable is not set. The output folder
is created if missing, but never deleted or emptied.

Only the Python standard library is used. There is no image library
dependency and no PIL import, so the entry runs the same in the
grading environment as it does here, and the bytes the judge sees
are exactly the picture in this repository.
