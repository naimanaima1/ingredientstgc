# The Good Coil Library

**A free ingredient library for curly and coily hair.**
Live at **[library.thegoodcoil.com](https://library.thegoodcoil.com)**

![The Good Coil Library: a sample label highlights each ingredient, then the decoder shows what the label has](docs/demo.gif)

Snap or paste a product label and see what each ingredient is and what it does, in plain words. Descriptions, not verdicts: every head of hair is different.

## What's on the site

- **Label Scanner:** snap a label and see protein, ceramides, silicones and sulfates at a glance.
- **Label Decoder:** paste any ingredient list, or compare two or three labels side by side.
- **200+ ingredient pages and 250+ product pages**, with each label read and sorted.
- **Hair plans:** step-by-step routines for edges, growth and retention, and moisture and protein balance.
- **Dupe pages:** the closest matches in the catalog for much-searched products.

## How it's built

No framework, no database and no server. A Python script (standard library only) builds every page from two Google Sheets. A GitHub Action rebuilds the site every night and publishes it to GitHub Pages. [JARA](https://itsjara.com), the hair journal from the same maker, copies the ingredient data each night.

---

*Everything below is for maintaining the site.*

## How it works

```
Google Sheets (master copies)
  ├─ Ingredient database ─┐
  └─ Product catalog ─────┤  published as CSV ("File > Share > Publish to web")
                          ▼
GitHub Action (.github/workflows/publish.yml): nightly, on every push, or "Run workflow"
  1. downloads both CSVs into data/          (links are repository secrets)
  2. python3 scripts/build.py → _site/       (standard library only, no installs)
  3. publishes _site/ to GitHub Pages
                          ▼
library.thegoodcoil.com
  /                         homepage: the Label Scanner as the hero (scripts/home.py, scan.embed), then the doors
  /home-classic/            the homepage before Dec 4, kept for testing (noindex)
  /glycerin/                one page per ingredient
  /properties/, /properties/humectant/
  /label-decoder/           full label breakdown and compare (scripts/decoder.py, src/decoder.js)
  /scan/                    Label Scanner: snap a label, see protein, ceramides, sulfates, parabens (scripts/scan.py, src/scan.html)
  /plans/                   hair plans (content/guide-*.json)
  /about/                   how we write, sources, affiliate disclosure
  /data/ingredients.json    the published data (JARA copies this nightly)
```

To publish a sheet change right away: **Actions → Build and publish → Run workflow**. Otherwise it goes live overnight.

If a download fails or a sheet comes back empty, the job stops and the live site stays as it was.

## The sheets

Columns are read by name, so adding columns never breaks the build.

**Ingredient database:** `id` (never changes), `inci_name`, `common_name`, `category`, `property_tag` (comma-separated), `what_it_does`, `hair_type_porosity_fit` (shown as "Notes for different hair"), `buildup_sensitivity_notes` (shown as "Good to know"), `aliases_also_listed_as` (comma-separated).
Optional, understood when present:
- `slug`: freezes the page address (e.g. `glycerin`). Without it the address comes from the page title, so renaming an ingredient would move its page.
- `source`: e.g. `own research` or `Open Beauty Facts` (shown on the page; Open Beauty Facts data is share-alike).
- `hair_type_notes`: used instead of `hair_type_porosity_fit` if you rename that column.
- `display_name`: the name used for the page title, lists and the address (e.g. Glycerin).
- `featured`: `yes` on up to six rows picks the ingredients shown on the homepage's Ingredients door. Without it, the door shows one standout per job (strength, water binders, slip, softness, hold), skipping basics and rows with claim-like wording.

**Programs Overview** (`data/programs.csv`) and **Program steps** (`data/program-steps.csv`): the hair plans at `/plans/` and `data/plans.json`. Until the repository secrets `PROGRAMS_CSV_URL` and `PROGRAM_STEPS_CSV_URL` exist, the copies saved in `data/` are used. Program steps columns: `program_id, order, step, when, weeks, wash_day_role, property, condition, product_ids, notes`, where `when` is `every_wash`, `every_7_days` (any number), `daily`, `nightly` or `weeks` (with `weeks` like `3,6`; `0` means before you start). Optional overview columns: `slug`, `version`, `image` (a file in `src/img/`).

**Product catalog:** only `kind`, `brand`, `name`, `step` and `full ingredient list` are used, to show where an ingredient sits on real labels. Links, notes and prices are not published.
Optional: `subline`, one short line shown under the product name on the new product page (preview at `/products/<slug>/v2/`). Left empty, the line is written from the label, e.g. "A shampoo built on a mild cleanser, with water binders and protein."

Every build prints a report (in the Action's summary): how many label words are recognised, the most common label words that have no ingredient row yet, and wording that could read as a hair-growth or drug claim. The report never changes any text.

## Similar labels on product pages

Every product page lists up to three catalog products whose labels are built the same way (`scripts/similar.py`). Products are compared only with others at the same step, and only when both labels have been read (5+ ingredients). Each pair is checked on five things: for shampoos, the main cleanser (strength and kind), conditioning agents, water binders, protein and oils; for everything else, slip and conditioning agents, water binders, protein, oils or butters, and silicones. Leave-ins, stylers and sealants get a sixth check from the catalog `properties` column: `heat protectant`. "The same" means at about the same place on both labels: leading (first 6 ingredients), lower down, or absent. A match can differ on at most 2 checks, and the gate must match (cleanser strength for shampoos, heat protection for leave-ins, stylers and sealants). Each match shows what is the same and what is different, plus a link to the side-by-side compare. Words are sorted with the Label Decoder's own categories, so the two always agree. `data/catalog.json` lists each product's matches under `similar`. Prices are not used. On shampoo matches and dupe pages, an "About its cleanser" line describes the formula: for strong cleansers and sulfates, what softens them in the first 10 ingredients (co-cleansers, conditioning polymers, oils and emollients), or that nothing does; for glucoside-led washes, that glucosides leave less slip than isethionates or taurates. The note never changes a cleanser's level.

## Dupe pages

`/dupes/<slug>/` pages (`scripts/dupes.py`) compare one much-searched product with the catalog: **Closest wash** (same cleanser strength, then the most cleansers in common, weighted toward the top of both labels) and **Closest overall** (the most Similar labels checks the same). To add a page, add a line to `PAGES` in that file. Each page opens with a quick answer, then an optional founder's note (`note` in `PAGES`, plain text), a side-by-side table, the original's label, the two ranked lists, and "Seen on other dupe lists": products added by hand under `extra` (brand, name, label, source) that aren't in the catalog yet. Those are compared the same way, marked "not in our catalog yet", and shown with the reason when their cleanser strength differs. A product with no label in the catalog gets no page. Pages are listed in the sitemap and linked from the product's own page.

## Test: "What can my stash do?" at /stash/

`scripts/stash.py` builds `/stash/` from `src/stash.html` (noindex, not in the menu or the sitemap). A shopper adds the products she owns and sees which styles they can do (wash & go, twist-out or braid-out, braids and twists), in what order to use them, what's missing, and up to three Library products that fill the gap. Labels are read with the Label Decoder's own categories (`similar.classify`), so the decoder, Similar labels and this tool always agree. Each product gets levels for slip, water binders, hold, weight, light oils, protein and cleanser strength, weighted by where ingredients sit on the label, and a role from its catalog `step` (style products are split into gels and creams by name, then by label). The style slots and the wording of every note live in `STYLES` in that file, and the same rules are mirrored in the page's script. Only products with a label (5+ ingredients, or any label for oils) and a step other than `tool` are offered. `/data/stash.json` lists every product's profile. To get the list of products worth checking (no label, a gel with no hold ingredient on its label, unrecognised words), run `python3 scripts/stash.py` locally: it writes `stash-review.csv`.

## Run it locally

```
# put ingredients.csv and catalog.csv in data/ (download from the published links)
python3 scripts/build.py
cd _site && python3 -m http.server 8000   # open http://localhost:8000
```

## Look and feel

Styles are in `src/site.css` and follow The Good Coil: paper `#F8F7F2`, ink `#432731`, cobalt `#2548D7`, citrus `#DCF473`, blue mist `#DCE6F0`; Manrope with Instrument Serif italic. Page templates live in `scripts/build.py`.

## Test: full programs at /programs/

`content/programs-full.json` holds the full Signature Care Programs (Intensive Care Collection), transcribed from the owner's original document. `scripts/programs_full.py` builds `/programs/` and `/data/programs-full.json`. These pages carry `noindex`, aren't in the menu or the sitemap, and don't touch `/plans/` or `data/plans.json`. Edit the JSON file to change the content; product examples use catalog ids (e.g. `TGC-063`).

## Full Label Decoder at /label-decoder/

Paste a list or pick a product: every ingredient is sorted into detailed categories (kinds of cleanser and silicone, humectants, oils vs butters vs esters, proteins, amino acids, peptides, ceramides, bond builders, film-formers, preservatives including parabens, formaldehyde releasers and isothiazolinones, fragrance allergens, essential oils, phthalates, drying alcohols, PEGs, coconut-derived, wheat/barley/rye/oat and more), highlighted on the label and explained row by row. "Compare labels" puts two or three side by side (strongest cleanser, water binders, protein, oils, slip and so on, with where each first appears). Sheet rows come first; name patterns in `scripts/decoder.py` (RULES) sort everything else, so adding a pattern needs no sheet work. Links can be shared: `#t=<list>`, `#p=<product>`, `#compare=p:<product>~t:<list>`.
