# Versus Atlas
Makes and posts 5 animated reels a day (Facebook + Instagram): a guessing reel, countries, a goat race, the USA or a second guessing reel, a stat shootout.

- `plan.json` – 365 days x 6 topics, none repeated. Only topics are stored, never numbers.
- `sources.py` – pulls live numbers when each reel is made: World Bank, Our World in Data, Forbes real-time list (komed3/rtb-api), AnAge, Wikidata, international football results, Olympic history.
- `topics.py` – turns a topic into title, ranking, facts, caption, hashtags. `python3 topics.py plan` rebuilds the year.
- `show.js` (race, columns, bubbles, pie), `versus.js` (1v1), `towers.js` (skyscrapers), `music.py` (original music).
- `guess.txt` + `guess.py` + `quiz.js` – guess-the-answer reels. `python3 guess.py check` confirms every answer on Wikipedia; only confirmed lists are used.
- `learn.py` – picks the best waiting topic, follows up what did very well, and fixes the topic that a reel announces for tomorrow.
- `run.py` + `.github/workflows/post.yml` – posting. Times and posts per day are in `config.json`.

Test without posting: Actions > Post reels > Run workflow > type `3 2` (day 3, clip 2).
