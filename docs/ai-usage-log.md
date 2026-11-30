# AI-usage log: Artfolio

This log is a graded part of CA2. It feeds the AI Fluency declaration (Delegation, Description, Discernment, Diligence). Add an entry every time AI does something meaningful for your project, including the times it got things wrong. Paste prompts **exactly** as you typed them.

## Tools I used

| Tool | Version or plan | What I used it for |
|---|---|---|
| Gemini | 3.6 Flash | Initial SQL schema generation, `db.py` data layer, `app.py` wiring, `tests/test_constraints.py`, and unspecified AI decision audit |
| Gemini | 4 Hydrogen | Week 6 Tailwind UI/accessibility redesign, landing page, multi-DSP audio player embeds, and single-track playback controller |

## Log entries

---

### Entry 1: Generate the initial schema

- **Date:** 2026-11-11
- **Tool:** Gemini, 3.6 Flash
- **Task (why I used AI here):** For the lab in week 5 we were tasked to give our app a memory using AI. Rather than letting the AI invent the database structure or guess business rules, I constrained it to act strictly as a translator—implementing my exact tables, constraints and chosen delete rules and required it to explain each constraint in plain English and flag any unspecified design choices so I could audit the SQL line by line.
- **Prompt (verbatim):**

  ```text
  Read docs/data-model.md and AGENTS.md.

  Create ONE file, schema/001_initial.sql, that builds exactly the tables, fields and rules in
  docs/data-model.md, using SQLite syntax.
  - Do not change any other file.
  - Do not add tables or fields I did not list.
  - Use the delete rule I wrote in docs/data-model.md. If it is missing, STOP and ask me.
  - Store dates as TEXT in YYYY-MM-DD form.
  - Put a short comment on each line that has a rule (NOT NULL, UNIQUE, CHECK, REFERENCES).

  After the file, explain each constraint in one line of plain English.
  Then list any decision you made that I did not specify.
  ```

- **What it produced:** Created `schema/001_initial.sql` containing the SQLite DDL for all six tables (`users`, `roles`, `user_roles`, `portfolios`, `projects`, `media`) with all specified constraints and delete rules, along with plain-English constraint explanations and a list of unspecified decisions.
- **Decision:** Accepted
- **Why:** The generated SQL accurately translated every table, field, data type (`INTEGER` and `TEXT`), constraint (`NOT NULL`, `UNIQUE`, `CHECK`, `REFERENCES`), and chosen `ON DELETE` rule (`CASCADE` and `RESTRICT`) from `docs/data-model.md` without adding extra tables or altering my design.
- **What I checked:** Read `schema/001_initial.sql` field by field against `docs/data-model.md` using the Step 5 checklist (verifying SQLite syntax, primary keys, foreign keys, `CHECK` constraints, `TEXT` dates, and delete rules) and reviewed the AI's unspecified design choices (such as the composite primary key on `user_roles`).
- **Decisions the AI made that I did not specify:**
  - Composite Primary Key on `user_roles`: Defined `PRIMARY KEY (user_id, role_id)` so SQLite prevents duplicate `(user_id, role_id)` pairs and gives the junction table a valid primary key.
  - `NOT NULL` on `user_roles` Foreign Keys: Explicitly added `NOT NULL` alongside `REFERENCES` on `user_roles.user_id` and `user_roles.role_id` to match the "Required: yes" column in the data model.
  - Omitted `PRAGMA foreign_keys = ON` inside the migration file: Per `AGENTS.md` Rule 3, foreign-key enforcement is a per-connection runtime setting rather than a schema DDL statement, so it was left out of `schema/001_initial.sql`.
  - No `CHECK` format constraint on `projects.release_date`: Specified as optional `TEXT` (`YYYY-MM-DD`) without a formal `CHECK` expression, so no regex/date format `CHECK` constraint was added.
- **Commit:** `Add initial schema from data model` (`001_initial.sql` applied via `tools/migrate.py app.db`)

---

### Entry 2: Create the database layer and wire it to the Flask app

- **Date:** 2026-11-16
- **Tool:** Gemini, 3.6 Flash
- **Task (why I used AI here):** Generating `db.py` with parameterized CRUD functions for all six tables and updating `app.py` to persist data to `app.db` instead of in-memory lists, while handling missing records (`404`) and constraint violations (`sqlite3.IntegrityError`) gracefully.
- **Prompt (verbatim):**

  ```text
  Read AGENTS.md, docs/data-model.md, schema/ and app.py.

  1. Create db.py with:
     - a get_connection() function that opens app.db, sets row_factory = sqlite3.Row,
       and executes PRAGMA foreign_keys = ON on every connection
     - parameterised CRUD functions (? placeholders, never f-strings or +) for every table
  2. Update app.py to read and write through db.py instead of in-memory data:
     - a missing id returns 404, not a crash
     - a database rule error (sqlite3.IntegrityError) shows a helpful message, not a stack trace
     - no secrets in code

  Do not change the schema or any table/field names.
  Tell me the exact command to run my app on Mac.
  Then list any decision you made that I did not specify.
  ```

- **What it produced:** Created `db.py` with `get_connection()` (enforcing `PRAGMA foreign_keys = ON` and `sqlite3.Row`) and parameterized CRUD helpers for `users`, `roles`, `user_roles`, `portfolios`, `projects`, and `media`, and updated `app.py` to read/write through `db.py` with `404` and `IntegrityError` handling.
- **Decision:** Accepted
- **Why:** All SQL queries use `?` placeholders without string concatenation, `schema/001_initial.sql` was left untouched, secrets were kept out of source code via `os.environ.get("SECRET_KEY", os.urandom(24))`, and the app persisted records across server restarts.
- **What I checked:** Started the app (`python3 app.py`), created a record in the browser, stopped and restarted the server (`Ctrl + C`), and verified the record persisted in `app.db`. Ran `python3 tools/check_db.py app.db --src .` and confirmed zero `✗` errors (`Nothing to fix`), zero orphan rows, and `PRAGMA foreign_keys = ON` detected in `db.py:10`.
- **Decisions the AI made that I did not specify:**
  - Mapped `/work` routes in `app.py` to the `media` table and accepted fallback form field names (`title`, `media_type`, `media_url`) so existing templates stayed working.
  - Removed `/work/<int:work_id>/feature` because `media` has no `is_featured` column in `schema/001_initial.sql`.
  - Defaulted `category_medium` to `"General"` in `create_project()` when omitted from the old project form.
  - Added `AS id` aliases in `db.py` `SELECT` queries for `projects` and `media` to match `.id` references in existing Jinja templates.
  - Removed `init_db()` and `portfolio.db` from `app.py` so migrations are managed solely via `tools/migrate.py` on `app.db`.
- **Commit:** `Wire db.py data layer to app.py`

---

### Entry 3: Write automated database constraint and persistence tests

- **Date:** 2026-11-16
- **Tool:** Gemini, 3.6 Flash
- **Task (why I used AI here):** Writing an automated `unittest` suite in `tests/test_constraints.py` that builds a fresh temporary database from `schema/*.sql` for each test and verifies that invalid data is rejected by `UNIQUE`, `CHECK`, `NOT NULL`, `FOREIGN KEY`, and `ON DELETE` rules without touching `app.db`.
- **Prompt (verbatim):**

  ```text
  Read AGENTS.md, docs/data-model.md, schema/ and db.py.

  Write tests in tests/test_constraints.py using Python's built-in unittest (they must also run
  with pytest). Each test must create a fresh temporary database by running the files in
  schema/ in number order, and must never touch app.db.

  Write one test for EACH of these, each one trying to put BAD data in and checking it is REJECTED:
  - a duplicate value in a UNIQUE field
  - a value that breaks a CHECK rule
  - a missing value in a required (NOT NULL) field
  - a row pointing at a project (or portfolio / user) that does not exist (foreign key), using db.get_connection()
  - my delete rule: RESTRICT on portfolios -> projects (deleting a portfolio with projects is blocked) and CASCADE on users -> portfolios and projects -> media (the children are deleted too)
  Also write:
  - one test that saves a record, closes the connection, opens the file again and finds it
  - one test that asking for an id that does not exist returns None (not an error)

  Do not change my app, db.py or the schema to make a test pass. If a test fails, tell me why.
  Tell me the exact command to run the tests on Mac.
  Then list any decision you made that I did not specify.
  ```

- **What it produced:** Created `tests/__init__.py` and `tests/test_constraints.py` containing 8 automated tests covering `UNIQUE`, `CHECK`, `NOT NULL`, `FOREIGN KEY` (`PRAGMA foreign_keys = ON`), `RESTRICT` and `CASCADE` delete rules, persistence across connection close/reopen, and `None` return values for missing IDs.
- **Decision:** Accepted
- **Why:** All 8 tests run against isolated temporary SQLite files via `tempfile` and `DATABASE_PATH` without modifying `app.py`, `db.py`, `schema/001_initial.sql`, or `app.db`.
- **What I checked:** Ran `python3 -m unittest -v` in the terminal and confirmed all 8 tests executed and passed (`Ran 8 tests in 0.037s — OK`).
- **Decisions the AI made that I did not specify:**
  - Created an empty `tests/__init__.py` file so `python3 -m unittest -v` discovers the `tests` package automatically.
  - Used `tempfile.NamedTemporaryFile` + `DATABASE_PATH` in `setUp`/`tearDown` to isolate every test from `app.db` and clean up temporary `.db` files afterward.
  - Wrote separate tests for both `RESTRICT` (`portfolios -> projects`) and `CASCADE` (`projects -> media`) delete rules.
- **Commit:** `Add constraint tests (UNIQUE, CHECK, NOT NULL, FK, delete rule, persistence)`

---

### Entry 4: Audit all unspecified AI decisions from data layer work

- **Date:** 2026-11-16
- **Tool:** Gemini, 3.6 Flash
- **Task (why I used AI here):** Reviewing every assumption, fallback, naming choice, and structural change the AI made across `db.py`, `app.py`, and `tests/test_constraints.py` so I could explicitly decide whether to keep, change, or reject each one.
- **Prompt (verbatim):**

  ```text
  Do not change any files. Look back over everything you have done in this conversation and
  in this project today.

  List every decision you made that I did not explicitly specify. Include names you chose,
  data types, limits, default values, delete behaviour (ON DELETE), error handling, libraries,
  file locations, and anything you removed or rewrote.

  Give me a table with these columns:
  | Decision | What you chose | What else you could have chosen | Why you chose it | Risk if it is wrong |

  Then tell me which ONE of these decisions you think I should check first, and why.
  ```

- **What it produced:** A 10-row audit table covering every unspecified decision across `db.py`, `app.py`, and `tests/test_constraints.py`, plus a recommendation to inspect the `"General"` `category_medium` fallback and Week 3 HTML form inputs first.
- **Decision:** Accepted (audited each row individually below)
- **Why:** No files were modified, and the audit surfaced every hidden assumption—specifically highlighting that `templates/project_form.html` still lacks a `category_medium` input field, which I noted for the upcoming UI update.
- **What I checked:** Reviewed every row of the table against `docs/data-model.md`, `AGENTS.md`, `app.py`, `db.py`, and `tests/test_constraints.py`, and recorded my `Keep / Change / Reject` decision and rationale for each item.
- **Decisions the AI made that I did not specify:**

| Decision | What you chose | What else you could have chosen | Why you chose it | Risk if it is wrong | My decision & reason |
|---|---|---|---|---|---|
| **Mapped `/work` routes to the `media` table** | Wired `/work`, `/work/new`, and `/work/<id>` in `app.py` to query and insert into the `media` table instead of `work_items`. | Created separate `/media` routes, deleted `/work` routes, or asked you to rename the routes/templates first. | Your Week 3 `app.py` and HTML templates already used `/work` URLs, while `schema/001_initial.sql` replaced `work_items` with `media`. | Users or tests expecting `/media` endpoints won't find them, or the UI label ("Work Items") may feel slightly out of sync with the database table name (`media`). | **Keep** — Preserves all existing Week 3 URLs and Jinja templates without breaking navigation while saving records into the new `media` table. |
| **Accepted both old and new form field names in `create_work()`** | Read `file_name` (or fallback `title`), `file_type` (or fallback `media_type`), and `file_url` (or fallback `media_url`) from `request.form`. | Required only the new schema names (`file_name`, `file_type`, `file_url`) or edited `templates/work_form.html` directly. | Kept your existing `templates/work_form.html` working without touching template files you didn't ask to change. | If `work_form.html` is updated later with mismatched input names, old fallback names could mask a typo instead of failing clearly. | **Keep** — Allows `templates/work_form.html` to submit cleanly right now without altering HTML templates outside the data-layer scope; I can update the template field names in a later UI pass. |
| **Removed `/work/<int:work_id>/feature` (`toggle_feature`)** | Deleted the `toggle_feature` route and displayed the 6 most recent media rows (`db.list_media()[:6]`) as `featured_work` on `index()`. | Added an `is_featured` column via a `002_*.sql` migration or kept a stub route returning `404`. | `schema/001_initial.sql` has no `is_featured` column on `media`, and Prompt 03 forbade changing tables. | Clicking a "Feature" button in an older template (`work_detail.html`) will now return a `404 Not Found` error. | **Keep** — Matches my locked `docs/data-model.md` schema (which has no `is_featured` column) without inventing unrequested schema fields. |
| **Defaulted `category_medium` to `"General"` when omitted** | Used `request.form.get("category_medium", "").strip() or "General"` in `create_project()`. | Returned a `400` validation error requiring `category_medium` or added a dropdown to `templates/project_form.html`. | `projects.category_medium` is `NOT NULL` in `001_initial.sql`, and defaulting prevented your existing `project_form.html` from failing on submit. | Every project created via the old form gets labeled `"General"` instead of a real artistic medium unless you add the field to `project_form.html`. | **Keep (for now) / Note for UI update** — Keeps existing project creation working without `NOT NULL` errors; I checked `project_form.html` and will add a `category_medium` input field in the next UI milestone. |
| **Added `AS id` SQL aliases on `projects` and `media` `SELECT` queries** | Returned `SELECT *, project_id AS id` in `db.get_project`/`list_projects` and `SELECT m.*, m.media_id AS id` in `db.get_media`/`list_media`. | Returned only the exact schema column names (`project_id`, `media_id`) and updated every Jinja template to match. | Your Week 3 templates reference `.id` (e.g., `project.id`), so aliasing preserved template compatibility without rewriting HTML files. | Code calling `dict(row)` sees duplicate ID keys (`project_id` and `id`), which could confuse downstream JSON exports or future refactors. | **Keep** — Cleanly bridges `project_id`/`media_id` in SQLite with `.id` attributes expected by existing Jinja templates without modifying the database schema. |
| **Fallback `SECRET_KEY` using `os.urandom(24)`** | Set `app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24))`. | Raised a `KeyError` if `os.environ["SECRET_KEY"]` was missing, or required a `.env` loader library (`python-dotenv`). | Satisfied the "no secrets in code" rule in `AGENTS.md` while letting `python3 app.py` start immediately without extra terminal setup. | Session cookies and `flash()` messages invalidate every time the server restarts unless `SECRET_KEY` is set in the environment. | **Keep** — Prevents hardcoding secrets in Git while allowing local development to run immediately without extra environment setup. |
| **Removed `init_db()` and `portfolio.db` reference from `app.py`** | Deleted `init_db()` (which ran `schema.sql` against `portfolio.db`) and routed all database access through `db.get_connection()` (`app.db`). | Kept `init_db()` pointed at `schema/001_initial.sql`. | `AGENTS.md` specifies that schema migrations are managed strictly by `tools/migrate.py` on `app.db`. | Running `python3 app.py` on a brand-new machine without running `tools/migrate.py app.db` first will raise `sqlite3.OperationalError: no such table`. | **Keep** — Follows `AGENTS.md` rules so schema migrations are controlled solely by `tools/migrate.py` on `app.db`. |
| **Returned `bool` (`cur.rowcount > 0`) from `update_*` and `delete_*` functions** | Made `update_*` and `delete_*` functions in `db.py` return `True` if a row was affected and `False` otherwise. | Returned `None` or the raw `sqlite3.Cursor` object. | Gives routes and tests a clean way to check whether a record actually existed when updating or deleting. | Minimal risk, though callers expecting the affected row count as an `int` receive a `bool` instead. | **Keep** — Makes route handlers and unit tests readable and explicit when verifying whether an update or delete succeeded. |
| **Created `tests/__init__.py` and `tests/test_constraints.py` with `tempfile` isolation** | Added an empty `tests/__init__.py` so `python3 -m unittest -v` discovers the test module, and used `tempfile.NamedTemporaryFile` + `DATABASE_PATH` in `setUp`/`tearDown`. | Used `:memory:` SQLite databases or required `python3 -m unittest discover -s tests`. | Ensured `python3 -m unittest -v` works out of the box and proved file-level persistence across `close()` and reopen without touching `app.db`. | If `tearDown` is interrupted abnormally, a leftover `.db` file could remain in `/tmp`. | **Keep** — Guarantees `python3 -m unittest -v` discovers all tests automatically and isolates every test run from `app.db`. |
| **Tested both `RESTRICT` and `CASCADE` delete rules** | Wrote two delete-rule tests in `tests/test_constraints.py`: one for `RESTRICT` (`portfolios -> projects`) and one for `CASCADE` (`projects -> media`). | Tested only a single delete rule. | Your data model explicitly uses both rules (`RESTRICT` to protect projects, `CASCADE` to clean up media), so testing both proves the full design. | None — both tests pass and verify your exact rules. | **Keep** — Verifies both sides of my delete-rule design (`RESTRICT` on `portfolios -> projects` and `CASCADE` on `projects -> media`). |

- **Commit:** `Log AI decisions from data layer work`

---

### Entry 5: Redesign UI with Tailwind CSS, add landing page, embed multi-DSP players, and polish accessibility

- **Date:** 2026-11-27
- **Tool:** Gemini, 4 Hydrogen
- **Task (why I used AI here):** Upgrading all Flask Jinja templates for the Week 6 UI/UX and accessibility milestone—applying Arbutus branding (`#FBBF00`), a Light/Dark/Auto theme switcher, WCAG AA contrast and VoiceOver screen-reader support, green creation confirmation pills, a new `/` landing page (`landing.html`), and inline mini audio players for Spotify, Apple Music, YouTube, SoundCloud, Tidal, and Deezer with single-track playback enforcement.
- **Prompts (verbatim):**

  ```text
  would it be hard to create an initial landing page for this app that you land on first and it explains a bit about the function of the app maybe with some cool pics or grpahics and then a button that says something like Click to Enter or something like that ? Then in the future i'd like to change this click to enter button into a Sign up or Log in page.
  ```

  ```text
  change 'Built for Musicians, Producers & Sound Designers' on landing page to 'Built for Artists'
  ```

  ```text
  can we change the name of the Home button at the top of the screen from 'Home' to 'My Portfolio'
  ```

  ```text
  when i add a spotify link to a work item is there any way to embeed a mini spotify player or whatever it's called that let's you play the song in the Artfolio app and also shows you the cover art of the song ?
  ```

  ```text
  i want it to show on the card though, not just when you click inspect asset
  ```

  ```text
  I also want this for any DSP such as Apple Music, Tidal , Youtube , Deesxer etc Soundcloud
  ```

  ```text
  now there's a small blank space under the apple music player. how do we ensure there is no unwanted blank space under any media player? Also is there a way to ensure that only one audio clip can be played at a time on each page?
  ```

  ```text
  great. I'm still able to play multiple embedded players at the same time
  ```

  ```text
  before we push to git hub I want to create feedback messages for when you create new projects or work items that pop up in a green pill or similar informing you that 'insert title here' has been created'
  ```

  ```text
  in lectures we talked about how if fields in a form dont have text in them then text to audio wont be able to read out what needs to be filled in in those fiels for visually impaired people. Can we ensure this doesnt happen on my app ?
  ```

  ```text
  for the dropdown menus the voiceover reads the name of the current selected dropdown item first instead of the Box title and the box descriptors of the dropdowns . is this possible?
  ```

  ```text
  great. that's nearly perfect. But i want voiceover to read the box title before it reads what's in the box and the box descriptors of the dropdowns . is this possible?
  ```

  ```text
  the calendar icon in the pick a date release date field isnt very clearn in Dark mode as it's black on black
  ```

- **What it produced:**
  - Redesigned `base.html` and all project/work templates with Tailwind CSS, the Arbutus yellow (`#FBBF00`) logo and color scheme, a Light/Dark/Auto theme toggle, and dismissible green pill notifications (`'<Title>' has been created.`) when creating projects or work items.
  - Added a new landing page (`templates/landing.html`) at `/` with a **Built for Artists** badge and **Click to Enter Studio** button, moved the main portfolio dashboard to `/portfolio`, and renamed **Home** to **My Portfolio** in the top nav.
  - Created `templates/_media_embed.html` to turn Spotify, Apple Music, YouTube, SoundCloud, Tidal, and Deezer links into playable mini players with cover art on both cards and detail pages, plus a small script in `base.html` so only one track can play at a time.
  - Updated `project_form.html` and `work_form.html` with explicit `<label>` elements, `aria-labelledby`, `aria-describedby` helper text, placeholder dropdown options, and `dark:[color-scheme:dark]` on the date picker so macOS VoiceOver reads every field cleanly and the calendar icon is clear in Dark mode.
- **Decision:** Accepted (after testing in the browser and with macOS VoiceOver and fixing five issues I spotted)
- **Why:** Several parts didn't work properly on the first try, so I tested everything live and asked the AI to fix five issues:
  1. **Blank space under the players:** Spotify and Apple Music iframes had extra empty space underneath them, and shorter cards were stretching to match taller ones. Fixed by setting each platform's exact single-track height (`80px` for Spotify, `150px` for Apple Music, `166px` for SoundCloud, `90px` for Deezer, `150px` for Tidal), removing the dark background wrapper, and adding `items-start` to the card grids.
  2. **Broken `index.html` template:** The AI cut off the bottom of `index.html` (`{% endfor %}` and `{% endif %}` were missing), which caused a Jinja `TemplateSyntaxError` on `/portfolio`. I spotted the error in the browser and got the full file to fix it.
  3. **Multiple songs playing at once:** The first script only checked `window.blur`, which failed when clicking straight from one music player into another. Updated it to track which iframe is hovered/focused and automatically pause or reset the previous player.
  4. **VoiceOver reading order on form dropdowns:** On `<select>` menus, macOS VoiceOver read the pre-selected option first instead of the field title, and putting both the label and hint in `aria-labelledby` read the description before the selected value. Fixed by adding a disabled placeholder `<option>` (`Select a project...`), pointing `aria-labelledby` strictly to the box title, and pointing `aria-describedby` to the helper text underneath so VoiceOver reads **Box Title → Selected Value → Helper Description**.
  5. **Invisible calendar icon in Dark mode:** The native `<input type="date">` icon on `project_form.html` stayed black against the dark background. Added `dark:[color-scheme:dark]` so it renders as a crisp white icon in Dark mode.
- **What I checked:**
  - Tabbed through the pages and forms with macOS VoiceOver (`Cmd + F5`) enabled to confirm the skip link, focus rings, and exact spoken order for every text box, dropdown, date picker, and button.
  - Tested Light, Dark, and Auto modes, created new projects and work items to verify the green confirmation pill, and played Apple Music and Spotify tracks back-to-back on `/portfolio` and `/work` to make sure there were no blank gaps and only one song played at a time.
  - Zoomed in to 200% to ensure app is still useable
  - Made sure there was no horizontal scrolling at 375px width for mobile devices
  - Checked colour contrast in Dev Tools
  - Checked Form Labels in Dev tools
- **Decisions the AI made that I did not specify:**
  - Kept the Flask route function named `index()` on `/portfolio` so existing `url_for('index')` links didn't break.
  - Put all the music platform embed logic in one shared template (`templates/_media_embed.html`) instead of repeating it across four HTML files.
  - Used Flask's `flash(..., "success")` category in `app.py` to render green confirmation pills separately from amber error banners.
  - Styled the SoundCloud player button in Arbutus yellow (`#FBBF00`) and used privacy-enhanced YouTube embeds (`youtube-nocookie.com`).
  - Used `postMessage` pause commands for Spotify, YouTube, and SoundCloud, and reloaded the iframe `src` for Apple Music, Tidal, and Deezer to stop playback.
- **Commit:** `Redesign UI with Tailwind, add landing page, embed multi-DSP players, and polish accessibility`

### Entry 6: Customise portfolio layout/headings, merge Work Items into Projects, and support multiple custom Project sections

* **Date:** 2026-11-30
* **Tool:** Gemini, 4 Hydrogen
* **Task (why I used AI here):** Making the **My Portfolio** page customisable so I can rename headings, change the order of what shows up first, add multiple Project section headings, and display playable music/video players directly on Project cards instead of having a separate Work Items section.
* **Prompts (verbatim):**

  ```text
  I want to be able to customise the layout and Titles of My Portfolio. Meaning I want to be able to adjust the order of what is seen first in the portfolio and what each Title says.
  ```

  ```text
  great that worked. but when i clikc open project i get this error
  ```

  ```text
  great that worked. Now i want to restructure how projects and work items work. I dont want a section for work items anymore. Instead I just want to be able to create Projects that are displayed like the Featured work items are on My Portfolio as shown in the screenshot . And I want to get rid of the Featured Work Items and Recent work items sections.
  ```

  ```text
  ok that worked but i want to be able to add multiple prject section heading to My portfolio , not just one
  ```

* **What it produced:**
  * Added a **Customize Layout & Sections** button and panel to the **My Portfolio** page so I can edit my main title, badge text, and bio, move sections up or down to change what appears first, show or hide sections, and create, rename, or delete multiple Project section headings.
  * Updated the database (`db.py`) so it automatically adds the new layout and section settings to `app.db` when the app runs, without deleting any of my existing tracks or projects.
  * Removed the **Work Items** link from the top navigation bar and removed the old **Featured Work Items** and **Recent Projects** sections from **My Portfolio**.
  * Updated the **New Project** form and Project cards so when I create a Project, I can choose which section heading it goes under and paste a SoundCloud, YouTube, Apple Music, Spotify, Tidal, or Deezer link to show a playable mini player directly on the Project card.
* **Decision:** Accepted (after spotting and fixing two errors during testing)
* **Why:** The customiser, unified Project cards, and multiple Project sections work smoothly in the browser and save properly to `app.db`, after catching and fixing two errors while testing:
  1. **Error when opening a project:** Clicking **Open project** caused an error because `app.py` looked for a function name (`list_media_for_project`) that hadn't been added to `db.py` yet. Fixed by adding that helper function to `db.py`.
  2. **Indentation typo in `db.py`:** When I pasted the fix into `db.py`, the spacing was slightly off, showing a red error line in VS Code. Fixed by replacing `db.py` with the properly spaced version.
* **What I checked:**
  * Opened `http://127.0.0.1:5001/portfolio` and checked that all my existing tracks (*Good Location Soundcloud*, *Faded Soundcloud*, *Dangerous Lyric Video*, *Back To Life Apple Music*) showed up automatically as Project cards with working players.
  * Tested adding multiple custom Project section headings in **Customize Layout & Sections**, moving them up and down, saving, and refreshing the page to make sure the changes stayed saved.
  * Clicked into individual projects to make sure the project details page opened without errors, and tested creating a new Project inside a specific section.
* **Decisions the AI made that I did not specify:**
  * Set the database to update itself automatically when the app starts instead of requiring a manual database reset, keeping all my existing records safe.
  * Kept the older `media` table working behind the scenes so my previously uploaded tracks automatically appeared on the new Project cards without needing to re-enter them.
  * Redirected any old `/work` links to `/projects` instead of deleting them so old links don't lead to a "Page Not Found" error.
  * Gave each custom Project section a hidden background ID (`sec_default`, `sec_<timestamp>`) so renaming a section heading keeps all its projects attached, and automatically moves projects to the first section if you delete a section.
  * Set the app to run on port `5001` instead of `5000` so it doesn't clash with macOS AirPlay on port `5000`.
* **Commit:** `Add multi-section portfolio layout customizer and unify media embeds into projects`