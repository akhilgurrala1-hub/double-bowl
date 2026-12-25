# Test plan, written before opening the donor data (Dec 25 2026)
Data: Karlan & List 2007, 50,083 past donors, randomized match offer, CC BY 4.0 (doi.org/10.3886/E113224V1).
0. The copy must reproduce the paper: response 1.8% control v 2.2% match; no gain from 2:1 or 3:1 over 1:1.
1. Average effect of a match on response and on dollars given per letter (95% interval).
2. Do bigger ratios beat 1:1? If not, the product caps the match at 1:1.
3. Targeting: can a model rank donors by EXTRA giving caused by the match? 5-fold cross-fitted, repeated over 20 splits.
   Baselines: offer to random donors; offer to likeliest givers (response model); offer to recent/frequent givers.
   PASS = the top half by predicted uplift has a larger measured effect than the bottom half, with the 95% interval above 0.
   If it FAILS: say so, and do not sell the product on donor-level targeting.
4. Can a model predict who gives (response) better than recency alone? Metric: AUC, dollars in top 20%.

# Wait model plan, written before seeing the outcome column (Dec 25 2026)
Data: PetFinder.my adoption table. AdoptionSpeed 4 = not adopted within 100 days ("long wait").
Question: which listings should get match money first?
- Outcome: long wait (4) v the rest. Listing-time facts only; no photo model at first.
- Split BY RESCUER (GroupKFold, 5 folds): the same rescuer never sits in both training and test.
- Baselines: (a) random, (b) older animals first, (c) logistic regression on age, type, fee, photos.
- Metrics: AUC; precision among the top 20% ranked; calibration by decile; the same by dog/cat.
- PASS = beats the age rule on top-20% precision with a rescuer-bootstrap 95% interval above 0.
- If trees do not clearly beat logistic, ship the logistic (smaller, explainable).
- Never use rescuer identity as an input: it would reward or punish people, not animals.

# Lift receipt plan, written before running it (Dec 25 2026)
Receipt says: "your match caused about X% more gifts (range A to B)". Risk: it boasts when nothing happened.
Method: random holdout sees no match. Log ratio of response rates, normal approximation, combined with a prior.
Priors compared: none; Karlan-List as is (log 1.233, its own SE); Karlan-List widened (centre halved, SD 0.25) because it is US mail, not Malaysian web.
Checks:
1. Simulate true lifts of 0, +10%, +23%, +50% at 2% base giving, 5k / 20k / 100k visitors, 20% holdout: does the 90% range contain the truth about 90% of the time?
2. False boast rate at zero lift (range wholly above 0): month-end look v peeking every week. Target: 10% or less.
3. Replay the real 50,083-letter experiment in random order at 20% holdout.
4. Visitors needed before one sponsor alone can be measured. If too many, pool sponsors and say so.

# Abuse plan, written before running it (Dec 25 2026). ALL TRAFFIC HERE IS SYNTHETIC: no real fraud data exists for this product.
Threat: a rescuer (or friends) donates to their own animal to pull match money out. Real cost to a cheat: card fee only, since their own gift comes back.
Rules, simple enough to explain to a shelter:
 R1 match at most RM20 per giver per month; R2 match at most RM150 per animal per month; R3 at most RM300 per rescuer per month;
 R4 match money is held until month end; R5 hold for a human look when half or more of a rescuer's matched money comes from givers who gave ONLY to that rescuer, with 5+ such givers, or 3+ givers share a device.
Attacks: A one person, one card; B 10 cards on one device; C 15 real friends on their own devices; D slow version of C across 3 months.
Honest traffic: 400 rescuers, gifts log-normal around RM20, loyal friends-and-family givers included on purpose (they look like attack C).
Report: match money lost with no rules / caps only / caps + hold; share of honest rescuers wrongly held. PASS = losses cut 80%+ with under 5% of honest rescuers held. Print what still gets through.
RESULT (Dec 25): R5's "one-rescuer givers" rule FAILED: it holds 52% of honest rescuers (8.6% at 10+ givers). Dropped, not tuned. Kept: caps + shared-device hold.
DESIGN CHANGE made after seeing this: match money is credited to a vet clinic's bill, never paid as cash, so friends giving in turn (attack C) cannot cash out. This is a product safeguard, not something the simulation proves.

# Third group plan, written before running it (Dec 25 2026)
Why: Huck, Rasul & Shephard concluded that naming a donor beats matching. A sponsor must be able to find that out here.
Split at random: 60% see a match, 20% see the sponsor named without a match, 20% see neither. To keep the "named" message true, 20% of the fund is paid to bills outright.
Compare match v neither (prior as before) and match v named (prior centred on NO difference, SD 0.25, because the two studies disagree).
Advice: "match works" only if its 90% range v neither is above 0. "Match beats naming" only if that range is above 0. "Name, don't match" only if that range is below 0. Otherwise "can't tell".
PASS: each wrong firm statement appears in 10% of months or fewer, at 20k, 100k and 200k visitors.
RESULT (Dec 25): first version: each wrong statement was at 5% or less (passes as written), but any wrong statement together reached 10.7% when nothing worked. Cause: "name, don't match" could be advised although naming itself did nothing. CHANGED AFTER SEEING THIS: that advice now also needs naming to beat no sponsor. The check in core.test.mjs counts any wrong statement, which is stricter than planned.
Each wrong statement stays at or under 10% as planned; any wrong statement together reaches about 10% when match and naming are equally good, which follows from a 90% range with two sides. Quote 'about 11 in 100 months at worst'.
