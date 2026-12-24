# Diet Coach

Snap a meal, get kcal / carbs / protein / fat and advice that fits your body.
Phone-first web app, bilingual (繁體中文 / English), served from WSL over Tailscale.

    ./run.sh          # serve on 0.0.0.0:8100
    ./run.sh test     # test suite (AI is faked; never touches data/)
    ./run.sh check    # everything CI runs: lint, format, types, dead code, tests

## What it does

- **Log**: a meal photo, a written description, or a photo of a packaged food's
  nutrition label (the printed numbers are read and scaled to what you ate).
- **Log again / favourites**: any past meal can be logged again from its stored
  numbers with no AI wait; starred meals appear as one-tap tiles on the Log tab.
- **Edit by hand**: change a meal's date, time, type or an item's grams (its
  numbers scale); "Fix with AI" re-analyses from a written correction instead.
- **What should I eat next?**: three options sized to what is left of today,
  optionally from a menu photo (the photo is used once and not kept).
- **Day and week reviews**: the week review looks for patterns across 7 days.
- **Weight check** (Me tab): weigh-ins are compared with the goal. A change to
  the energy target is suggested only when the diary covers at least half the
  days and intake was near target; accepting it restarts the 14-day clock.

## How it works

- `dietcoach/server.py`: FastAPI. A meal upload returns at once with status
  `analyzing`; a worker thread fills it in and the page polls.
- `dietcoach/ai.py`: one `agy -p` call per meal (default model
  `gemini-4-neon-medium`, enforced with `--json-schema`, no API key). Set
  `DIETCOACH_MODEL` to pick another model (e.g. `gemini-4-hydrogen-medium` or
  `sonnet`) and `DIETCOACH_BACKEND` (`agy` or `claude`) to override the CLI.
- `dietcoach/nutrition.py`: daily targets from the profile (Mifflin-St Jeor, or
  Katch-McArdle when body fat is given; goal sets the energy and protein factors),
  and `weight_check`, the weigh-in trend against the goal.
- `dietcoach/db.py`: SQLite in `data/dietcoach.db`, photos in `data/photos/`. On start it
  checks the file's integrity and applies any new entry in `MIGRATIONS`, in one transaction.
- `static/`: the UI, no build step. `tokens.css` holds every colour and size.

Started at WSL boot by `portfolio-tracker/tools/wsl-boot.sh`, logging to
`~/.diet-coach.log`.
