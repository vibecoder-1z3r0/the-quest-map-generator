# Future: save and open a quest as a file (and other ways to share long quests)

**Status: proposed, not built.** This file records the discussion and a design so it can be picked up later.
Nothing here is implemented, and where it differs from the code, the code wins. It is related to the tabled
"object export / import (JSON)" idea in `AGENTS.md`; this is the smaller first step.

## The problem

A quest lives entirely in its link, and the links are getting long. Chat apps cut or refuse long messages: Discord's
free limit is **2,000 characters per message**, and the whole link counts, including the 59-character address
(`https://vibecoder-1z3r0.github.io/the-quest-map-generator/#`).

Measured on the four README quests (December 2026):

| Quest | Full link | Without Zargon's notes | Where the size goes |
|---|---|---|---|
| 1 | 2,242 (too long) | 1,038 | notes 1,209, pieces 393, intro 328, highlights 86, zones 65 |
| 2 | 1,494 | 977 | notes 516, pieces 320, intro 338 |
| 3 | 1,457 | 1,398 | intro 833, pieces 280 |
| 4 | 961 | 685 | notes 272, pieces 186, intro 223 |

(Sizes are characters of the link payload; "without notes" is for comparison only, see the decision below.)

- **Text is the cost, not the map.** The intro and notes are most of each link. The whole map layout (highlights and
  zones) is only about 130 to 170 characters, and a custom map layout (see the custom maps idea) would add about 110.
- Only quest 1 is over the limit on its own. Quests 2 to 4 fit alone, but a message with anything else added, or two
  links, goes over.

## Decision already made

**Zargon's notes stay in every link, including the hero link.** The notes are a core part of the map, so options that
leave them out (for example a hero link without notes) are rejected.

## Option A (recommended first): a quest file

- **Save:** a "Save quest file" button downloads a small text file that holds the quest's full link. A name such as
  `<title>.quest.txt`.
- **Open:** an "Open quest file" button, or dragging the file onto the page, reads it and loads it as a new map. It is
  one Undo step, asks first if the current map has changes, and goes through exactly the same decoder, limits and
  character filter as a pasted link. A bad, oversized or hostile file shows the banner and starts blank; nothing in
  the file is ever executed.
- **Sharing:** attach the file in Discord or anywhere else. There is no length limit and nothing is left out.
- **Size of the change:** small, roughly half a day with tests. It reuses the existing encoder and decoder, and it
  needs no format change.
- **Next step:** the same buttons can later save and open the readable JSON backup from the tabled idea.
- The app still stores nothing by itself: the file is an explicit save the owner chooses.

## Option B (later): better compression of the text

Deflate cannot use a shared word list in browsers (`CompressionStream` takes no preset dictionary). As a best case,
a dictionary built from the other quests' text made the intro and notes **15 to 37 percent smaller** in a
leave-one-out test (quest 1 -24%, quest 2 -37%, quest 3 -16%, quest 4 -15%).

- Needs our own deflate (or a word-substitution pass before deflate, which would get about half the gain) and a
  link format change that keeps old links decoding.
- Several days of work. Only worth doing if links stay a problem after the file option.

## Smaller ideas, not recommended now

- **A denser alphabet** (base85 instead of base64url): about 6 percent fewer characters, but chat apps are more
  likely to mangle the extra punctuation.
- **A shorter address**: the 59-character prefix is a few percent of a link; a custom domain would shorten it.
- **A hero link without notes**: rejected, see the decision above.
- **A hosted short link service**: needs a server, so it breaks "static and nothing stored".

## Small things that would help either way

- The live link length line could count the address too and say when a link is over Discord's 2,000 characters.
- The "Copy map link" and the file buttons sit together in the header.

## Decisions still open

1. **File content:** the plain link (simplest) or the JSON backup format. Recommended: the plain link first.
2. **File name and extension:** `.quest.txt` is easy to attach and open anywhere; a custom extension is tidier but
   some chat apps and phones handle it badly.
3. **Open from the file picker only, or also drag and drop and paste?**
4. **A size cap on a file we read** (the decoder already caps what it will inflate).
5. **Whether Open replaces the current map or opens beside it** (replace, as one Undo step, is simplest).

## Tests to write first

- Saving then opening a quest gives the identical map, for every example quest and the golden links.
- Opening a file with a bad link, a huge file, binary junk or hostile text shows the banner and starts blank.
- Opening is one Undo step, and the previous map is not lost.
- The saved file never contains anything that is not in the link (no extra metadata, no notes added or removed).
- A file saved from a quest over 2,000 characters opens fine.
