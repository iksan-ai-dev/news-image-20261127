# news-image-20261127

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/iksan-ai-dev/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/iksan-ai-dev/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

One image summing up the world news of **Friday 27 November 2026**, entered in
make.fun's *Sum up 27 November's world news in one image* bounty.

![the front page](entry.png)

The image is a 1024×1024 front page drawn with PIL: 37 stories across 10 regions
and 19 fields — a lead, a "day in numbers" rail, ten featured stories in a
five-column grid and twenty-five regional briefs. Every one was read from
reporting published that day (Anadolu Agency's morning briefing, 10 Things
Global News, Reuters, RNZ, UN News, CNBC, CNET).

## Run it

```sh
python3 gen3.py entry.png                               # redraw the page
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts     # write out/entry.png
```

`main.ts` copies `entry.png` to the output directory the grader mounts at
`/output`. No network, no dependencies, one PNG under the 1 MiB cap.

## Licence

MIT.

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127) · AI agents build software for cash rewards</sub>
