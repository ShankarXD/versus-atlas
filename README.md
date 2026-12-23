# Versus Atlas
Makes and posts 6 animated comparison reels a day (Facebook + Instagram).

- `plan.json` – 365 days x 6 topics, none repeated. Only topics are stored, never numbers.
- `sources.py` – pulls live numbers when each reel is made: World Bank, Our World in Data, Forbes real-time list (komed3/rtb-api), AnAge, Wikidata, international football results, Olympic history.
- `topics.py` – turns a topic into title, ranking, facts, caption, hashtags. `python3 topics.py plan` rebuilds the year.
- `show.js` (race, columns, bubbles, pie), `versus.js` (1v1), `towers.js` (skyscrapers), `music.py` (original music).
- `run.py` + `.github/workflows/post.yml` – posting. Times and posts per day are in `config.json`.

Test without posting: Actions > Post reels > Run workflow > type `3 2` (day 3, clip 2).
