# Higor César — Creative Portfolio

Static portfolio hosted with Sites. The existing private Site identity is in `.openai/hosting.json`.

## Source and output

- `content/home.html` and `content/projects/`: retained editorial content and original artwork sequence from the supplied V12.
- `data/projects.json`: project metadata, categories and featured selection.
- `scripts/build.py`: shared header, navigation, footer, archive, case chapters, image dimensions and responsive image generation. It preserves original artwork files.
- `dist/assets/site.css` and `dist/assets/site.js`: shared design tokens and interaction system, authored directly.
- `dist/`: complete deployable output. Home and project links work without JavaScript; optional interactions enhance them.

Build with Python 3 and Pillow: `python scripts/build.py`.
Check structure: `python scripts/check.py`.
Check archive behavior: `node scripts/check-navigation.cjs`.
Preview: `python -m http.server 8047 --directory dist`.

## UX behavior

Home: hero → selected projects → about → approach → capabilities → contact.
All Work: static index with URL-based filters (`work.html?category=branding`, `campaigns`, or `digital`). Session storage remembers the archive position and selected project. All Work return links restore this context.
Cases: shared navigation, factual retained editorial content, chapter links and related case study. Native dialogs handle the mobile menu and image enlargement; Escape, modal focus and focus return use browser behavior. Project videos use visible playback controls and do not autoplay.

The archive distinguishes ten case studies from thirteen partial archive entries. Two original image URLs remain remote. Behance entries have not been presented as complete galleries.

## Verification limit

Structure, local files, image dimensions, JavaScript syntax, filter state, URL handling and archive restoration are checked. Browser automation was unavailable in this environment, so desktop/mobile rendering and native dialog behavior still need visual verification in a real browser.
