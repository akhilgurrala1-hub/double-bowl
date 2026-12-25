# Double Bowl
Small gifts to the shelter pets likely to wait longest, doubled by a sponsor, with an honest report of what the sponsor's money caused. Built for the PetFinder.my "AI Fur Good" hackathon.

It is a static site: three pages, no server, no accounts. Both models run in the visitor's browser. Payments, clinics, bills and the sponsor are simulated.

| Folder | What it holds |
|---|---|
| `app/` | The site. `core.js` has the rules and the report maths, `model.js` the wait model |
| `research/` | The tests behind it, with plans written before the results (`PLAN.md`) |
| `video/` | Scripts that film the app and draw the cover |
| `notebook.ipynb` | Everything above in one run |

**Run it:** `cd app && python3 -m http.server 8000`, then open `http://localhost:8000`.
**Test it:** `node app/core.test.mjs`. `node app/model.test.mjs` also needs `data-private/parity.json`, made by `research/export.py`.

**Data.** Contest data and pet photos are not in this repository: get them from the [contest page](https://www.kaggle.com/competitions/petfinder-ai-fur-good) and put `train.csv` and `test.csv` in `data-private/`. The giving page needs `app/pets.json`, which holds contest data and is left out too: put the photos of the pets you want in `data-private/photos/` and run `python research/demo.py`, with small copies in `app/photos/`. Giving data: Karlan and List (2007), [openICPSR 113224](https://doi.org/10.3886/E113224V1), CC BY 4.0, American Economic Association. Font: Schibsted Grotesk, SIL Open Font License.

AI tools helped write the code and text. The video's voice is computer-made with [Ming 3.0](https://huggingface.co/inclusionAI/Ming-3.0-tts-0.5B) (MIT).
