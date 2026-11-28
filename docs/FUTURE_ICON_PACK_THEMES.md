# Future: icon packs (a different art style, besides the light and dark theme)

**Status: proposed, not built.** This file records the design so it can be picked up later. Nothing here
is implemented, and where it differs from the code, the code wins.

The editor already has an overall **theme** (light or dark, stored in the link). The idea is a second,
independent choice: an **icon pack**, which swaps the whole art style of the pieces (and optionally the
board) while the current chibi style stays the default.

## How the code works today

- A placed piece is only a permanent catalog id plus a position and rotation. It has no art of its own.
- The renderer, the palette, the piece key and the What's here panel all draw a piece with
  `<use href="#icon-<slug>">`.
- `scripts/build.py` builds those `icon-<slug>` symbols into one SVG sprite when the page is built. The
  icons come from `src/icons/<group>/<slug>.svg`, and a same-named file in `icons-custom/` wins. That is one
  icon set per build, chosen at build time.
- Every icon's `viewBox` is `w*32` by `h*32` of the piece's default footprint, and rotation is a transform
  on the `<use>`.
- The theme lives in the flags byte of the link (bits 0-3). Bits 5-7 are reserved and free.
- Statistics and the quest simulator read the catalog, never the art, so they are not affected.

## Design

### Packs

- Move the current icons to `src/icons/chibi/<group>/<slug>.svg`. Another pack lives in
  `src/icons/<pack>/<group>/<slug>.svg`.
- A small `src/packs.json` lists the packs: a **permanent numeric id** (never reused), a slug, a display
  name, and an `origin` of `ai` or `original`. The origin decides which ownership notice is shown (see
  below).
- `icons-custom/<pack>/...` keeps working as the per-pack override.

### Sprites and drawing

- Sprite symbols become `icon-<pack>-<slug>`, and all packs are inlined in the single built page.
- One helper, for example `iconHref(piece)`, replaces the places that build `#icon-...` today (the map, tiles,
  the palette thumbnails, the piece key and the What's here panel), so everything follows the active pack.
- **Fallback:** if a pack has no icon for a piece, the chibi icon is used. A half-finished pack still works
  and a new catalog piece never breaks a pack.
- The build prints per-pack coverage, like its existing piece to file table. A malformed icon still fails
  the build, and the footprint rule above applies to every pack.
- A pack may also supply its own `board.svg` (the build already supports a board override). Otherwise the
  generated board is used. Highlight and zone colors stay with the theme.

### The link

- Store the pack id in the **flags byte, bits 5-7** (packs 0 to 7). It costs no bytes, and older links have
  0, which is chibi, so every existing link keeps working.
- An unknown pack id shows chibi but keeps the id in the map, so it survives re-encoding (the same rule the
  theme already follows).
- Changing the pack updates the link but is not an undo step, like the theme.
- `docs/FORMAT.md` 4.0 gets a row for the bits, and a golden link covers a non-zero pack.

### The switcher

An "Icons" dropdown next to Theme in the header.

### Original art

An original-art pack would have `origin: original`, live in its own folder with its own notice, and follow
`docs/ART_PERMISSION.md` (the tool stays free, Hasbro, Inc. and Avalon Hill keep all rights, no ownership
is claimed, and the MIT License does not cover it). The page footer shows the original-art disclaimer only
while such a pack is active, and the README notice stays accurate for a build without one.

### A first extra pack: tokens

Before any original art is involved, generate a simple **tokens** pack from the catalog: a colored badge per
piece group with the piece's initial. It needs no artwork and no permission, it prints very well in black
and white, and it proves the whole architecture end to end.

## Decisions still open

1. **Stored in the link or a viewer preference?** Recommended: in the link, so a quest opens, shares and
   prints in the style its author chose. The alternative is a per-viewer setting that resets on reload,
   which fits the "nothing is stored" rule but makes the same link look different to different people.
2. **Where the switcher lives**, and whether print should offer its own choice of pack (for example tokens
   for black and white).
3. **Whether a pack can replace the board art** as well, or only the pieces.
4. **Which pack comes second**: tokens (recommended) or something drawn.

## Tests to write first

- Every pack's icons match their footprints, and a missing icon falls back to chibi.
- Switching pack changes the drawn icons everywhere (map, palette, piece key, panel), and the printed page
  uses the selected pack.
- The pack id survives a reload through the link, and an unknown id shows chibi but is kept.
- Existing links decode to pack 0 and look exactly as before.
- The footer's original-art disclaimer appears only with an `original` pack active.

## Rough size

About a day: the build change, the helper, the dropdown, the format bits, the tokens pack, and the docs.
