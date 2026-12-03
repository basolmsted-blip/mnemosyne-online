# Mnemosyne publishing

Run `python3 publishing/build.py` from the site root to generate the article pages and the Articles catalogue from `publishing/manifests/*.json`. The build needs Python 3.9 or newer and the standard library. Pass `--proofs` locally to produce a specimen page with Types A, B, and C. Keep editorial proofs and validation fixtures out of the production deployment.

The manifest holds the approved metadata and ordered manuscript blocks. A body block contains approved HTML, a movement boundary or structured figure data. Use `opening-drop` on a paragraph or `opening-enlarged` on approved opening text. A figure supplies its format, image, alt text and caption, with optional full-resolution image, variants, credits, source text or analytical reference records. The shared renderers generate the examination dialog and analytical registers from those records.

Provide the author-supplied bibliography as `references`, with original note numbers, Chicago-style inline HTML, approved URLs and occurrence IDs. An optional `note` field is for explicitly separated explanatory text. Provide `recommendations`, `acknowledgments`, `related` publication IDs, and `advisories` only as supplied. Omitted sections are skipped. The Articles search reads the same manifest metadata and does not render search tags.

Shared layout and typography use `assets/publishing/publishing.css`. Reading-size, navigation, citations, searches and viewer interactions live in `assets/publishing/publishing.js`. The institutional mobile navigation uses the homepage header markup, release destinations, and shared homepage styles. Keep the existing homepage HTML and its assets in place when rebuilding.

The Sunday OpenType file and Harlow Solid TrueType file are served locally under the site's web-embedding permissions. EB Garamond's OFL notice is in `assets/publishing/fonts/OFL.txt`.

## Discovery and banners

Use one manifest record for every published item. Set the original timezone-qualified
`published_at` once, in ISO 8601. Existing items whose original release instant
is unverified must have an explicit `editorial_order`. Dated records sort newest
first, undated records retain their editorial order, and equal instants require
an editorial tie-breaker. Display dates remain Month Year.

Supply `thumbnail` and, when known, `thumbnail_width` and `thumbnail_height`.
Use the approved transparent original where applicable. The catalogue indexes
descriptions and editorial tags without displaying them. Desktop Latest and
search use the complete horizontal list. Mobile Latest renders up to four Type C
banners, one at a time. Previous and next chevrons flank the pagination dots beneath multi-item carousels. An anchor opens the compact complete catalogue. Desktop and
mobile presentation share the same sorted registry.
