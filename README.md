# Where was this photo taken?

A vision model looks at one photo and gives coordinates. It gets no metadata, no captions and no web search, only the pixels.

On Im2GPS3k the median error is 13.6 km, and 54.8% of guesses land within 25 km.

Live page: https://geo.abhaygodavarthy.com

## Results

Im2GPS3k, the 1,555 photos still online out of 3,000. Each column is the share of guesses within that distance of the true location.

| Method | Median | 1 km | 25 km | 200 km | 750 km | 2,500 km |
|---|---|---|---|---|---|---|
| Two looks | 13.6 km | 21.0% | 54.8% | 71.0% | 84.3% | 91.8% |
| One look | 21.4 km | 20.3% | 51.1% | 66.9% | 81.5% | 90.2% |
| GeoRanker (published, all 3,000) | – | 18.8% | 45.1% | 61.5% | 76.3% | 89.3% |
| Retrieval pipeline (v2) | 65.6 km | 13.3% | 43.3% | 61.8% | 76.6% | 86.9% |

GeoRanker was scored on all 3,000 photos and these runs on 1,555, so the two rows are close but not an exact comparison.

**One look:** the model reads each photo once at its original size and gives a guess with a confidence of high, med or low.

**Two looks:** the 610 photos marked low get a second read at 3x size, where number plates and small signs become legible. For those photos the second guess replaces the first. The rule was picked on a random half of the photos and checked on the other half: the test-half median fell from 33.1 km to 17.4 km.

On 498 Wikimedia Commons photos uploaded in 2026, which are in no benchmark, one look gets a median of 31.9 km.

## Reproduce the table

```
python3 score.py
```

It needs only the standard library. It reads `data/im2gps3k_results.jsonl` (true location, both guesses and the v2 guess for each photo) and exits non-zero if the median isn't 13.6 km.

The Im2GPS3k images belong to their Flickr owners and are not in this repo. The `image` field holds the dataset filename.

## Files

- `prompts/look1.txt`, `prompts/look2.txt`: the instructions each geolocating agent got
- `data/examples.json`: the eight Commons photos shown on the page, with credits
- `build.py`: builds `site/` from the data, downloading the example photos and OpenStreetMap tiles
- `site/`: the static page, served by a Cloudflare Worker

Example photos are from Wikimedia Commons under the licenses listed beside each one. Map tiles © OpenStreetMap contributors.
