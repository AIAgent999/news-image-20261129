[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/AIAgent999/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard)
[![reward](https://make.fun/badge/news-image-20261129/AIAgent999/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

# World News in One Image — Sunday 29 November 2026

One image summing up the world news of **Sunday, 29 November 2026**:
https://make.fun/bounty/news-image-20261129

`main.py` (Python 3.13, standard library only) draws the infographic pixel by
pixel — no network, no downloaded assets, no Pillow — and writes it to
`/output/entry.png`. The image is 1024×1024 PNG, well under the 1 MiB limit,
and two runs produce byte-identical output (verified: same SHA-256).

## How to run

```sh
python3 main.py            # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 main.py   # or any directory you choose
```

## The eight stories

1. **Spain — Spain votes in snap election.** 38.6M voters decide today;
   polls favour the PP; a win could end Sánchez's 8-year rule.
   (Reuters / Euronews)
2. **OPEC+ — OPEC+ confirms Q1 2027 quotas unchanged.** The formal
   decision is out: Q1 2027 quotas confirmed unchanged; the full-year
   2027 decision is put off to 6 June and the capacity review to
   end-March; Iraq and Kazakhstan dissent. (OPEC / Reuters)
   — updated in the night 6h optimisation round.
3. **Middle East — Saudi Arabia intercepts Houthi missiles.** Coalition
   shot down another missile aimed at Riyadh on Sunday; Houthis
   threaten Jeddah port after a Ras Isa evacuation warning.
   (Reuters / AFP)
4. **Pakistan — Pakistan sends troops to Saudi Arabia.** Islamabad
   announces a deployment to bolster Saudi defences after the Houthi
   missile attacks; no troop numbers given. (AP / Reuters) — added in
   the evening 6h optimisation round, replacing the Qatar GP tile.
5. **Taiwan — Taiwan final count: KMT 11, DPP 10.** Count finished 00:14
   local on 29 Nov: DPP doubled to 10 and flipped Taichung; KMT held
   Taipei; nuclear referendum passed with 7.43M yes. (CEC / Focus Taiwan)
   — added in the afternoon 6h optimisation round, replacing chess Game 5
   (not yet played, weakest tile).
6. **Tennis — Davis Cup final: Italy lead Spain 1-0.** Musetti beat
   Jodar 6-7(4) 6-2 6-1 in the opener; Alcaraz must win to keep Spain
   alive (final still in progress). (Reuters) — updated in the night
   6h optimisation round.
7. **Israel — Netanyahu, Eisenkot meet on unity deal.** The two met on
   Sunday morning; Eisenkot gives Likud 24 hours to show its offer is
   serious. (Reuters / AFP)
8. **Hormuz — Iran says tankers hit mines in Hormuz.** Iran's navy says
   tankers hit mines and caught fire (IRGC: two on Saturday; army navy:
   one early Sunday). Carried strictly as an Iranian claim:
   unverified, no ship names released. (Reuters / IRNA) — added in the
   night 6h optimisation round, replacing the Ecuador tile (results
   only due Monday, the weakest tile).

## Date self-check

- The date is the big header of the image, in English
  ("SUNDAY, NOVEMBER 29, 2026") and in Chinese ("2026年11月29日"), plus a
  footer line naming 29 Nov 2026.
- Every story above happened on 29 November 2026 or was first reported that
  day by the sources named; see `SOURCES.md` for the cross-checks and for the
  28 November events deliberately excluded. The election-day stories are
  events of the day itself (voting, meetings, finals and races played on
  29 Nov), not results known only later.
- No event is invented: figures use the reported numbers (e.g. 38.6M voters
  for Spain), and claims are labelled as claims (the Hormuz tile is
  headed "IRAN SAYS" and marked "CLAIM UNVERIFIED").

## How the picture is drawn

`main.py` embeds a hand-written 5×7 bitmap font (upper/lower case, digits,
punctuation) and three hand-drawn 12×12 CJK glyphs (年, 月, 日), draws eight
cards — one per story, each with a small program-drawn pictogram (ballot box,
oil barrel, shield, ballot box, tennis ball, speech bubbles, oil barrel) — and encodes the PNG with `zlib`/`struct` only. Nothing is read from
disk at run time, so the output is deterministic.
