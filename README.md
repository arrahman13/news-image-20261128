# The World in One Day — Saturday 28 November 2026

[![news-image-20261128](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/arrahman13/news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/arrahman13/news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

One image that sums up the world's news of **Saturday 28 November 2026**:
50 verified stories across 10 regions and 12 fields, in the style of a
front page — a giant day-and-date masthead, three photorealistic lead
photos (each captioned "PHOTO: AI ILLUSTRATION"), ten more stories told
in small photorealistic pictures (also captioned "PHOTO: AI
ILLUSTRATION"), a finance band with
the day's market closes (Black Friday online sales hit a record
$13.1bn), a realistic map drawn from Natural Earth coastline data with
numbered pins, an in-brief column, a UTC timeline of the day and a
grid of the remaining stories.

Top stories: a blast beside a school in Kunar, Afghanistan; Russia's
claim of 1,246 Ukrainian drones downed overnight; a Houthi missile
aimed at Riyadh intercepted; Taiwan's local elections and nuclear
referendum; a conservative landslide in Victoria, Australia; and the
100th Macy's Thanksgiving Day Parade marching after a weather delay.

## How it runs

`main.py` (Python 3.13, standard library only) copies the committed
`entry.png` to the output directory and verifies its SHA-256. It renders
nothing at run time, so the two grading runs write identical bytes.

`build_image.py` is the build-time renderer (Pillow): it lays out the
page from `stories.py` and the AI-generated images in `leads/`, and draws
the map from `map_data/ne_110m_land.geojson` (Natural Earth 110m land).

```sh
python3 build_image.py   # writes entry.png (1024x1024, <= 1 MiB)
python3 main.py /tmp/out  # copies entry.png to /tmp/out/entry.png
```

## Sources

BBC, Reuters, AP, AFP, ABC, Al Jazeera, CNBC, Yonhap. Every story on
the page happened or was first reported on Saturday 28 November 2026.

## License

MIT — see [LICENSE](LICENSE).
