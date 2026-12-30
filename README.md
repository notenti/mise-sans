# Mise Sans

**[Try it at mise.nateotenti.com](https://mise.nateotenti.com)**

![The film. A recipe in a document switches to Mise Sans, then a sentence is typed in each scene, and its cups, spoons, flames, clocks and moon come to life.](demo/film.webp)

A font for recipes. A small neural network inside its OpenType tables finds the amounts, times, temperatures, heat levels and sizes in a line, sets them in bold and puts a small glyph in front. There is no JavaScript, and the text underneath stays plain.

It comes on two sets of letters, with the same network and the same glyphs:

| | Files | Web font |
| --- | --- | --- |
| Mise Sans, based on [Allo](https://joshpuckett.me) | `fonts/allo` | 255 KB |
| Mise Sans Geist, based on [Geist](https://github.com/vercel/geist-font) | `fonts/geist` | 239 KB |

## A recipe set in it

[![Overnight cinnamon rolls, set in Mise Sans. Cups, spoons, clocks, flames, thermometers and a moon stand in front of the bold amounts, times and temperatures.](demo/recipe.png)](demo/recipe.html)

The page is [demo/recipe.html](demo/recipe.html). Its text is plain: nobody marked what should be bold or where a glyph goes.

## Use it

```css
@font-face { font-family: 'Mise Sans'; src: url(MiseSans-Regular.woff2) format('woff2'); }
.step { font-family: 'Mise Sans'; }
```

Everything is on by default, as contextual alternates (`calt`): the network, which decides what is bold, and the pictures. It also sets 1/2, 2-3 and 9x13 properly. `font-variant-ligatures: no-contextual` turns it all off, for a heading or a label. `ss03` adds pictures for half and what is left. Up to 0.18 the pictures needed `ss01` and `ss02`; pages that ask for those look the same as before.

Browsers hand the font one printed line at a time, so words that wrap apart are read apart. Put a no-break space between a number and its unit, and a no-break hyphen (U+2011) in ranges. Keep a step as one plain run of text, with no tags inside, and leave letter-spacing at 0.

`index.html` is a page to try it on: type or paste a recipe. Serve this folder and open it. `site.sh` collects what goes online, and `card.html` is the picture shown with links to it. `film/make.sh` rebuilds the film. It needs Playwright, ffmpeg, uharfbuzz, fonttools, numpy, scipy, mido, FluidSynth with the FluidR3 sounds, and the Liberation, Charter, Inter and JetBrains Mono fonts. Cloudflare Pages runs `site.sh dist` and publishes `dist` on each push to `main`.

The Download button gets `MiseSans.zip` from the latest GitHub release, so GitHub counts the downloads. When a push to `main` has a new `VERSION` in `build.py`, `.github/workflows/release.yml` packs the zip with `zip.sh` and publishes the release. Font changes without a new `VERSION` don't reach the button.

## Build

```sh
pip install -r requirements.txt
python3 build.py allo      # or geist; writes to fonts/, about 20 seconds
```

`reader.npz` is the trained network and `reader.py` turns it into font tables. `build.py` draws the glyphs and sets the numbers. The network alone decides what is bold. Inside a phrase it found, the digits and the unit choose the glyph.

`level.npz` is a second, tiny network (3 KB). It only says whether a heat level belongs to a stove, to a machine, or that the line doesn't tell. Then the words stay bold and get no glyph, because a flame on a mixer is worse than no flame.

## Test

```sh
python3 tests/lines_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/table_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/amounts_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/typing_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/heat_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/said_test.py fonts/allo/MiseSans-Regular.ttf
python3 tests/mislead_test.py fonts/allo/MiseSans-Regular.ttf
```

Version 0.23 scores the same on both sets of letters:

| Test | Right |
| --- | ---: |
| Lines where something should highlight | 733 of 853 |
| Lines where nothing should | 537 of 568 |
| Spellings in the terms table (111 terms) | 651 of 675 |
| Heat levels: a flame on the stove, a dial on a machine | 105 of 105 |

`amounts_test.py` tries every part of a whole (1.6 cups, 3/8 tsp, 1.75 hours) with every measure that fills, and all of them draw the right pictures. Cups, spoons, pints, quarts, gallons and sticks fill to the nearest tenth, quarter or third. Hours go to the nearest quarter.

`said_test.py` tries about 6,500 amounts and waits that take several numbers or are written in words ("1 and a half cups", "1-1/2 cups", "1 hour 45 minutes"). A missing picture is counted and a wrong one fails: 0.23 draws 5,951 right, leaves 579 without a picture and gets none wrong.

`mislead_test.py` asks one thing: does a glyph ever contradict the words? It fails on a single wrong glyph. Don't train on its sentences, and don't choose between networks with them. `.github/workflows/test.yml` runs it with `heat_test.py`, `said_test.py` and `amounts_test.py` on every pull request.

Typed key by key, a glyph changes its mind 0.38 times a line. Web pages have been checked in Chromium only. On a Mac, installing the font is enough for TextEdit. Google Docs doesn't take outside fonts.

`tests/terms.py` is the specification: every term, its spellings and its glyph. Never train on `tests/lines.json` or on the sentences in `terms.py`. If the wrong thing is bold, add training examples. Do not add word lists or matching rules to the font.

## Train

```sh
pip install -r training/requirements.txt
cd training
python3 train.py 2300 new.pkl network.pkl 5e-4 1 .3 10 8 9 352   # the last four are memory sizes, the same or larger
python3 export.py new.pkl raw.npz
python3 trim.py raw.npz trimmed.npz 1 125000                   # a smaller table for the same network
python3 alias.py trimmed.npz ../reader.npz                     # half-typed units read as the word they are becoming
```

`training/labels` holds practice steps written and labelled by two language models. Only steps where both agree are used. `frames.py`, `stories.py` and `tablelines.py` write more practice lines for hard cases. The steps of the owner's own recipes were used for checking only, and are not in this repo.

Runs from the same network each get a few different lines wrong. `average.py out.pkl a.pkl b.pkl` takes the mean of several, which gets fewer wrong; 0.21 is the mean of three.

"Reduce heat to medium-low" and "reduce speed to medium-low" need different pictures, and the network has to remember which it read. `levels` in `frames.py` writes such pairs, and `train.py` gives them a share of every batch. The second network learns only that:

```sh
python3 level.py 3000 ../level.npz 3     # the last number is the seed; try a few, about three minutes each
```

## License

[SIL Open Font License 1.1](OFL.txt), like the fonts it is based on.
