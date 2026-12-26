---
paths:
  - "studio/**"
  - "gamedesign/**"
  - "history/**"
---

# Studio departments

- `tests/test_studio.py` must pass after any change under `studio/` (`--quick` skips the Blender actions).
- `tests/test_asset_ownership.py` must pass after any change to AssetCraft's licence records or `license_report` (`studio/core/catalog.py`,
  `studio/departments/assetcraft/`): a project's own declared artwork is never restricted by its own licence (proprietary included), a
  third-party NC/ND/proprietary asset always is, and ownership is only ever declared (`"first_party": true` or LicenseRef-Project-Owned), never inferred.
- `tests/test_playcraft_history.py` must pass after any change to `studio/departments/playcraft/history.py`, its `ui/` or the
  history actions; never rewrite or delete runs in `history/playcraft/` (the committed Game Quality History).
- `tests/test_pixelcraft.py` must pass after any change under `studio/departments/pixelcraft/` (`--quick` for the short cycle);
  PIXELCRAFT never edits an audited app, never reports a check it did not run, and never lets a score rise through lost
  coverage; never rewrite or delete runs in `history/pixelcraft/` (`docs/pixelcraft.md`). Generic design tells (`tells.py`) are
  advisory: never a metric, finding, plan item, score change or verify regression, and a project's `accept_tells` is always honoured.
- `tests/test_playcraft.py` must pass after any change under `studio/departments/playcraft/` or `studio/core/web/gamepage.mjs`;
  PLAYCRAFT never edits a game and never reports a score, test or regression it did not measure (`docs/playcraft.md`).
- `tests/test_designcraft.py` must pass after any change under `gamedesign/` (`--quick` skips the browser); DESIGNCRAFT never
  writes to or runs an assessed game, never labels an inferred judgement as observed play; never rewrite runs in `history/designcraft/` (`docs/designcraft.md`).
