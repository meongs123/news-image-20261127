[![news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/c/news-image-20261127/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/meongs123/news-image-20261127/rank.svg)](https://make.fun/c/news-image-20261127/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/meongs123/news-image-20261127/reward.svg)](https://make.fun/c/news-image-20261127/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

# news-image-20261127

A make.fun bounty entry: one flat-vector broadsheet image summing up the world's news of **Friday, 27 November 2026** — 27 dated stories, 7 regions, 14 fields, 11 headline cards + a 16-story index, a world map with pins, a UTC timeline and a DATE CHECK audit.

![Friday, 27 November 2026 — the world in one day](entry.png)

## The day in the image

- **US disables ship breaching Iran blockade** — M/V Pacific Archer halted in the Gulf of Oman; propulsion disabled, crew unharmed; the 15th ship disabled since the blockade began.
- **EU summit fails** — the €45bn Ukraine loan is stalled; 24 of 27 members back it, no deal yet.
- **Hackers breach US Air Force Cloud One** — access revoked; scope and whether data was taken are unknown.
- **Black Friday in the dark** — the Thanksgiving storm cut power to 980,000 at its peak; 600,000 still out on Black Friday.
- **Cult leader guilty over 123 deaths** — Paul Mackenzie convicted of manslaughter in Mombasa.
- **NZ deadlocked 65–65** — coalition 1 short, no majority.
- **Houthi strike hits Aramco** — 1 killed (26 Nov).
- **WHO issues new Ebola guidance** (26 Nov).
- **Canada's court largely upholds Bill 21**.
- **Gaza strikes continue**.
- **Spain votes Sunday** — campaign ends before Sunday's vote.
- Index (16 more dated stories): 8 migrants dead off the Canary Islands; 13 soldiers killed in Niger's Sanam (26 Nov); India frees 164 from a cyber-scam ring; 17 villagers killed in Nigeria's Plateau (25 Nov); $254M fashion orders shift to India (18 Nov); Trump backs Iraq's PM on state control; the Gaza flotilla is back, a corvette sunk 22 Nov; CPTPP opens talks with 3 applicants; Seoul returns 6 fishermen, 1 defects; Erdogan ratifies the Mecca defence pact; Australia sanctions 2 Iran-linked men; NASA unveils its first space-crop system; Wall Street rallies, Nasdaq +2.31%; Italy into a 4th straight Davis Cup final; Brazil rallies, Trabuco accepted 26 Nov; Steelers 27–5, Forest 3–2 Chelsea.

All eleven card illustrations are original flat-vector illustrations drawn from code for this entry — no news photographs were copied. The image itself is generated from code (`compose_cards.py`: PIL primitives + Liberation fonts, no external assets, no network), so every illustration is drawn, not copied. All text is rendered in code so it stays sharp and correctly spelled. The world map is drawn from code too, with pins placed from the real longitude/latitude of each story.

## How it runs

`main.ts` (Node 22, standard library only) copies the shipped `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png`. It runs no build step and writes nowhere else.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
```

Bounty: https://make.fun/bounty/news-image-20261127
