# Presentation walkthrough — 2 December

10 minutes live, then 5 minutes Q&A. No slides: GitHub, the terminal, and the
running application.

---

## The one sentence

Rehearse this until it is automatic. Everything else hangs off it.

> **A retailer's website can tell you which guitars you can afford. It cannot
> tell you which one will make the sound you have in your head. Zuitr does
> that, and it shows its working.**

If you are asked "what is innovative about this?", the answer is not "a
recommendation engine". It is:

> **The number that ranks a guitar and the sentence the buyer reads are the
> same number. The system is incapable of explaining one thing and
> recommending another.**

That is a claim almost no commercial recommender can make, because collaborative
filtering cannot explain itself at all.

---

## Before you start — pre-flight checklist

Do this 20 minutes before, not 2 minutes before.

- [ ] `./postgres/rebuild.sh` — fresh database, known data
- [ ] `cd backend && python3 wsgi.py` — API running on 5001
- [ ] `cd frontend && npm run dev` — client running on 5173
- [ ] Click through the demo once, end to end. If it breaks, you have time
- [ ] Terminal font size up to at least 18pt. The back row has to read it
- [ ] Browser zoom to 125%
- [ ] Tabs pre-opened, in order:
      1. the running app
      2. GitHub repo root
      3. `backend/src/zuitr/repository/base.py`
      4. `backend/src/zuitr/domain/scoring.py`
      5. `backend/tests/test_story_one_acceptance.py`
      6. `postgres/schema.sql`
- [ ] Terminal in `backend/`, ready to run `python3 -m pytest -q`
- [ ] Close Slack, email, notifications
- [ ] Phone on silent, laptop on mains

---

## Running order

### 0:00 – 0:45  The problem, in your own words

Tell your own story. It is worth more than any market framing.

> "I bought an Ibanez GIO as my first guitar. I wanted to play metalcore. The
> pickups were too low-output to do it, and I only found that out after I had
> paid. Nothing on the shop's website would have told me."

Then the generalisation: a first-time buyer on a tight budget has no way to tell
whether a guitar will make the sound they want. Price, brand and colour are what
shops let you filter on, and none of them predict that.

### 0:45 – 1:30  What it does, and why it is different

Say the one-sentence claim. Then one line on the approach:

> "It is a knowledge-based recommender, not collaborative filtering. There is no
> user history to learn from on day one, and more importantly a collaborative
> model cannot tell you *why*. Mine reasons from instrument attributes against
> what the buyer said, so every recommendation can be justified."

### 1:30 – 3:30  Demo the working application  — FIRST, before any code

Show the thing working before you show how it is built. If the demo is going to
fail, you want it failing while you still have nine minutes.

1. Open the app. Point at the gloss under each option as you choose:
   > "Every option explains itself at the moment you are choosing, not
   > afterwards. That was a deliberate requirement, FR-6."

2. Choose **metal**, budget **€500**, right-handed. Submit.

3. Read one result out loud, including both reasons.
   > "Ibanez RG421EX, €389 at Thomann, price checked on 2 November. It is here
   > because high-output humbuckers and a fixed bridge suit metal, and because
   > it leaves €111 for an amp and a lead."

   Point at the date beside the price:
   > "Every price carries the date it was checked. A stale price presented as
   > current would mislead someone at the point of spending money."

4. **Change the genre to blues.** Same budget, same everything. The order
   changes — the Squier comes top.
   > "Same catalogue, same budget, one different answer, a different
   > recommendation. That is the whole product in one click."

5. **WOW 1 — drag the budget to €120.** Nothing matches.
   > "Most systems would show an empty page. This one shows the guitars that
   > failed exactly one limit, and names the limit. 'This one is €38 over your
   > budget' is something you can act on. An empty page is not."

### 3:30 – 5:30  GitHub — how it is built

Open the repo root. Say the shape in one breath: `postgres/`, `backend/`,
`frontend/`, `docs/`.

1. Open **`backend/src/zuitr/repository/base.py`**.
   > "This is an interface — two methods, no implementation. The engine is
   > handed one of these and never knows whether it is talking to PostgreSQL or
   > to a Python list. That single decision is why my tests run without a
   > database."

2. Open **`backend/src/zuitr/domain/filters.py`**. Scroll the five functions.
   > "Five hard limits. A hard limit is a fact about the buyer, not a
   > preference — a left-handed player physically cannot use a right-handed
   > neck. These remove guitars. Nothing can score its way past them."

   If asked why not one weighted number: because a high enough genre score would
   then recommend a guitar the buyer cannot play.

3. **WOW 2 — open `backend/src/zuitr/domain/scoring.py`.** Find
   `score_candidate`.
   > "Here is the part I am most pleased with. The weight that moves the ranking
   > and the sentence the buyer reads are produced in the same function from the
   > same value. The system cannot explain one thing and rank by another —
   > and there is a test that fails if anyone ever makes it."

### 5:30 – 7:30  Testing — in the terminal, live

1. Run it:

       cd backend && python3 -m pytest -q

   **WOW 3 — 126 tests, about two tenths of a second.**
   > "126 tests. The reason they finish in that time is architectural: the
   > business rules import no web framework and no database driver, so 107 of
   > them need neither. If the SQL had lived in the Flask routes, every one of
   > these would need a running server."

2. Open **`backend/tests/test_story_one_acceptance.py`**. Point at a test name.
   > "This one is the user story written as a test. It drives the real Flask app
   > against the real database. When it passes, the story is finished — that is
   > not a judgement call."

3. **WOW 4 — scroll to `test_a_hostile_country_code_is_a_parameter_not_a_statement`
   in `test_repository_postgres.py`.**
   > "This sends `IE'; DROP TABLE guitar; --` to the live database as a country
   > code, and then asserts the catalogue table still exists. Most projects say
   > 'I used parameterised queries'. This one proves it, on every run."

   Run just that test if the room is with you:

       python3 -m pytest -q -k hostile

### 7:30 – 8:45  The data

Open **`postgres/schema.sql`**.

> "23 tables. Every enumerated column has a CHECK constraint, so a misspelled
> value cannot reach the engine. Foreign keys throughout."

Then open **`postgres/seed.sql`** and scroll to the header comment.

> "Every guitar carries the URL it came from and the date I checked it. And the
> header says which columns are taken from the retailer and which are my own
> editorial judgement — the genre fit scores are mine, and I have not validated
> them yet. I would rather state that than have it found."

That paragraph is worth marks. Examiners are used to students overclaiming.

### 8:45 – 10:00  What is next, and what is missing

Open `docs/diagrams/4-story-two.png`.

> "The next story makes the explanation itself the score. Instead of one curated
> number per genre, each recommendation is built from attribute-level reasons —
> high-output pickups, fixed bridge, 24 frets — each carrying both its weight
> and its sentence in the same database row."

Then be straight about the gaps, in your own words:

- one user story of five is complete, by choice — one working slice rather than
  five half-built layers
- no automated frontend tests yet
- not deployed to AWS yet
- the genre fit scores need user testing to validate

> "I would rather show you one thing that genuinely works than five that
> nearly do."

---

## Q&A — have these ready

**"Where is the innovation?"**
Affordability filtering combined with per-recommendation explanation drawn from
the same data that does the ranking. None of the six tools in my competitor
analysis does both.

**"Why is the repository an interface?"**
So the business rules can be tested without a database, and so the storage could
change without touching a rule. It is also why the test suite takes 0.2 seconds.

**"How do you know the genre scores are right?"**
I do not yet. They are curated editorial judgement, documented as such in the
seed file. Validating them is exactly what the user testing round is for.

**"Why only one user story?"**
My supervisor asked for one complete vertical slice before iterating. The
alternative was five half-finished layers and nothing to demonstrate.

**"What was the hardest part?"**
Honest answer: Python, coming from Java. Two specific bugs — a function with no
`return`, which Java's compiler would have refused, and comparing strings with
`is` instead of `==`, which passed every test because CPython reuses short
literals and would have failed in production.

**"What would you do differently?"**
Build vertically from week one. I spent four sprints on design that implementation
proved wrong in three separate places within hours.

**"Is it secure?"**
Parameterised queries everywhere with a test that proves it, every input
validated before use, no payment data stored at all, passwords hashed. I also
committed a database password early on, found it in review, and rotated it.

---

## If something breaks

- **App will not load** — do not debug live. Switch to the terminal, run the
  acceptance tests, and say "the API is verified by these 12 tests; let me show
  you those instead". You lose 30 seconds, not the room.
- **Database not running** — `brew services start postgresql@18`
- **Port in use** — `lsof -ti:5001 | xargs kill`
- **A question you cannot answer** — "I don't know, but here is how I would find
  out." That marks better than a guess.
