# Seetha Typing Tutor

An NVDA add-on for practising English typing.

Seetha Typing Tutor speaks a word, a line or a sentence, and you type it back. A correct key gives a soft tick and a wrong key gives a beep. At the end of every exercise it speaks your score out of 100, your accuracy and your speed.

- Author: Ajeesh
- Website: https://www.ajkl.bar
- Licence: GNU General Public License, version 2 or later (see COPYING.txt)

## Requirements

- NVDA 2026.1 or newer. This build was made against NVDA 2026.3.
- Windows.
- No internet connection, no account and no server. Everything runs on your own computer.

## What it does

- 26 categories with 50 exercises each, 1,300 exercises in all, from the home row to long paragraphs, punctuation, numbers and dialogue.
- A **Say letters** tick box that says a word and then spells it out letter by letter, for anyone who does not know the spelling of a word.
- The practice text is spoken by a separate voice, so it sounds different from NVDA's own voice. If no separate voice can be found it falls back to NVDA's own voice and tells you so.
- A score out of 100 at the end of every exercise, from the real keystrokes of that exercise.

## Installing

The add-on is distributed as an `.nvda-addon` package. To build one from this source, zip `manifest.ini`, `globalPlugins` and `doc` so that `manifest.ini` sits at the top of the zip, and give the file the add-on's name:

    zip -r seethaTypingTutor-0.7.0.nvda-addon manifest.ini globalPlugins doc

Then press Enter on the file in Windows, or use the NVDA menu, Tools, Add-on Store, Install from file.

## Using it

Press NVDA+Shift+T, or open the NVDA menu, then Tools, then Seetha Typing Tutor. Choose a category, choose an exercise, press Start, and type what you hear. Control+R hears the text again. Escape asks before closing the window.

`INSTALL-AND-TEST.txt` has the longer step-by-step guide, including what changed in each version.

## Tests

The tests run with plain Python 3, with no NVDA and no dependencies:

    python3 tests/test_addon.py
    python3 tests/test_levels.py

## Status

The lesson content, the scoring and the keystroke handling are covered by those tests. The add-on has not been run on a Windows machine with NVDA, so the look of the window, the separate Windows voice and the chimes are untested on real hardware. Feedback and bug reports are welcome.
