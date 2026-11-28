// news-image-20261127 — front page for Friday 27 November 2026.
//
// The image is entry.png next to this file, drawn by
// tools/make_image.py (Pillow + local Noto fonts, no network). This
// program only copies that file to the output directory the grader
// provides, so the judge sees exactly the bytes we rendered.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// What's on the page (Friday 27 November 2026, masthead
// "THE WORLD IN ONE PAGE"):
//   Lead: US Central Command said Friday a US aircraft fired precision
//   munitions at the stern of the Palau-flagged Pacific Archer in the
//   Gulf of Oman, disabling its propulsion after the crew tried to run
//   the US blockade of Iranian ports; crew unharmed; Iran said its
//   commandos retook two seized tankers (unconfirmed).
//   Grid: Zelensky calls Trump's "friend" label for Putin "strange"
//   (BBC interview); EU summit ends with no deal on the 2028-2034
//   budget or a 45bn euro Ukraine loan; US goods trade deficit widens
//   to $149.5bn on record imports; Thanksgiving storm leaves 800,000+
//   customers without power on the US East Coast.
//   Briefs strip: Brent crude nears $97, Mexico complains over a DEA
//   tip line, SAP confirms a security incident with no customer data
//   accessed.
// Render: tools/make_image.py draws the 1024x1024 page with Pillow
// and local Noto fonts (no network), and this file only copies the
// finished entry.png to the grader's output directory.

import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });
copyFileSync(new URL("./entry.png", import.meta.url), join(outDir, "entry.png"));
