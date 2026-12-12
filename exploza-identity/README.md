# EXPLOZA identity: the forward O

The recommended identity for EXPLOZA, a travel business: a custom-drawn wordmark in which the O is cut on a horizontal line and only its upper half slides forward. The view moves ahead; the footing stays put.

Open `index.html` in a browser for the full presentation: research, three directions, evaluation, the refined identity, applications, specification and the final rendering prompt.

## Files

- `svg/`: vector masters. All artwork is outlined paths, with no fonts and no embedded raster images, on a transparent background.
  - `exploza-wordmark-{pine,black,white}.svg`: primary logo
  - `exploza-mark-{pine,black,white}.svg`: compact mark, 48 px and up
  - `exploza-mark-small-pine.svg`, `exploza-icon-small.svg`: small-size cut, 16 to 32 px
  - `exploza-app-icon.svg`, `exploza-avatar.svg`: icon and profile tiles
  - `exploza-travels-{stacked,horizontal}-*.svg`: optional secondary lockups with TRAVELS
  - `exploza-wordmark-clearspace.svg`: clear-space artboard
  - `concept-*.svg`: round-one directions A, B and C
  - `exploza-wordmark-color.svg`, `exploza-mark-color.svg`, `exploza-app-icon-color.svg`: two-colour studies, **rejected** because they read as a sunrise. Kept for the record only; don't use them.
- `png/`: transparent PNG exports (real alpha channel)
- `tools/`: geometry source. `python3 tools/build.py` regenerates the SVGs, `python3 tools/page.py` the presentation, and `node tools/png.js "$PWD"` the PNGs.

## Palette

| Name  | HEX     | RGB           | Use                  |
|-------|---------|---------------|----------------------|
| Pine  | #12352E | 18, 53, 46    | Logo, primary        |
| Paper | #F5F0E6 | 245, 240, 230 | Ground               |
| Clay  | #E08A62 | 224, 138, 98  | Accent, never for text on white |
| Mist  | #DCE5DF | 220, 229, 223 | Quiet support        |
| Ink   | #141414 | 20, 20, 20    | Mono, text           |

TRAVELS is outlined from Inter SemiBold (SIL Open Font License).
