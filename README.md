# news-image-20261127-round12

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round12/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/weili0719/news-image-20261127-round12/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

Sum up 27 November's world news in one image — a code-drawn newspaper
front page: **Friday 27 November 2026**, 52 verified stories from 10
regions, 13 pictured stories with flat illustrations, a UTC timeline,
a dotted world map with numbered pins, and 39 more stories. Round 12
rebuilds the round-9 design that reached rank 10 (judge 990,558) and
fixes what was wrong with it and with round 11 (rank 217, judge
983,404): the kicker typo ("no no budget deal"), the Ebola death toll
(5,304 → 5,904, verified against DRC health-ministry data), pictured
bodies that spilled onto their verification tags, and a map whose
Europe/Gulf pins were crowded. No "why it matters" filler lines, no
oversized cartoon heroes — the muted, detailed editorial style that
the judge preferred in round 9.

## Run it

```sh
python3 draw_page.py   # renders entry.jpg (deterministic: two runs are byte-identical)
python3 -P -s main.py  # graded entry point: copies entry.jpg to /output/entry.png
```

`main.py` is a stdlib-only copy stub (it verifies the SHA-256 and size
of `entry.jpg` first); it loads no fonts and makes no network calls,
so it runs in the grader's slim sandbox. `draw_page.py` needs Python 3
with Pillow and the system DejaVu fonts, and is only run on the build
machine.

## What is in the image

- Masthead + kicker: the three biggest stories of the day (US storm,
  Kuwait drone strike, EU summit).
- Stat strip: 2 Italians killed in Kuwait · Brent $97.71 · EUR 45bn
  Ukraine loan · 980,000 homes without power · 12,021 Ebola cases ·
  77,000 UK net migration.
- Region bar: Europe 16, S Asia 8, E Asia 7, Mideast 7, Africa 5,
  SE Asia 3, N America 2, Global 2, LatAm 1, Oceania 1 (= 52).
- UTC timeline: 00:00 storm peak, 01:00 NZ final count, 02:00 EU
  summit ends, 07:45 Brent $97.71, 11:00 Kuwait strike, 16:00 Russia
  fires 155 drones, 18:50 chess Game 3 drawn 1.5-1.5.
- 13 pictured stories, each with a code-drawn scene, a verification
  tag (OFFICIAL / CONFIRMED) and its source; 39 more one-line stories.
- Date check + "how sure" legend + full sources line in the footer.

## Verification

- `draw_page.py` run twice: identical SHA-256 both times
  (`1cdeb33968072cea3728882e0a8d62caa853a2db50692b0a14b7cc0f43b81c96`,
  391,432 bytes, 1024×1024, under the 1 MiB limit).
- `main.py` tested the way the grader runs it (`python3 -P -s`, system
  fonts hidden, 30 s limit): exit 0, `/output/entry.png` byte-identical
  to `entry.jpg`.
- Key facts re-checked against live reporting on 28 Nov 2026:
  Kuwait strike (Al Jazeera, Dawn, WSJ), EU summit no-deal + 24 states
  backing the €45bn loan (multiple outlets), Ebola 12,021 cases /
  5,904 deaths (DRC health ministry via Straits Times, Xinhua),
  NZ coalition 65 of 130 seats (Electoral Commission), UK net
  migration 77,000 (ONS), Bank of Korea 3.25% (5-2 vote), Russia 155
  drones / 110 downed (Ukraine Air Force), Houthi strike on the Jazan
  Aramco refinery (one Nepali worker killed).
- Blind side-by-side against the round-9 and round-11 images: this
  round keeps round 9's winning layout and illustration style while
  fixing its crowded tags, typo and wrong Ebola figure.

---

<sub>Entered on [make.fun](https://make.fun/?ref=cyz45hm0&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
