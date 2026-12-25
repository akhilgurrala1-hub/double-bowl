# Design: sponsor-matched giving with a proof-of-lift receipt (working name: Double Bowl)
Decided by Claude Dec 25 2026 without asking, because the user asked not to be consulted.
## What it does
A pet brand or vet clinic funds a small match pool. Visitors see a waiting animal and give a small amount; the pool doubles it 1:1 until it runs out.
A few visitors, picked at random, see the same page without the match. That comparison tells the sponsor how much EXTRA giving its money caused.
## Why this one
- Who pays is clear: sponsors (marketing money, new to rescue) plus small donors.
- PetFinder has no published giving data. This product creates it, safely, from day one.
- Evidence is real: 50,083 donors in a randomized test (Karlan & List, CC BY 4.0). Match raised response 1.79% -> 2.20%. 2:1 and 3:1 did not beat 1:1, so the match is capped at 1:1.
- Near-zero cost: static site, small models running in the browser.
## Models (each must earn its place)
1. Wait model: which animals are likely to wait longest -> who gets match money first (PetFinder adoption data; baseline = age rule).
2. Lift estimate: Bayesian, starting from the Karlan-List result, updated by the live holdout; reports an interval, never a single boast. Validate by replaying the real experiment and by simulation (coverage, false alarms, holdout size).
3. Abuse check: caps + shared-device hold, tested on synthetic attacks. The 'loyal givers only' rule was tested and dropped (held 52% of honest rescuers).
4. Match money goes to a vet clinic's bill, never cash. The host says many rescuers owe clinics, and it removes the reason to cheat.
## Rejected, with evidence
- Donor-level targeting of the match: FAILED the pre-written test (gap +0.0048 [-0.0004, 0.0099]; trees +0.0019 [-0.0032, 0.0070]; dollars wrong direction).
- AI sad stories: Faunalytics found no difference between story, statistics and no text.
- Bigger match ratios: no gain.
- Sponsor a long-waiting animal alone, care logs, games, round-up: rivals already posted these.
## Honest limits to print
Mail, US, 2005, political nonprofit, past donors: not Malaysia, web, pets. Dollar effect +$0.15 per letter has an interval touching zero [-0.003, 0.311]. That is why the holdout is built in.
