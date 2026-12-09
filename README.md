# INDIS workshop website

Source of <https://indis-workshop.github.io/>. The current edition, INDIS-SCA 2027 at SupercomputingAsia 2027, is at <https://indis-workshop.github.io/sca2027/>; the root address redirects there.

The site is built with [Jekyll](https://jekyllrb.com/) and served by GitHub Pages: every push to `main` is published automatically, usually within a minute or two.

## Editing content

All content lives in plain-text files under `_data/sca2027/`. You can edit them directly on GitHub: open the file, click the pencil icon, then "Commit changes".

| File | What it contains |
| --- | --- |
| `info.yml` | date, time, room, venue (photo, transit, links), submission and registration links, contact, news |
| `dates.yml` | important dates |
| `text.yml` | prose: about, scope, call for abstracts, registration |
| `topics.yml` | topics of the call for abstracts |
| `program.yml` | schedule |
| `people.yml` | keynote speaker, organizers, program committee |
| `logos.yml` | logo strip ("Organized by", "In conjunction with") |

Conventions:

- Write `TBA` for anything not yet known; it is shown as a TBA badge. `TBA (hint)` shows the hint next to the badge.
- When a deadline is extended, put the old date in `previous:` and the new one in `date:`; the old date is shown struck through.
- Photos of people: see "Portraits" below. Without a photo, initials are shown.
- Logos go in `assets/img/logos/`. Use the official files from each institution; set `dark: true` for logos made for dark backgrounds.
- Photos: use only images that need no attribution (CC0 or public domain) or our own photos. Note the source in a comment next to the image in `info.yml`, as done for the banner and venue photos.
- Text accepts Markdown: `**bold**`, `[link text](https://example.org)`.
- Times in `program.yml` need quotes: `time: "13:30"`.

## Portraits

All portraits go through one script so they look alike: the person is cut out,
shown in greyscale, and placed in front of the same sand-toned, softly blurred
Singapore skyline (`tools/backdrop-skyline.jpg`, CC0).

```sh
pip install opencv-python pillow numpy torch torchvision   # once
python3 tools/portrait.py original.jpg assets/img/people/name.jpg
```

The first run downloads a person-segmentation model (about 160 MB). `--offset 0..1`
chooses which part of the skyline appears (by default it follows from the file
name). Use photos of at least 600 × 600 px; the script warns when the original is
too small. Then set `photo: /assets/img/people/name.jpg` in `people.yml`. People
without a photo get their initials on the same backdrop (`assets/img/people/backdrop.jpg`).

## Previewing locally

Requires Ruby and Jekyll (`gem install jekyll`).

```sh
jekyll serve
# then open http://localhost:4000/sca2027/
```

Jekyll writes the generated site to `_site/`; that folder is ignored by git and can be deleted at any time.

## Adding a new edition

1. Copy `_data/sca2027/` to, for example, `_data/sca2028/` and edit it.
2. Copy `sca2027/index.html` to `sca2028/index.html` and change `edition:`, `title:` and `description:` in it.
3. Set `latest_edition: /sca2028/` in `_config.yml`.

Earlier editions stay online at their own addresses.
