# Avenix Icon Store

Online icon packs for the Avenix launcher (Icon Universe).

The app reads `https://<user>.github.io/avenix-icon-store/catalog.json`.

## Adding or updating a pack

1. Put the pack folder in `packs/<id>/`. It holds `manifest.json`, `cover.webp` and the icons, in the same layout as `app/src/main/assets/icons/<id>` in the launcher.
2. To ship an update, raise `version` in `manifest.json`.
3. Push to `main`. The workflow builds `catalog.json` and the zips with `publish.py`, then publishes them to GitHub Pages.

No app update is needed.
