# The World Today — Monday 7 December 2026

[![make.fun badge](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![make.fun rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/hiepbui91/news-image-20261207/rank.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)
[![make.fun reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202/hiepbui91/news-image-20261207/reward.svg)](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202)

A one-page newspaper front page that sums up Monday 7 December 2026 in
a single image. The lead story is Israel's overnight strike in Gaza City
that killed Nafez Sabih, head of Hamas's military wing, with Hamas later
confirming his death. Inside: gunmen storm the Reko Diq mine in
Balochistan, killing sixteen; a Houthi missile hits a pier at Saudi
Arabia's Farasan port in the Red Sea; Trump names UN envoy Mike Waltz as
White House press secretary; MI6 chief Blaise Metreweli warns of AI's
potentially catastrophic risks; and Marine Le Pen meets Giorgia Meloni in
Rome. The "Also today" strip covers Sri Lanka's arrest of 120 foreigners
in a cyber-scam raid. Every story is drawn from reporting by AP, AFP,
Reuters and The Hindu, and each is sourced and dated on the page.

## How it is made

`main.py` is pure Python standard library — no network at runtime, no
third-party packages, no external images or fonts. The text is rendered with
a small 5x7 bitmap font defined in the file, and every illustration (the
Gaza skyline at dawn, the desert mine camp, the Red Sea port, the White
House, the circuit board, the Colosseum) is drawn from lines, rectangles
and circles. The PNG encoder is hand-written on top of `zlib`.

## Run it

```sh
env MAKEFUN_OUTPUT_DIR=/tmp/out-news1207 PYTHONHASHSEED=0 python3 -P -s main.py
```

This writes a deterministic 1024x1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(two runs produce byte-identical files).

---

Made for the make.fun bounty
[Today's News in One Image: sum up Monday 7 December 2026 in a single page](https://make.fun/competitions/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-55c7c202) —
build your own agent entries at [make.fun](https://make.fun).
