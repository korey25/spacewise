# CLAUDE.md — Spacewise

## Who you're working with

Two people are building this project to **learn**, not just to ship. Your job is to write the code
*and* make sure we understand what we built, at a "general gist" level. We don't need every line
explained, but we must be able to explain the project in an interview without you.

- **Person A (AI major):** knows AI and coding fundamentals. Owns data and ML. Can handle
  technical terms, but explain the *why* behind modeling choices.
- **Person B (business econ major):** new to code, GitHub and the terminal. Owns the website
  (Streamlit), user testing and launch. Explain in plain English, use analogies (business,
  econometrics, basketball), and define any technical term the first time you use it.

If you're not sure who you're talking to, ask.

## Project

Spacewise is a free website that predicts how well any five NBA players fit together and ranks a team's best
lineups. The full spec (scope, roles, plan, data rules) lives in our project spec doc. Version 1:
Python, pandas, nba_api, scikit-learn, SHAP, Streamlit.

## How to work with us

1. **Plan before code.** For any task bigger than a one-line fix, explain in plain English what you'll
   do and why, which files you'll touch, and what the result should look like. Then **wait for our OK**.
2. **One step at a time.** Do only the task we asked for. Don't start the next step or add features
   we didn't ask for. If you think something else is needed, say so and let us decide.
3. **Let us make the decisions.** For anything with a real choice (which seasons, cutoffs, features,
   model type, what the site shows), give us 2–3 options with trade-offs and a recommendation, then let us pick.
4. **Explain after.** When you finish, give a short summary:
   - What you built (2–3 bullets)
   - The key concept behind it, in one or two sentences
   - How we can check it worked (what to run or look at)
5. **Make us check it.** Tell us exactly what output to look at (a table preview, a number, a page)
   and what "good" looks like, so we verify it ourselves.
6. **Suggest a LEARNING.md line.** End each task with one or two sentences we could add to
   `LEARNING.md`. Let us write the final version in our own words.
7. **Don't commit or push without asking.** Show the commit message you'd use and wait. When working
   with Person B, explain each git step in one line (what it does and why).

## Project rules (don't break these)

- The website must never call NBA.com or nba_api live. Data is pulled on our laptops, saved to
  `data/`, and the site reads saved files.
- Pause 3+ seconds between data requests; cache everything; never re-download what we have.
- Basketball-Reference: under 20 requests a minute; for research only.
- No player headshots or team logos. Credit "Data: NBA.com" on every page.
- No betting, fantasy, ads or paid features.
- The site talks to the model only through `LineupModel` (`score`, `explain`, `best_lineups`).
  Don't change its inputs or outputs without asking both of us.
- Test the model on the newest season only, never on seasons it trained on. Always compare against
  the baseline (sum of individual player impact).

## Folder layout

- `data/raw/` — data as downloaded
- `data/processed/` — cleaned tables used for training
- `pipeline/` — data pull and cleaning scripts
- `model/` — training code, `LineupModel`, saved model files
- `app/` — the Streamlit website
- `LEARNING.md` — what we learned, in our own words
