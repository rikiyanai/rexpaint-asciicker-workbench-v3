# Asciicker XPEdit

[Try demo in the browser](https://rikiworld.com/xpedit)

A browser based editor for REXPaint `.xp` artwork and Asciicker sprites.
Convert PNG sprite sheets, edit character cells and layers, preview animations,
and test character skins in the game. This project is under active development;
please report bugs through GitHub Issues.

## Demo

Upload PNG sprite sheet → Convert/slice → XP Preview animation → Test This Skin running in the game world:

![Knight skin full workflow: upload, slice, preview, world run](docs/demo-skin-run.gif)


## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
PYTHONPATH=src python3 -m pipeline_v2.app
```

Open:

- Local (default): `http://127.0.0.1:5071/` (redirects to `/workbench`)
- Local (direct): `http://127.0.0.1:5071/workbench`

## Browse and edit sprites

In **Browse**, choose **Asciicker-Y9-2 sprites** and search by XP filename.
The library includes all 287 tracked XPs from upstream commit `52d008f`.
**Open editable copy** preserves the upstream file and opens a raw XP document
in **Edit**. **My documents** lists your saved copies and new documents.

On phones, choose **Browse sprites & documents** on the opening screen. Use
**Tools** for glyphs/colors/brushes and **Layers** for layer controls. Desktop
users can switch to those controls with **Mobile view** in the document toolbar.

**Skin / action** and **Convert JSON** start collapsed. Raw documents select
**Raw XP / no template**. Selecting a template warns about layer 0 metadata;
**Apply selected template** creates a new template document, rather than
silently rewriting the original raw XP or transferring its artwork.

## Saving your work

Export your `.xp` documents before leaving the editor. Server uploads and
editor sessions are temporary and can be lost when the service restarts.

## Outputs

Export edited artwork as `.xp` files and generate PNG previews.

## Notes

- The XP codec implemented here writes/reads classic REXPaint-style layers.
- This MVP uses deterministic grayscale glyph mapping; it is not final art-quality conversion.

## Documentation

See [the documentation index](docs/INDEX.md) for editor controls and file formats, and [the API reference](docs/API.md) for conversion parameters and developer commands.

## License

Original project code is available under the [MIT License](LICENSE).

Bundled upstream code, fonts, sprites, reference material and other third party assets retain their respective copyrights and license terms.
