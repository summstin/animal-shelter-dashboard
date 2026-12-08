# Animal Shelter Dashboard (CS-499 Capstone Artifact)

Python dashboard (PyMongo, Dash, MongoDB) for browsing and filtering Austin Animal Center shelter outcomes for Grazioso Salvare, originally built in CS-340 in Winter 2026. This branch contains the Databases enhancement, built on top of the original CS-340 code.

## What this branch adds

- **No hardcoded credentials.** The connection (host, port, user, password, auth database, database, collection) is read from environment variables. The data layer pings the server on startup and fails fast if MongoDB is down.
- **Compound index** `rescue_filter_idx` on `breed`, `sex_upon_outcome`, `age_upon_outcome_in_weeks`, created on startup. It covers the equality, `$in` and range fields that every rescue filter uses.
- **Rescue queries moved into the data layer.** The Water, Mountain/Wilderness and Disaster/Tracking profiles now live in `RESCUE_PROFILES` and `rescue_query()` instead of being built inside the dashboard callback.
- **Input validation.** Create and update only accept an allowlist of known fields, with numeric type checks. Update accepts plain fields or `$set` only (no operators), and refuses an empty query. Delete refuses an empty query so it cannot wipe the collection.
- **Better error handling.** Bare `except` and `print` replaced with specific `PyMongoError` handling and logging.
- **Richer `read()`.** Supports projection, limit and sort, and leaves `_id` out by default, so the dashboard no longer has to drop it from every DataFrame.
- **Server-side aggregation.** `breed_counts()` uses a MongoDB `$match` / `$group` / `$sort` pipeline to build the breed pie chart. The dashboard falls back to counting the table's rows only when the user has typed column filters.
- **Update fix.** The original `update()` passed values straight to MongoDB, so they needed a manual `$set`. The enhanced version wraps them correctly.

## Testing and verification

- **Unit tests.** `test_crud.py` has 17 tests covering input validation, the empty update and delete safeguards, rejection of update operators, the rescue queries and the breed aggregation. They run against a temporary `aac_test` database that is dropped afterward, so your real data is untouched.
- **Index benchmark.** `benchmark_index.py` compares each rescue query against a forced collection scan using `explain()` execution statistics. On the 10,000-record collection, the scan examined all 10,000 documents for every profile, while the indexed queries examined only 17, 5 and 4, and ran roughly 10 to 13 times faster (about 0.3 to 0.4 ms versus about 4 ms, mean of 30 runs). Results are in `benchmark_results.txt`. The dataset is small and the test ran on one local machine, so the relative improvement matters more than the absolute times.
- **Authentication test.** `test_auth.py` checks the environment-based connection against a local MongoDB 7.0 server started with authentication enabled and a least-privilege user (`readWrite` on `aac` only). Correct credentials connected, while no credentials and a wrong password were both rejected. See `authentication.PNG` and `Milestone4_Evidence.ipynb`.
- **Limits.** The tests run against a live local MongoDB, there are no automated dashboard tests, and the authentication test used a separate local server rather than a production deployment.

## Branches

- `main`: original CS-340 code
- `databases`: this branch (Enhancement Three)

## Files

- `CRUD_Python_Module.py`: `AnimalShelter` data layer (CRUD, rescue queries, aggregation, index)
- `ProjectTwoDashboard.ipynb`: the Dash dashboard
- `aac_shelter_outcomes.csv`: source dataset
- `Grazioso Salvare Logo.png`: dashboard logo
- `test_crud.py`: unit tests for the data layer
- `benchmark_index.py`: index versus collection-scan benchmark
- `benchmark_results.txt`: saved benchmark output
- `test_auth.py`: authentication connection test
- `Milestone4_Evidence.ipynb`: notebook showing the tests, benchmark and authentication results
- `authentication.PNG`: screenshot of the authentication test result
- `docs/CS-499_Milestone_Four_Narrative_Revision.pdf`: Milestone Four narrative (artifact description, justification, outcome coverage and reflection)

## Run it

1. Install and start MongoDB, then import `aac_shelter_outcomes.csv` into the `animals` collection of the `aac` database (for example with MongoDB Compass).
2. Create a virtual environment and install `pymongo`, `dash`, `jupyter-dash`, `dash-leaflet`, `plotly`, `pandas`, `numpy`, `matplotlib` and `jupyter`.
3. If your MongoDB requires authentication, set `MONGO_USER` and `MONGO_PASS`. Optional settings: `MONGO_HOST` (default `localhost`), `MONGO_PORT` (`27017`), `MONGO_AUTH_DB` (`admin`), `MONGO_DB` (`aac`), `MONGO_COL` (`animals`). With no user and password set, it connects without credentials.
4. Open `ProjectTwoDashboard.ipynb` in Jupyter and run all cells.
5. To run the tests, open `Milestone4_Evidence.ipynb` in Jupyter and run its first two cells (the unit tests and the benchmark). They expect a local MongoDB without authentication, so if you have set `MONGO_PORT`, `MONGO_USER` or `MONGO_PASS` for an authenticated server, remove them and restart the kernel first, or the tests will be refused.
