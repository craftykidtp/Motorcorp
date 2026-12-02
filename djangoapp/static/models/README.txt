MOTORCORP — SUPERBIKE SHOWCASE ADDITION
========================================

This ZIP contains the original Motorcorp project plus an isolated public
Superbike Showcase page. Existing database models and migrations were not
changed; the new gallery is driven by a view-level catalogue and static GLB
assets, so it does not require a database migration.

OPEN THE PAGE
-------------
1. Extract the ZIP.
2. Open the Motorcorp folder (the folder containing manage.py).
3. Start the Django app using your existing START_MOTORCORP.bat / setup steps.
4. Visit: http://127.0.0.1:8000/superbikes/

ADD YOUR 3D MODELS
------------------
Copy your GLB files into:
  djangoapp/static/models/

Rename each file to exactly match the target filename below. Keep the spelling,
spaces, punctuation and extension exactly as shown.

  1989 Kawasaki GPZ-900R Ninja.glb
  2008 Kawasaki Ninja ZX-10R.glb
  2021 Kawasaki Ninja H2R.glb
  2024 Ducati StreetFighter V4 S.glb
  APRILIA+RSV4.glb
  ducati_v4r.glb
  honda_cb175_motorcycle_-_download.glb
  honda_nr750_1994.glb
  honda_shadow_rs_2010.glb
  honda_shadow_rs-gold_2010_by_al.glb

The source screenshot truncates the Honda CB175 and Shadow RS Gold filenames.
If the original full filename differs, renaming the copied asset to the exact
target name above is the simplest option. The page's display names are clean
human-readable names; the filenames are only asset lookup names.

ABOUT PRICES AND SPECIFICATIONS
-------------------------------
The displayed price bands are indicative reference estimates, not live dealer
quotes or guaranteed current prices. Several models are discontinued, rare,
track-only or collector motorcycles. Verify exact year, variant, condition,
registration, import status, taxes and local availability before relying on
a price. Power/specification can vary by model year and market.

NOT INCLUDED
------------
The two non-bike/unclear assets visible in the supplied folder screenshot,
"motorbike_shockers.glb" and "motorcycle_szh2i2_demo.glb", are intentionally
not listed in the bike showcase.
