# Merry Christmas Snow

An interactive pixel-art Christmas poster turned into a falling-snow game, built with Canvas 2D.

**Play online:** https://merry-christmas-snow-bx2l.zai.site

## Play

Open `merry-christmas.html` in a browser. It is fully self-contained — the background, snowman, and letter sprites are embedded as data URIs.

- Snow falls in vertical pillars.
- The pixel duck walks to the tallest pillar, leaps, and slams it; the knocked-off snow blocks slide sideways into lower gaps instead of disappearing.
- Complete rows clear with an ice-blue shatter effect.

## Build

`merry-christmas.html` is generated from `template_blocks.html` and the sampled assets:

```bash
python3 build_blocks.py
```

Inputs: `grid.json`, `sprites.json`, `snowman.png`, `letter_*.png`, `wall_base.png`.

## Files

- `merry-christmas.html` — current self-contained game
- `template_blocks.html` — editable source template (placeholders filled by the build)
- `build_blocks.py` — build script
- `grid.json`, `sprites.json`, `*.png` — sampled poster cells and sprites
- `merry-christmas-v*.html`, `merry-christmas-9x16*.html` — earlier iterations kept for reference
- `template_stock.html`, `stock-*.html`, `csi300_*.json` — abandoned stock-market experiment
- `extract.py`, `sprites.py` — original asset extraction scripts (reference local session paths; the extracted assets are committed)
