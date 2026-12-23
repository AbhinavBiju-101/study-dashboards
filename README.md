# Study Dashboards

Parent site that lists every study dashboard and routes to it. All dashboards are mounted
inside **one** Render web service (Render exposes one port per service, so 4000/4001/4002/4005
can't be hosted side by side).

| Subject | Local port (standalone) | URL on the hub |
|---|---|---|
| EVS | 4000 | `/evs/` |
| Basic Engineering | 4001 | `/be/` |
| BAENG101 | 4002 | `/baeng101/` |
| BAPHY105 (QM) | 4005 | `/phy/` |

```
app.py            hub routes + APIs, mounts each dashboard (DispatcherMiddleware)
subjects.py       the registry: one entry per subject (card text, colour, notes-page pattern)
banks.py          normalises the 4 quiz banks for the mixed quiz
search.py         full-text index over every dashboard's notes
templates/ static/  hub pages (light theme), favicon, client JS
dashboards/<slug>-dashboard/  your Flask projects, unchanged (evs-dashboard, be-dashboard, ...)
render.yaml       Render blueprint
```

## Hub pages
| Page | What it does |
|---|---|
| `/` Home | Streak, quizzes, accuracy, quick-start actions, per-subject progress, recent activity |
| `/subjects` | Subject cards with jump-links to every week/topic/module |
| `/quiz` Mixed quiz | Pick any subjects/topics/Bloom levels, balanced sampling, retry missed, presets (`?preset=quick`, `?preset=weak`) |
| `/progress` | Accuracy by subject and Bloom level, weak areas, trend, 16-week heatmap, history, export/import/clear |
| `/search` | Full-text search across all notes; each hit deep-links to its section |

Progress comes from the mixed quiz **and** from each dashboard's own quiz: a one-line guarded
`hubRecord(...)` call in each dashboard's quiz-result code reports to the hub (a no-op when a dashboard runs standalone).
Section labels match between the two, so results merge on the Progress page.

## Run locally
With Docker: `docker build -t study-dashboards . && docker run -p 3000:10000 -e SECRET_KEY=dev study-dashboards` then open http://127.0.0.1:3000.

Without Docker:
```
pip install -r requirements.txt
python app.py          # http://127.0.0.1:3000
```
Each dashboard can still be run on its own (`cd dashboards/evs-dashboard && python app.py`).

## Deploy to Render
1. Push this folder to a GitHub repo.
2. Render -> New -> **Blueprint** -> pick the repo (it reads `render.yaml` and builds the `Dockerfile`).
   Or New -> Web Service -> Language: Docker. Render supplies `$PORT`; the container honours it.
3. `SECRET_KEY` is generated for you. Free instances sleep after idle, so the first load can take ~30-60 s.

## Add a subject later
Put the Flask project in `dashboards/<slug>-dashboard/` (must expose `app` in `app.py`, use `url_for` for links),
add one entry to `subjects.py`. It is mounted and gets a card automatically.

## Notes
- Everything shares one domain, so browser `localStorage` is shared. Current keys don't collide (`b101`, `qm_*`).
  New dashboards should prefix their keys.
- Dashboards get a small "All subjects" pill (bottom-left) when served through the hub; standalone runs don't.
- The old nested copy `evs-dashboard/evs-dashboard/` from the zip was older and was left out.

## Supabase later (quiz outcomes)
All reads and writes go through `static/hub-store.js` (`read`, `record`, `clear`, import/export), so moving to Supabase
means changing that one file: `record()` posts the attempt (`subject, mode, secs, rows`) to a `/api/results` endpoint
backed by Supabase (`SUPABASE_URL` / `SUPABASE_KEY` as Render env vars) and `read()` loads it back. Nothing else changes.
Until then, history lives in each browser, so use Progress -> Export backup to move it between devices.

## Quiz marking & clearing answers
- Every quiz (dashboards and the mixed quiz) has a **Clear answer** control (click a chosen option again to deselect; skipped = unanswered).
- Before starting, a **marking scheme** panel sets marks for correct / incorrect / unanswered (default +2 / −1 / 0). It is saved in the browser (`hub.marking`) and shown on result screens and the Progress history. BAMAT101 (self-graded) is exempt.
- Marking is injected by the hub, so it only appears when dashboards are served through the hub.

## Accounts (optional, Google sign-in via Supabase)
The app is anonymous by default (data in localStorage). To enable accounts you **do** need a free Supabase project (it provides Google OAuth + Postgres):
1. Create a project at supabase.com. In *SQL editor*, run `supabase/schema.sql` (tables + row-level security).
2. *Authentication → Providers → Google*: enable it with a Google Cloud OAuth client (Web). Put Supabase's callback URL in Google's "Authorized redirect URIs".
3. *Authentication → URL configuration*: set Site URL to your Render URL and add it to Redirect URLs.
4. On Render set env vars `SUPABASE_URL` and `SUPABASE_ANON_KEY` (the public anon key; safe in the browser because RLS limits each user to their own rows).
Without these, the Account page says sign-in isn't configured and nothing else changes. Free-tier Supabase projects pause after inactivity.

## Common reader (experimental)
`reader.py` → `CommonReader` reads each dashboard's notes pages in-process (via the test client, using `note_pattern` in `subjects.py`) and builds one normalised outline: course → modules → topics → subtopics, with reading time. Views: `/c` (library), `/c/<slug>` (common dashboard), `/api/common/<slug>.json`. A new subject needs only a `subjects.py` entry. Quality depends on each dashboard's headings; repeated box labels are filtered.

## Quiz marking & clearing answers
Every quiz has a **Clear answer** control (click a chosen option again to deselect). Before a quiz, a **marking scheme** panel sets marks for correct / incorrect / unanswered (default +2 / −1 / 0), saved in the browser and shown on results and Progress. It is injected by the hub, so it only appears when dashboards are served through the hub. BAMAT101 (self-graded) is exempt.

## Accounts (optional, Google sign-in via Supabase)
Anonymous by default (localStorage). For accounts you need a free Supabase project: run `supabase/schema.sql`; enable the Google provider (Google Cloud OAuth client; Supabase's callback URL as redirect URI); set Site URL and Redirect URLs to your Render URL; set env vars `SUPABASE_URL` and `SUPABASE_ANON_KEY` on Render (the public anon key; row-level security limits users to their own rows). Without them the Account page says sign-in isn't configured.

## Common reader (experimental)
On **Subjects**, each card has a "Common reader" link. `reader.py` reads each dashboard's notes pages in-process, strips dashboard chrome, and re-renders the actual content (text, tables, callout boxes, inline SVG, images, KaTeX maths) in one layout: `/c/<slug>` (overview) and `/c/<slug>/<n>` (reader). `/api/common/<slug>.json` gives the model. Placeholder pages (< 150 words, "not written yet") are skipped. Dashboard-specific interactivity is not carried over.

## Adding a subject
1. Put the Flask project in `dashboards/<slug>-dashboard/` (its `app.py` must expose `app`; helper modules beside it are fine).
2. Add an entry to `subjects.py` (`slug, code, title, blurb, unit, accent, note_pattern, local_port`; `has_quiz: False` if it has no quiz; `practice: "problems"` for self-graded banks).
3. If it has an MCQ bank, add a loader in `banks.py` (`_flat(slug)` handles the syllabus-driven `{questions:[{module,topic,subtopic,bloom,question,options,answer}]}` layout; an empty bank is skipped). The label your quiz sends to `hubRecord` must equal the mixed-quiz section label (subtopic title for `_flat`).

Current subjects: EVS, BE, BAENG101, BAPHY105 (phy), BAMAT101, BACHY105, BACSE103, BACSE104, BAJAP101, BAMAT207. BACSE104 and BAMAT207 ship with empty quiz banks, so they join the mixed quiz as soon as questions are added.

## Search overlay, highlights & notes, continue reading
- **`/` search overlay (or Ctrl/Cmd+K), on every page including inside dashboards:** searches every subject's notes plus your own highlights, and lists quick jumps (Home, Subjects, Progress, each dashboard). Enter opens the result, even in a different dashboard; Ctrl+Enter shows all results. It ignores `/` while you type in a field.
- **Highlights & notes** (`static/hub-notes.js`, injected into every notes page and the Common reader): select text, pick a colour or "✎ Note"; click a highlight to edit its note or delete it. Stored as a text quote plus context (not DOM positions), so it survives edits and also shows in the Common reader view of the same page. **My notes** (`/notes`) lists, filters, jumps to, and exports them as Markdown. Stored in the browser; synced to Supabase when signed in (last write wins; deletions sync).
- **Continue reading** (`static/hub-reading.js`): your position (section + scroll) is saved every minute while a notes page is visible (and when you leave it). Opening the hub home or a dashboard's front page asks "Continue reading?" (Continue / Not now). Signed-in users get the prompt on other devices too.
- **Supabase:** re-run `supabase/schema.sql` (it is safe to run again) to add the `highlights` and `reading_position` tables with row-level security. Without Supabase everything works from the browser's storage.

## Social layer: XP, levels, classes, leagues, titles, friends, activity
Needs the Supabase accounts setup above, plus one more SQL file: run `supabase/social.sql` (after `schema.sql`) in the SQL editor. It is safe to run again, and **re-run it whenever it changes** (it adds columns, tables and functions with `if not exists` / `create or replace`).
- **XP** is awarded by the *database* when a quiz is saved to your account (a trigger), never written by the browser: 2 XP per answered question + 3 more if correct; quizzes of 10+ new answers get +20 (≥80%) or +30 (perfect), capped at 300 per quiz; the first quiz each day adds +25 and +5 per streak day (max 7); quizzes finished faster than 1 s per answer earn nothing. **Each question pays XP once per local day** (table `xp_questions`): repeating it the same day is worth 0 and it pays again tomorrow (spaced repetition). Quiz history from before you made a profile is imported once.
  - *Question identity:* every saved row carries a question id (`slug:hash(stem)`). `hub-record.js` reads it from the page's question array (`QUESTIONS`, `Q`, `QUIZ.questions`, `P`) without touching the dashboards; a dashboard can also pass it explicitly as the 4th element of each row passed to `hubRecord`. Rows without an id get a synthetic key (subject, section, level, position), so older dashboards still earn XP.
- **Levels and tiers:** level *n* starts at 50·n·(n−1) XP (100 → L2, 300 → L3, 1,000 → L5, 4,500 → L10). Every 5 levels is a **tier** (8 tiers: Lv 1–5, 6–10, … 36+). From level 2 you pick a **class** (Warrior, Archer or Wizard; changeable any time in Profile or Settings). Each class names the tiers differently (e.g. Recruit › Fighter › Knight … / Scout › Hunter › Ranger … / Apprentice › Mage › Sorcerer …) and re-colours the site. The **Journey** tab draws the roadmap with an icon per tier and your current position. Icons are inline SVG in `static/hub-icons.js`.
- **Leagues:** three independent ladders, **daily, weekly and monthly**, each with six tiers (Bronze, Silver, Gold, Platinum, Diamond, Obsidian). When a period ends, your XP in it is compared with fixed cut-offs: at or above the promotion cut-off you go up a tier, below the demotion cut-off you go down, otherwise you stay (Bronze cannot be demoted, Obsidian cannot be promoted). Cut-offs live in `league_cut()` in `social.sql`: daily promote 60/100/150/220/320, demote below 30/60/100/150/220; weekly 300/500/800/1200/1800, demote 150/300/500/800/1200; monthly 1000/1800/3000/4500/6500, demote 500/1000/1800/3000/4500. Periods are settled lazily when you next open the site. Cut-offs are absolute (not rank-based) because friend groups are small. The Leagues tab also ranks you against your friends for the current period.
- **Chat:** a small chat window (bottom right; shown on hub pages and on the dashboards' front and notes pages, but hidden in the mixed quiz and in every dashboard quiz) for messaging **accepted friends**. Messages support a safe subset of Markdown (`**bold**`, `*italic*`, `` `code` ``, fenced code blocks, lists, quotes, `~~strike~~`, `https://` links; raw HTML is always escaped). Images and files (up to 10 MB; executables and scripts are refused) are stored in a **private** Supabase Storage bucket named `chat`; `social.sql` creates it and its policies (each person can upload only into their own folder, and a file is readable only by the two people in the conversation, via short-lived signed URLs). Messages live in the `messages` table, which browsers cannot read directly: only `social_send`, `social_inbox`, `social_thread`, `social_mark_read`, `social_unread` and `social_delete_msg` touch it, and each checks the friendship. At most 30 messages per minute and 2,000 characters per message. Unread messages show as a red badge on the bubble, on the Friends link and in the browser tab title. There is no realtime push: the open conversation refreshes every 4 s and the unread badge every 30 s. Unfriending closes the conversation; deleting your account deletes your messages. If the bucket could not be created automatically (SQL editor shows a NOTICE), create a private bucket called `chat` in Storage and re-run `social.sql`.
- **Colour theme switch:** Settings has "Colour theme follows my class". Turning it off restores the classic green look but keeps your class, tier emblem and card colours. It is stored on that device.
- **Titles** (accomplishments such as First Steps, Flawless, Week Warrior, Polymath, Gold Standard) are granted by the database (`grant_titles()`), shown on the Profile tab, and one can be worn on your card and in leaderboards. Names and descriptions are in `ACH` in `hub-social.js`; to add one, add its criterion to `grant_titles()` and an entry to `ACH`.
- **Profile card:** an SVG card (class colours, tier badge, level, XP, streak, lifetime totals: quizzes, questions, quiz time, accuracy; the icons of every earned title; your daily/weekly/monthly league tiers; invite link) that can be downloaded as a PNG, shared with the system share sheet, or copied as an invite link. **Hover cards:** hovering (or tapping on touch screens) a username in leagues, friends, search results or activity shows that person's card via `social_card()`. Friends see the full card; people found by exact username see only the basic card (class, level, title, titles, league tiers; no XP or quiz stats). There are five classes (Warrior, Archer, Wizard, Engineer, Striker). Each class has its own emblem for every one of the 8 tiers, and the frame grows from a ring to a winged, crowned burst.
- **Friends:** add by exact username or an invite link (`/social?add=<username>`); requests are accepted or declined; either side can remove. Strangers can only find you by exact username, and you can turn that off.
- **Activity feed:** level-ups, streaks and "finished a quiz". You choose what friends see: Basic (default, no subject or score), Full, or Nothing.
- **Privacy/security:** the social tables (profiles, friendships, XP events, activity, per-day question ledger, league state, titles) are locked (RLS on, no policies, rights revoked from the browser roles); the browser can only call the `social_*` functions, which check who is signed in and return only your own data and your accepted friends' name, avatar, level, XP and streak. Emails are never exposed. "Delete my social data" (Friends → Settings) removes it all.
- **Honest limits:** XP comes from attempts the browser reports, so a determined friend could fake them (the caps and the speed rule only limit the damage). Fine for friends; a public leaderboard would need server-side quiz grading. No chat yet.

## Hidden classes, card patterns and showcase

- **Engineer** and **Striker** are hidden classes. They only appear in the class picker once discovered through a secret quest, and discovering one grants a secret title. Quests (spoilers): Engineer = take quizzes in 4 different subjects on the same day; Striker = score 100% on 3 quizzes of 10+ new questions. Checks live in `grant_hidden()` in `supabase/social.sql`.
- **Card patterns**: pick a background pattern for your profile card (Profile > Card style). Five are free; Honeycomb, Chevrons, Scales, Stars, Circuit, Rays and Aurora unlock at tiers 2 to 8 (`pattern_min_tier()`).
- **Showcase**: choose up to 5 earned titles to show on the card (default: latest 5). Saved with `social_set_card`.
- The card no longer prints the site link. Use "Copy invite link" instead.
- The chat bubble now takes its colour from the class theme on every page and sits bottom-right on mobile.

## Chat v2 and card image fixes

- Composer: the attach and send buttons now sit inside the message field. Hover a message (or tap it on mobile) to see its time. Right-click (long-press on mobile) for React, Copy, Edit and Delete; the full emoji set is behind the + button. Edited messages say "edited". Needs the new `social_edit_msg` and `social_react` functions in `supabase/social.sql` (plus the `message_reactions` table).
- Share: on phones it opens the system share sheet (any app); on computers it copies the card image to the clipboard. Download saves a PNG.

## Daily chest, new titles, friend moments

- **Daily chest:** earn 150 XP in your local day to fill it, then open it once (home page or Profile tab). The reward is rolled in the database (`social_open_chest`): a chat colour, chat background, chest-only card pattern or chest-only title you do not own yet; rarity is common / rare / epic / legendary, and a longer streak nudges the odds up. If you have found everything you get 60 XP instead. Items live in `chest_items()` in `supabase/social.sql`; the matching art is in `static/hub-icons.js` (patterns, title icons) and `static/hub-social.js` / `hub-chat.css` (chat colours and backgrounds).
- **Chat style:** pick a message colour and a chat background from what you have found (Profile tab).
- **New titles:** Hundred Flames, Perfectionist, Five Thousand, Omnivore, Inner Circle, Night Owl, Early Bird, Marathon, Comeback, Time Well Spent, Treasure Hunter, Vault Keeper, Dragon's Hoard, Hype Squad, plus five chest-only titles. New titles are announced to friends (activity feed and chat); the SQL file ends with a quiet catch-up so nobody gets a flood on deploy.
- **Friend moments in chat:** level ups, new titles, streaks, big chest finds and league promotions of a friend appear in your chat with them, with one-tap Cheer and Nudge (`social_moments`, `social_cheer`). They arrive as small system messages and count as unread.

## Class characters

`static/hub-chars.js` draws each class as a front-facing character (`HubChars.svg(cls, tier, pose, {size, flip, skin})`), with poses `idle`, `attack`, `hit`, `win`, `lose`. Every tier adds gear (trims turn gold, capes, bigger weapons, an aura from tier 6). The character stands on the profile card (below the leagues) and in the Profile tab ("Your character": pose buttons and all eight tiers, future ones as silhouettes). It is the base for the duel screen; landscapes and character cosmetics (skin, outfit palettes) plug in through the `opts` argument later.

## Friend duels

Open **Duel** in the menu. The host picks questions with the same picker as the Mixed quiz (subjects, topics, levels, count 3–60), gets an invite link/code, and sets the arena in the lobby: landscape (meadow, desert, night forest, snowfield, volcano), time per question, total timer (default 5 min) and HP.

Rules: each question has a timer; the first player to answer **correctly** acts. Attack rounds deal 20 damage to the opponent, heal rounds restore 15 HP to you. 5% crit chance for both sides (double). A wrong answer locks you out of that question. The match ends on a knockout, when the total timer runs out (higher HP wins), or when questions run out. XP: 40 win, 25 draw, 15 loss (max 5 duels/day, none for forfeits).

Setup: re-run `supabase/social.sql` (new tables `duels`, `duel_questions`, `duel_events` and `duel_*` functions). Live updates use Supabase Realtime Broadcast on channel `duel:<id>`, with 1–2 s polling as a fallback, so nothing else needs enabling. Correct answers never reach the browser of the guest; the host's browser chooses the questions, so a host could in theory peek.

## Duel cosmetics, titles and class cosmetics

- **Duel rewards**: 14 duel titles (first duel, wins 1/5/10/25/50, win streaks, knockouts, untouched win, comeback from 20% HP, 10 crits, 25 heals) are granted automatically after every duel. New chest-only items: 5 chat colours, 5 chat backgrounds, 5 card patterns, 3 titles, all arena-themed.
- **Class cosmetics** (`static/hub-cos.js`, generated): 13 per class (head, back, chest, aura, weapon). A character wears up to 5, at most one per slot, only from its own class. Each one has a description and an unlock rule: reach a tier, earn a title, or find it in the daily chest. The Friends > Profile tab has a wardrobe grid (scrollable, filter by slot, Preview for locked items).
- Cosmetics show on the profile card, profile character and duel fighters.
- **To change or add cosmetics** edit `tools/gen_cosmetics.py` and run `python3 tools/gen_cosmetics.py`: it rewrites `static/hub-cos.js` and the catalogue block in `supabase/social.sql` (between `COSMETICS-BEGIN` and `COSMETICS-END`). Re-run `social.sql` afterwards.

## Silver chest, more cosmetics

- **Silver chest**: a second daily chest that opens at 450 XP earned today (the normal one stays at 150). Both can be opened every day. The silver chest never gives common items: about 12% legendary, 30% epic, the rest rare. If you have found everything it pays 180 XP. `social_open_chest(p_tier)` takes `'daily'` or `'silver'`; `chest_log` now has a `tier` column (the SQL migrates the primary key).
- **Cosmetics**: 23 per class (115 total), including common/rare/epic/legendary heads, backs, chests, auras and weapons. Poses (attack, hit, victory, defeat) now show equipped cosmetics and the previewed one.

## Consumables, three daily chests, XP log

- **Three daily chests**: the daily chest can be opened up to 3 times a day, at 150 / 300 / 450 XP earned that day. The silver chest stays separate (450 XP, never gives consumables).
- **Consumables** drop only from daily chests (about 1 in 3): streak freeze (common), double freeze (rare), XP ×2 for 30 / 90 min (common / rare), Lucky Charm (rare, next daily chest is one rarity better), XP ×3 for 1 h (epic) and 3 h (legendary).
- Streak freezes are used automatically when you miss days (one per missed day). Boosters are started from **Friends → Profile → Items**; the multiplier applies to all XP from attempts made while it runs. A different booster can't start while one runs; the same kind adds time.
- **XP log** (Friends → XP log): every XP award newest first, grouped by day, with a breakdown (answers, accuracy bonus, first-quiz bonus, booster, freeze). Rows from before this update show only answer counts. SQL: `social_use_item`, `social_xp_log`; `award_xp` stores a `meta` breakdown.
- Re-run `supabase/social.sql` after updating.

## Uncapped chests, quests, global boards, breakthrough, weekend XP

- **Daily chests have no limit.** The first needs 150 XP earned today, each next one costs 50 XP more (so 150, 350, 600, 900 … cumulative). **Silver chests**: up to 3 a day, 450 XP then +50 each (450, 950, 1500).
- **Daily quests**: four a day (picked per user and day from a pool of twelve: answers, mixed / subject / weak-topic quizzes, 80% score, duels, messaging, share invite, open a weak topic's notes). Claim each for XP, plus a +60 XP bonus for all four. Quizzes, duels and messages are counted by the server; "share invite" and "open weak topic notes" are reported by the page (`social_quest_event`), so they are honour-system.
- **Global ranking**: Leagues tab, either everyone in your league tier or everyone. Shown only for people with "find me by username" on and "Show me on global boards" on (Settings). The top ten get their rank pinned on the league badge (league page, profile and the share card).
- **League thresholds** were raised (day 80/200/400/700/1100, week 400/1000/2200/4200/7000, month 1500/4000/9000/17000/29000 to promote).
- **League breakthrough**: with 2× the promotion XP for the period you can cash it in and move up immediately. That XP is spent (you start the new tier at 0 for the period, off the boards until you earn more) and the period is safe from demotion.
- **Weekend double XP**: Saturday and Sunday (user's local day) pay ×2 on quiz XP; it does not stack with boosters (the larger multiplier wins). Switch via `is_bonus_day()` in `social.sql`.
- Cosmetic cards now always show the unlock condition, with a tick once unlocked.
- Re-run `supabase/social.sql` after updating.

## Reading XP, review log, more quests, check-in bonus

- **Active reading time** (`static/hub-reading.js`, on every notes page and the Common reader): time counts only while the tab is visible and focused, you touched the page in the last 90 s, and you scrolled (or used the arrow / page keys) in the last 3 minutes. Signed-in users earn **1 XP per active minute (no daily limit)**; a small "📖 n min read today" chip appears after each save. The server (`social_read_ping`) caps every report by the real time since the previous one, so it cannot be inflated by sending big numbers. Reading XP does not get weekend or booster multipliers.
- **Review log** (`/review`, nav "Review"): every question you miss or skip is saved with the options, the answer you picked and the right one (single-subject quizzes read the page's `QUESTIONS` / `answers`, the mixed quiz saves them itself). Filter by subject, age (over a week / month / 3 months), missed vs skipped, search text, and hide the answers to self-test. Quizzes taken before this update only have scores, so they are not listed. Quizzes on dashboards that do not expose `QUESTIONS` (for example BAMAT207's own page) log scores only.
- **Daily quests** moved to the home page and are now five a day from a pool of 19, including duels (play 1 or 3, win 1 or 2), weak-topic quests (get 8 answers right in a weak topic, practise 3 weak topics; "weak" = a section under 70% over at least 5 earlier answers), a perfect score, and reading 10 or 25 minutes. Clearing the board pays **150 XP**.
- **Check-in bonus**: 50 XP you claim yourself, once every 5 hours (home page, above the quests).
- **Chest log** on Friends → XP log → Chests; the one-liners under the chests are gone. XP log also lists reading, check-in bonuses and quest rewards; the Activity tab no longer shows XP.
- **Mixed quiz and BAJAP101**: `banks.py` had no loader for BAJAP101 (its bank is `questions.json` with modules/topics, not `quiz_bank.json`), so it was skipped. Added `_jap()`; sections are labelled `M1 · topic` like the dashboard's own result screen. A missing or unreadable bank file now skips that subject instead of failing the whole hub.
- Re-run `supabase/social.sql` after updating.

## Stable question ids, mastery and Insights (branch `feat/stable-ids-mastery-insights`)

- **Stable ids**: `id = "<subject>:" + base36(cyrb53(norm(stem) + "|" + sorted(norm(options))))` (`static/hub-qid.js`, `banks.qid()`). Options order, case and punctuation do not change it, and non-ASCII text (Japanese) is hashed properly. The old id (hash of the ASCII letters of the stem only) gave 38 BAJAP101/PHY questions an id shared with another question. `python tools/check_qids.py` checks that Python and JavaScript agree for the whole bank (3193 questions, 0 mismatches, 0 duplicates) and `/api/bank` now carries `id`. Attempts saved earlier keep their old ids; Insights maps them to the new ones when the old id is unambiguous. XP once-per-question-per-day restarts once after this change.
- **Mastery** (`static/hub-mastery.js`): every saved attempt, oldest first, updates a per-question memory model (half-life grows x2.2 on a correct answer, drops to 35% on a miss; mastery now = 100 x recall x accuracy). Computed in the browser from the full cloud history (`HubAuth.allAttempts()`, since the local store keeps only the last 400 attempts), so nothing new is needed in the database.
- **Insights** (`/insights`): syllabus mastery (unseen questions count as 0), a stacked bar per subject and a topic grid, "fading from memory", "hardest for you" (each with "Practise these", which runs a mixed quiz on exactly those questions), weekly volume and accuracy, best time of day, accuracy by question level.
- The Review log now also reads the whole cloud history.
## Quick match (branch `feat/matchmaking`)

`/duel` has a **Quick match** card: tick subjects, press *Find a match*. Your browser draws 20 questions and joins `duel_queue` (the end of `supabase/social.sql`, RPCs `duel_mm_join / duel_mm_status / duel_mm_leave`). The page polls every 2 s; two searchers are paired when their levels differ by at most 4 + one per 4 s of waiting, so waiting always ends eventually. The player who waited longer is host and their pool gives 12 questions; the duel starts at once (4 s countdown, default arena) and uses the normal arena, XP and forfeit rules. Entries whose tab stopped polling (15 s) are never paired. The queue table is not readable by clients.
## Group chat (branch `feat/group-chat`)

The chat widget lists groups together with friends ("＋ New group" at the top). Up to 20 members; only your own friends can be added (members need not be friends with each other). Group threads show the sender's name above each bubble, system lines ("X created the group", joined, left, renamed), reactions, edit, delete, attachments (every member can open a file shared in the group, via `chat_can_read`) and Markdown, like direct chats. Unread counts are per member (`last_read`) and included in the badge. ⓘ in the header opens members / add friends / rename / leave; the owner can remove members and ownership passes to the longest-standing member when the owner leaves. An empty group is deleted. SQL: end of `supabase/social.sql` (tables are not readable by clients, only `group_*` RPCs).

## Duel arena: landscape phones, full screen, full cards (branch `feat/duel-landscape`)

- **Phones in landscape** automatically switch to the *arena* layout: a full-viewport battle where the two fighters stand at the sides with compact player cards above them, and the question and answers sit in the middle between them. Everything is sized in `vh`/`clamp()`, so it scales down with the screen height (a 360 px high phone fits question, four answers and both HP bars).
- **Desktop** gets the same arena with the **Full screen** button (uses the browser Fullscreen API where available; Esc or "Exit" returns). Outside full screen, on screens at least 1180 px wide, both duellers' **full profile cards** (the same card as the hover card: class, tier, level and XP bar, stats, leagues, titles) are shown at the sides with a live HP bar under each; narrower screens keep the compact cards.
- Switching layout mid-duel keeps the battle state (HP, question, timers). Portrait phones keep the stacked layout.

## Polish wave 2 (branch `feat/polish-wave2`)
Re-run `supabase/social.sql` (idempotent). It adds `streak_sync`, the Mythic league constraint, `profiles.card_stats`, the new duel columns/functions and drops the old 3-argument `duel_answer`.

- **Day streak** is now rebuilt server-side by `streak_sync(user)` from real active days (quiz answers, duels, 60 s+ of reading); freeze-covered days bridge the run without adding to it. A one-off catch-up at the end of social.sql repairs existing accounts. Home and Progress show the larger of the server and local streak.
- **Mythic league**: a 7th tier above Obsidian (cuts extended for day/week/month; new `mythic` title).
- **Announcements** (`static/hub-celebrate.js`): tier-ups, league promotions and new titles pop up with the gear, patterns and titles they unlock. The first visit in a browser only stores a baseline, so nothing is announced retroactively.
- **Card stats**: Friends → Profile → "Stats on your card" lets you pick up to 8 of 25 stats (duel win rate, duels played/won, unique questions, longest reading, perfect quizzes, …).
- **Weekend banner**: home page shows the Double XP card with a live countdown (to the end of the event on weekends, to the start on weekdays).
- **Duel netcode**: both clients build the arena, send `duel_ready`, then a 3-2-1-FIGHT countdown starts on the server clock. Each client times its own reaction and sends `p_ms`; the server clamps it against its own measurement, waits a short grace (≤ 3 s, scaled by RTT difference) for the other player, then the lower reaction time wins. Heartbeat `duel_ping` every 3 s; 15 s of silence shows a disconnect overlay, a claim-win button appears after 30 s, and a player gone 60 s is auto-forfeited.
- **Duel visuals**: five richer animated arenas, characters with tier-specific gear (wings, horns, halos, jetpacks, antlers, crowns…), tap/click a compact player card in the arena layout to expand the full profile card.
- **Mobile selection**: on touch devices the highlight bar docks at the bottom (or top if the selection is low), clear of Android's own copy menu.

## Polish wave 3 (branch `feat/polish-wave3`)
Re-run `supabase/social.sql` (adds `page_reads`, `social_page_reads`, new `social_read_ping` signature, 7 quests with a 28-quest pool, Mythic cut-offs/titles/rewards, quick-match pairing columns and `duel_mm_vote`; drops the old `social_read_ping(int,text)` and `duel_mm_join(jsonb)`).

- **New dashboards are picked up automatically.** `banks.py` now detects each dashboard's quiz-bank layout (`_auto`), so a new subject in `subjects.py` appears in the Mixed quiz and Insights with no loader. If a bank cannot be read, `/api/bank` returns `skipped: {slug: reason}`.
- **Mythic is a hidden league.** The ladder shows a "???" slot until you reach it. Cut-offs are far higher (promote from Obsidian: 3 200 / 20 000 / 80 000 XP for day / week / month). New crystal-with-wings badge, titles (Mythic Sprinter / Contender / Eternal, Triple Crown, Crystal Sovereign), plus a Crystal card pattern, Mythic crystal chat background and Mythic chat colour.
- **Mobile highlight bar**: acts on `pointerup`, keeps the captured selection, and ignores the selection collapsing while you tap (Android's toolbar no longer eats the tap).
- **Reading filter in the quiz**: `page_reads` stores per-notes-page active seconds and scroll depth; a page counts as finished at 2+ active minutes and 80% scroll. Topics become Read / Started / Not read yet / Not studied yet (unread and under 60% over 8+ answers) / Scores well, notes unread (75%+). Chips select each group, rows carry badges, and suggestion cards link to the notes.
- **Daily quests**: 7 a day from 28 types in families (at most one per family), +200 XP for clearing the board.
- **Chat**: the chat button, header and outlines follow your chat colour (Friends → Settings → Chat window colours to switch back to the class colour). Three or more friend moments in a row collapse into one scrollable frame with Cheer all / Nudge all.
- **Quick match** now pairs first: both players see both formats (subjects, topics, levels, count) and have 5 s to pick one. Same pick starts the duel, otherwise both go back to searching (and skip each other).

## Character animation
`HubChars.svg` now groups each character into animated layers (`.ca-up` body, `.ca-hd` head, `.ca-fa` weapon arm, `.ca-back` cape/wings, `.ca-face` eyes, `.ca-aura`, `.ca-spark`) driven by CSS keyframes (injected once by hub-chars.js). Idle runs several out-of-phase loops (breathing, head look-around, weapon sway, weight shift, blinking) so it never repeats visibly, each fighter with its own offset. Attack has wind-up / strike / impact / recover frames with class-specific arms (swing, shoot, cast, punch); hit recoils and squeezes the eyes shut; win hops twice with the weapon pumped; lose slumps and wobbles. Sizes under 140 px stay still (pass `anim: true/false` to override); `prefers-reduced-motion` turns it all off.

## Polish wave 4

- **Animated cosmetics** (`static/hub-cosfx.js`, loaded after `hub-cos.js`): wings flap, capes/banners sway, familiars hover, flames flicker, aura particles rise/fall/twinkle, lightning flashes, glints on blades; effect intensity rises during attacks; epic/legendary items get rarity sparkles. Only on animated characters (size ≥140 or `anim:true`); respects reduced motion. Add an entry to `MOTION` / `FX` to animate a new cosmetic.
- **Quick match lives in the duel lobby**: create a lobby, press *Find a stranger* (uses the lobby's questions; the invite link keeps working; a friend joining or *Stop searching* ends the search). Pairing shows both formats with a **10 s** vote; **Skip opponent** (`duel_mm_skip`) drops the pairing at once. RPCs: `duel_mm_join_lobby(uuid)`, `duel_mm_skip()`.
- **Play again**: result screen button → `duel_rematch(uuid)` creates a fresh lobby with the same settings/questions; the other player sees "wants to play again" and joins.
- **Mythic stays hidden**: the Obsidian row shows `▲ ???` as its promotion cut, there is no Mythic row, and the Crystal pattern / Mythic chat colour / background are not listed until the `mythic` title is earned.

### Cosmetic animation, round 2
- Fixed the chest/head "zooming": item-level motions now use `cm-*` classes (rotate/translate/opacity only, never scale from a wrong origin); particles use `cz-*`.
- `static/hub-cosfx2.js` holds hand-built recipes for every **epic** (1–3 effects) and **legendary** (3–6 layers: ambient loop, slow cycle, rare event every 6–12 s, plus attack/win reactions). Add a function to `HubCos.R[cosmeticId]` returning `{back, front, replace, mot}`.

### Critical-hit cutscenes
`static/hub-cutscene.js` (`HubCut.play`) plays a ~4.2 s letterboxed scene whenever a duel event is a crit: 5 class-specific **strike** scenes (warrior Cleaving Slash, archer Skyfall Volley, wizard Meteor Fall, engineer Overclocked Railgun, striker Hundred-Fist Barrage) and 5 **heal** scenes (Rallying Cry, Forest's Blessing, Radiant Mending, Nanite Swarm, Still Water Rising Qi). It is a non-blocking overlay (answering still works), skipped for reduced motion, for replayed history after a reconnect, and when switched off in the lobby (`hub.cuts` in localStorage). Add a scene by adding a builder to `ATK`/`HEAL`.

## Polish wave 5
- Equipped cosmetics are remembered per class (`profiles.cos_by_cls`); switching class restores that class's outfit.
- Wardrobe → **Loadouts**: 5 nameable outfit slots per class (`social_save_loadout`).
- **Arena ticket** (rare consumable): +10 XP-earning duels for the day; duel result screen shows how many XP duels are left.
- Quick-match proposals show a scrollable subject → module → topic tree for both sides; pairing window is 20 s.
- Subjects carry an optional `sem` in `subjects.py` (default 1); subjects, home, mixed quiz, progress and insights show "Semester N" separators.
- Reading-progress bars (`hub-readprog.js`) on home, subjects and progress.
- New subjects bahum110 and bahum101 (sem 2). A subject appears in mixed quiz/insights once its quiz bank has questions.

## Share card GIF, mobile share fallback, cosmetics set 2
- Profile card: **Download GIF** (`static/hub-gif.js`) steps the live card's CSS animations, bakes each frame to SVG and encodes a looping GIF in the browser (no server). On phones Share/Download use the system share sheet, else a full-screen press-and-hold viewer.
- Cosmetics set 2 (`tools/cos_set2.py`, 5 pieces per class: Frostguard, Duskstalker, Void Sorcerer, Steamwright, Neon Fighter), animated via `static/hub-cosfx2.js`. Regenerate with `python3 tools/gen_cosmetics.py`; re-run `supabase/social.sql`.

## Cosmetics set 3
`tools/cos_set3.py`: Crimson Samurai, Verdant Druid, Alchemist, Clockwork, Sunfist Monk (5 pieces per class, animated in `hub-cosfx2.js`). Regenerate with `python3 tools/gen_cosmetics.py`, re-run `supabase/social.sql`.

## Animated chat colours, chat backgrounds, card backgrounds
- 13 animated chat colours (`THEMES[...][3]` = `flow` or `shine`), 13 animated chat backgrounds (generated CSS: `python3 tools/gen_anim.py` → `static/hub-anim.css`), 13 animated card backgrounds (`static/hub-animpat.js`, CSS-animated SVG, captured by the GIF export). All are chest finds; re-run `supabase/social.sql`. Wardrobe marks them with ✨.

## Loose cosmetics
`tools/cos_set4.py`: 8 standalone cosmetics per class (4 common, 3 rare, 1 epic), no set. Regenerate with `python3 tools/gen_cosmetics.py`; re-run `supabase/social.sql`.

## Polish wave 6
- Boosters: live timer per active booster in Items (using another adds time), floating "XP ×N active" popup on home, `boost` returned by `social_me`; boosters cannot be used on weekends (`weekend_boost`), weekend double XP stays.
- bachy105, bacse103, bacse104, bajap101, bamat207 are semester 2 (`sem` in subjects.py).
- Wardrobe card patterns show their rarity. Chat: emoji picker button; click images / text / markdown / PDF attachments to open a near full-screen preview.
- Obsidian and Mythic league badges are animated (also in the card GIF).
- An equipped weapon cosmetic replaces the class weapon (no more two bows). Longer, smoother duel attack/hit/win animations.
- Card GIF is layered: still background, low-res pattern layer, still foreground, full-quality character/league layer, composited per frame with a shared palette and dithering.

## Polish wave 7
- Dashboards now load `hub-anim.css` and `hub-animpat.js`, so animated chat colours/backgrounds work inside subject dashboards.
- Leagues: last 3 results per ladder (`league_history`), and the **League freeze** item (`lfreeze`): allocate it to the daily/weekly/monthly ladder; the next demotion there is cancelled automatically.
- Daily/silver chests have an **i** button: rarity odds, plus a consumables grid for the daily chest.
- Duel history (scrollable) on the /duel page; `social_duel_history`.
- Chat presence: online dot, "last seen", online count for groups; `social_ping`, opt-out under Settings (`show_online`).
- Profile pictures: class-character poses/views and generated icons (`pfp:` avatars), or back to the Google photo; `social_set_avatar`.
Re-run `supabase/social.sql`.

## Polish wave 8
- Friend codes (`social_friend_codes`, `social_redeem_code`, table `friend_links`): entering a code makes you friends; the giver earns 10% of your XP for 7 days. 3 live links per giver, the rest queue. Share link: `/?code=XXXX`.
- Welcome bonus for new accounts: 200 XP and a 30 min double-XP booster (not on weekends). Classes now unlock at level 3.
- New arenas: Sunset Ruins (tier 1), Cloud Citadel (tier 3), Dojo (5 duels), Colosseum (25), Neon Circuit (50), Cosmos (100); `arena_req()` / `arena_ok()`.
- Critical attack / heal style cosmetics (slots `catk`, `cheal`, `static/hub-critfx.js`), wardrobe has a Play button.
- Profile pictures use your equipped cosmetics (kept in sync by `pfp_sync`).
- League breakthrough fix (class clash with the booster timer), empty history placeholders, quieter chest "i", GIF export now includes static card patterns.
- Guided tour (`static/hub-tour.js`) after first sign-in; replay from Friends → Settings.
- Rematch draws new questions from the same topics (`duel_topics`, `duel_rematch(uuid, jsonb)`).
Re-run `supabase/social.sql`.

## Polish wave 9
- Code blocks in questions: `static/hub-rich.js` renders fenced/indented code and `inline code` in quiz, duel and review text; `hub-dashrich.js` does the same inside subject dashboards (e.g. bacse104).
- Message notifications: permission banner in the chat list and a toggle in Socials → Settings; `/sw.js` service worker. Works while a tab is open (true background push would need a push server).
- Keep-alive: `/healthz` plus `.github/workflows/keepalive.yml` (every 10 min, 07:00–17:00 IST). Set the repo variable `SITE_URL` to your Render URL.
- Top bar: Dashboards (Subjects, Mixed quiz, My notes), Analysis (Progress, Review, Insights), Socials, Duel, Account. Home and the Level chip are gone; the logo goes home.
- Tour updated (15 steps).

## Polish wave 10
- Boosters: epic x3 = 15 min, legendary x3 = 45 min, rare x2 = 45 min (item keys unchanged). Weekends pay +50% XP, added on top of any booster (x2 -> x2.5, x3 -> x3.5); boosters can be used on weekends. Welcome boost is given on any day.
- Reading pays 3 XP per 2 active minutes. A quiz must take at least 4 s per question to earn XP.
- Two new character tiers (9 = Lv 41, 10 = Lv 46) for every class with new names and badges; tier clamps raised from 7 to 9 in SQL and JS. `social_me` now returns `cos_by_cls`.
- New titles: Obsidian Sprinter / Contender / Eternal (daily / weekly / monthly). Mythic Sprinter / Contender / Eternal already existed.
- Compact top bar on phones.

## Polish wave 11
- Phones in portrait lay pages out ~12% wider (viewport script in `base.html`), so every hub page renders smaller.
- Tiers 9 and 10 (Lv 41 / 46): dedicated badge frames and per-class emblems, dedicated per-class outfits and effects (`EXT` in `hub-chars.js`).
- 30 new cosmetics (`tools/cos_set5.py`, tier:8 and tier:9), two new arenas (Celestial Citadel at tier 8, Throne of Legends at tier 9), titles Transcendent (Lv 41) and Mythborn (Lv 46).

## Polish wave 13
- Epic/legendary chat colours are layered (`@property` custom properties, independent clocks); legendary has several simultaneous animations.
- Epic/legendary crit styles rewritten as long multi-layer scenes.
- Crit-style catalog rows now come from `tools/gen_cosmetics.py` (fixes locked/missing crit attack/heal). Re-run `supabase/social.sql`.
- Arenas are alive: animated colosseum crowd, flags, torches, citadel/throne light rays, rings, embers, plus motion for ruins, sky, dojo, neon, cosmos (`ar()` in `hub-duel.js`, `.dl-*` in `duel.css`).

## Polish wave 14
- Head cosmetics with flutter/sway (headband, plumes, feathers, scarves) pivot at their own base instead of a far-away origin, so they no longer swing sideways on the head.
- Idle pose: removed the whole-body slide, softer head/arm drift.
- Duel fighters (both sides) pre-render all five poses once and just toggle visibility: no re-parse lag, idle never restarts mid-fight.
- Epic animated card patterns have extra layers; legendary ones run 5–6 simultaneous layers (`wrap()` in `hub-animpat.js`).

## Polish wave 15
- Fixed duel host fighter stretching: the arena CSS classes collided with the existing `dl-fl` / `dl-float`; all arena loop classes are now `da-*`.
- Character preview gets Crit attack / Crit heal buttons (uses the equipped crit style, else the default).
- Epic/legendary chat backgrounds (starfield, deep sea, confetti, fireflies, sunset waves, aurora curtain, code rain, synthwave, embers) are rebuilt as 7–12 independent layers (`RBG` / `rbg_css()` in `tools/gen_anim.py`, `@property` per layer).
- Legendary static card patterns (galaxy, crowns) redrawn with many more layers.

## Polish wave 16
- `static/hub-wfx.js`: unique attack scene for every epic (10, ~1.4 s) and legendary (20, 2.6 s, many simultaneous layers) weapon. Plays on normal (non-crit) strikes in duels, replacing the default shot; legendary strikes get a 3 s slot. "Weapon attack" preview button on the character page.

## Polish wave 17 — spaced repetition, read-then-check, lecture log
- **SRS XP**: `qmem` tracks per-question stability; XP per answer is weighted by how due the question is (fresh/due full, recently repeated low). Wrong answers return sooner (more so on read/mastered topics), correct ones only slowly offset, consistent correct answers push the next review far out. Mastery (`hub-mastery.js`) mirrors the rules.
- **Context boosts**: rows carry ctx 0/1/2 (normal / notes read / topic mastered) for ×1/1.25/1.5 XP weight.
- **Active reading** now 3 XP per minute.
- **Read-check** (`hub-readcheck.js`): after finishing a notes page, offers 5 questions with 1–5 confidence; wrong is fine.
- **Confidence** (1–5) in mixed quiz, read-check and Review (filter incl. "sure but wrong"); never affects score/mastery.
- **Lecture log** (`/lectures`): post-class entries, taught-but-unread tags, 5-question lecture check (`mode:'lecture'`).
- **Quests** harder; new: pages2, rcheck, due15/30, lecturecheck.

## Polish wave 18 — crit override + 7-day reward streak
- Crit strike/heal cutscenes now replace the normal attack (no orbs/arrows/weapon scene underneath); numbers and HP land at the cutscene's hit moment; slots lengthened so cutscenes no longer overlap.
- 7-day reward streak (`social_reward_state/claim`, table `reward_streak`): claim once a day after earning 25 XP (`reward_streak_need()`); XP 40/60/80/100/120/150/250; day 3 silver chest, day 7 gold chest (epic or better, ~30% legendary); missing a day restarts.

## Polish wave 19 — chat colours, friend code, mythic equip, league animations
- Other players' chat bubbles use their own chat colour (+animation); thread RPCs return the sender's `th`.
- Friend code rotates every Monday (`friend_code_wk`, `code_week()`); old codes stop working, existing links stay.
- Mythic chat colour/background equip: removed the chest-pool check in `social_set_chat` (ownership is the gate); label reads "Earn the Mythic title".
- League badge CSS (`lg-*`) was wiped when `gen_anim.py` regenerated `hub-anim.css`; restored and moved into the generator.

## Polish wave 20
- Read-check is per section: each notes heading (`#sN`) is tracked (20 s active time + scrolled past its end); one prompt per section per day; questions come from that section, topped up from neighbours. `read_weak` quest counts a read-check with 3+ answers touching a weak topic.
- Quest "Go" button (`HubSocial.questGo`): opens a random friend/group chat, random weak/unread notes section (with `#anchor`), a quiz of 3 never-quizzed topics, due questions, a subject quiz, duel page, etc. Mixed quiz accepts `?count=`, `?start=1`, `?qf=`.
- Mixed-quiz question filters (`#qfs`): never answered, due, missed, weak, fading, marked for review, unsure, sure-but-wrong.
- Reward streak v2: "+N XP", per-cycle shuffled item rewards on days 1/2/4/5/6 (2 streak freezes, 2 league freezes, 45 min x2), silver day 3, gold day 7; home page shows the gold chest (opens only on day 7, with "i" pool) and a free silver chest on day 3 (outside the 3/day limit).
- Friend-code queue holds up to 5 waiting friends (`code_full`).
- Right-click / long-press a friend's name in chat shows their card.
