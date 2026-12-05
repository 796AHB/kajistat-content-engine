# KajiStat Daily Content Engine — Run Guide

You are producing **one day** of premium social content for **KajiStat AI** (kajistat.web.app), a web app that runs thesis statistics (Bab 4 / Chapter 4) for Malaysian postgraduate and FYP students. It is sold by subscription.

**Every day, produce 4 files plus captions:**
- 1 BM video (9:16, 1080×1920, 12–16 s) and 1 BM poster (4:5, 1080×1350)
- 1 EN video and 1 EN poster, the **same concept** adapted (not translated word-for-word)
- `captions.md`, with a video caption and a photo caption for each language (generated automatically)

## Steps

1. `bash setup.sh`: installs dependencies, copies the pre-captured app screens from `shots/` into `work/shots/`, and fetches music. Takes 1–3 minutes. It must end with `SETUP OK`.
2. Read `content-log.md`. Pick a concept that has **not** been used (see "Idea bank"; you may invent new ones within the verified claims). Rotate the theme (light/dark opener), the device (phone/laptop) and the music track so consecutive days look different.
3. Write `specs/<YYYY-MM-DD>.json` (copy the format of `specs/example-2026-12-05.json`). The date is today's date in Asia/Kuala_Lumpur.
4. `python3 scripts/daily.py specs/<date>.json --preview`. Then **look at** `work/out/<date>/check-video-bm.jpg`, `check-video-en.jpg` and both PNG posters with the Read tool. Fix anything that overflows the frame, collides or looks unbalanced, and preview again.
5. `python3 -I scripts/daily.py specs/<date>.json` for the full render (about 30 s).
6. Append a line to `content-log.md`, then commit and push (`git add specs content-log.md && git commit -m "content <date>" && git push`).
7. Deliver: send the 4 media files and `captions.md` to the user with SendUserFile, and post a short summary with SendUserMessage (concept, plus the BM and EN hooks).

## Brand and design rules (Apple-style, premium)

- Logo: the "Trend K" icon and lockup in `assets/brand/` (also the `kajistat-brand` skill if it is available). The end card and posters place it automatically: `lockup()` at the top of hero posters, at the foot of text/qa posters, and a large icon on the cta poster and video end card. Never redraw, recolour or stretch it.

- Lots of empty space. Short, declarative lines that end with a period. Examples: "Bab 4. Selesai." / "Chapter 4. Done."
- Use **one** gradient phrase (`"grad"`) per scene at most. Other kinds are `"fg"` (primary) and `"sec"` (grey).
- Themes: `light` (#F5F5F7) and `dark` (#000). Alternate between scenes within a video.
- No emojis in visuals. No stickers, no exclamation marks, no hype words ("terbaik", "best", "gila").
- BM copy uses polished standard Malay (muat naik, penyelia, pelayar web). EN copy uses clean international English.
- Video structure (the end card is added automatically, 3.6 s):
  - an opener `type` scene (2.6–3.4 s)
  - a `device` scene (4.4–5.8 s)
  - optionally one more `type` or `list` scene (2.4–3.0 s)
  - total without end card: 9–12 s
- Line sizes: hero words 150–300, headlines 84–120, sub-lines 44–50 (use weight `"Medium"` and kind `"sec"`). Keep any line within about 1000 px. At size 100, roughly 18 characters fit.
- Stagger `t0`: first line 0.1–0.2, next lines +0.5–0.8.

## Scene types (video)

- `["type", dur, {"theme", "lines":[[text,size,kind,t0,weight?],...]}]`
- `["device", dur, {"theme", "lines", "device":"phone"|"laptop", "shot", "s0", "s1", "st", "sd", "dy"?, "size"?}]`
  - For the laptop, use `"dy":1120, "size":1000`.
  - Scroll animates from `s0` to `s1` starting at `st` over `sd` seconds.
- `["list", dur, {"theme", "title":[text,size,kind,t0], "items":[...], "t0", "dt", "cols":1|2, "size"}]`

## Poster templates (`"template"`)

- `hero_phone` {theme, lines, sub, link, shot, scroll}
- `hero_laptop` {theme, lines, sub, link, shot, scroll}
- `two_phones` {theme, lines, shots:[[shotA,scroll],[shotB,scroll]]}
- `steps` {theme, lines, steps:[[title,sub],...] (3–5)}
- `biglist` {theme, big?, lines, items}
- `text` {theme, lines, body}
- `qa` {theme, lines, qa:[[q,a],...] (max 4)}
- `cta` {lang, tagline?, headline?}

For posters, `lines` take the form `[text,size,kind,weight?]` (no t0). A link is "Ketahui lebih lanjut" (BM) or "Learn more" (EN).

## Screen catalog (`shots/`, copied to `work/shots/`; "_en" = English report)

The app source is deliberately NOT in this repo. If the app UI changes, ask the owner to re-capture screens in a chat session.

Max scroll values are given for phone 560 / poster phone 520 and for laptop 1000 / poster laptop 1040.

| Shot | Shows | Max scroll |
|---|---|---|
| a_rep_top(_en) | report header, integrity warning (scroll 60–200), intro, demographic table (~1000+) | 2039 / 1894 |
| a_rep_t(_en) | independent t-test tables + findings | 1715 / 1593 |
| a_step2 | data upload: 120 responses, 23 columns, data table (BM UI only) | 1254 / 1164 |
| a_step3 | analysis plan; test reasons near bottom (1500–1845) (BM UI only) | 1845 / 1713 |
| b_alpha(_en) | Cronbach's alpha table + interpretation + Bab 5 outline | 678 / 630 |
| b_anova(_en) | ANOVA, Levene, post-hoc Bonferroni, findings | 1456 / 1352 |
| b_cor(_en) | correlation matrix + H₀ decision text (0–250), then Bab 5 outline | 938 / 870 |
| b_reg(_en) | multiple regression (R², β, t, p, VIF) + findings | 938 / 870 |
| b_en_top | English report top | 1975 / 1833 |
| d_rep(_en) | laptop: full report top | 1736 / 1805 |
| d_anova(_en) | laptop: ANOVA tables | 902 / 938 |
| d_step2 | laptop: data upload table | 330 / 343 |
| d_step3 | laptop: analysis plan | 1174 / 1221 |

## Verified product claims (use ONLY these; never invent features or prices)

- Runs in a web browser; no SPSS installation needed. Users sign in with Google.
- 4 steps: title and research questions → upload data → analysis plan (auto-chosen tests, each with a reason) → report.
- File types: .xlsx, .xls, .csv, .tsv. Reads items and builds composite scores; handles reverse-coded items.
- Tests:
  - descriptive / mean and level
  - Cronbach's alpha (with item-total correlations)
  - Shapiro-Wilk and Kolmogorov-Smirnov normality, Levene
  - independent and paired t-test, Welch
  - one-way ANOVA with Bonferroni post-hoc
  - Mann-Whitney U, Kruskal-Wallis (Dunn post-hoc), Wilcoxon signed-rank
  - Pearson and Spearman correlation
  - chi-square / Fisher
  - multiple linear regression (R², β, t, p, VIF)
- Effect sizes (Cohen 1988 benchmarks, η², r).
- APA 7 tables with a "Salin ke Word" (copy to Word) button per table. Export to Word (.docx) and PDF.
- Writes Bab 4 findings text with H₀ decisions (ditolak / gagal ditolak), plus a **Bab 5 discussion outline** with placeholders for the student to complete.
- Report language: Bahasa Melayu or English.
- Every report includes an **academic integrity reminder**: the student must review, rewrite in their own words and follow university AI policy.
- Pricing is **not yet public**: say only "Langganan kini dibuka" / "Subscriptions now open".
- Never claim it passes Turnitin, writes the thesis for you, or replaces the supervisor.

## Music (Tanner Helland, CC BY 4.0; credit is added to captions automatically)

| Track | Feel |
|---|---|
| Deeper | modern electronic, synth bass |
| Syntheticity | synth/piano groove |
| Familiar Roads | acoustic guitar, upbeat |
| Daybreak | piano + jazz guitar, warm |
| Leaving Millie (live piano) | emotional piano + strings |
| Faith | airy guitar/harp/vibes, no drums |
| Destiny | nylon guitar, gentle |
| Crossroads | cinematic strings + piano + drums |

Set `"music": {"track": "<name>", "variant": 0-5}`. The variant picks a different excerpt, so vary it.

## Idea bank (unused concepts; mark them as used in content-log.md)

- Normality: "Normal. Atau tidak." / "Normal. Or not." (Shapiro-Wilk decides parametric vs non-parametric)
- Non-parametric fallback: "Data tak normal? Ada jalan lain." (Mann-Whitney, Kruskal-Wallis)
- Effect size: "Signifikan. Tapi sebesar mana?" / "Significant. But how big?"
- Post-hoc: "ANOVA signifikan. Kumpulan mana?" (Bonferroni)
- Correlation strength: "r = −.37. Sederhana." / "r = −.37. Moderate."
- Regression: "Apa yang meramal apa." / "What predicts what." (R² 16.4%)
- Reverse-coded items: "Item negatif. Diterbalikkan." / "Reverse-coded. Handled."
- Composite scores: "Lima item. Satu skor." / "Five items. One score."
- Demographic table: "Profil responden. Sekali klik."
- Copy to Word per table: "Satu jadual. Satu klik. Terus ke Word."
- Bab 5 outline: "Bab 5. Sudah bermula." / "Chapter 5. Already started."
- PDF export / print: "Cetak. Hantar. Semak."
- Paired t-test (pre/post): "Sebelum. Selepas. Berbeza?" / "Before. After. Different?"
- Chi-square: "Kategori lawan kategori."
- Mean levels (rendah/sederhana/tinggi): "Rendah. Sederhana. Tinggi."
- Google sign-in, nothing to install: "Log masuk. Terus mula."
- Example project: "Tiada data lagi? Cuba contoh."
- For supervisors / lecturers: "Untuk pelajar. Disemak oleh penyelia."
- Weekend / night-before-deadline mood: "Jumaat malam. Bab 4 siap."
- Viva confidence: "Viva. Tanpa debar."
- FYP students: "FYP. Lebih ringan."
- Master's / PhD: "Sarjana. PhD. Satu alat."
- Time comparison: "Dua minggu → dua jam." (keep it relative, no fake stats)
- Integrity series: "Alat. Bukan jalan pintas." / "A tool. Not a shortcut."
- Bilingual: "Tulis dalam BM. Hantar dalam English."
- Teaser countdown to subscription: "Langganan dibuka." (cta template)
