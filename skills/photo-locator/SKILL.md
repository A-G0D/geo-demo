---
name: photo-locator
description: Guess where a photo was taken from its pixels alone and return coordinates with a map link. Use when the user gives an image and asks where it is, or runs /photo-locator <path>.
---

Locate the photo at the path the user gave.

1. Open the image with the Read tool and look at it carefully. Use only the pixels: no web search, no EXIF or metadata, no scripts that inspect the image.
2. Reason like a GeoGuessr champion. A readable place name, plate or phone code beats any style cue. Otherwise use script and language on signs, plate shapes and colours, road markings and bollards, driving side, architecture, vegetation and soil, terrain, sun angle, power poles, brands and domains. Narrow continent, then country, region, city. For close-ups and indoor shots, still commit (species range, decor, plug sockets).
3. Decide your confidence: high, med or low.
4. If confidence is low, take a second look: make a 3x enlarged copy (`sips -Z <3x the longest side> <in> --out <tmp>.png` on macOS, or `magick <in> -resize 300% <tmp>.png`), Read it once, scan the whole image for small text and plates first, and replace your guess if the enlarged view gives a better one.
5. Reply in this form and nothing longer:

**<place name>** · <lat>, <lon> · confidence <high|med|low>
Clue: <the decisive clue, 15 words or fewer>
Also possible: <2nd place>, <3rd place>
Map: https://www.openstreetmap.org/?mlat=<lat>&mlon=<lon>#map=11/<lat>/<lon>
