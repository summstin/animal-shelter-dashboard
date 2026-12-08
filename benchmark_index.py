"""Compare a collection scan against the rescue_filter_idx compound index.

For each rescue profile this prints explain() execution statistics
(documents returned, index keys examined, documents examined) and the mean
and median wall-clock time over repeated runs. Results are also saved to
benchmark_results.txt.
"""
import statistics
import time

from CRUD_Python_Module import AnimalShelter, INDEX_NAME, RESCUE_PROFILES

REPS = 30
SCAN = [("$natural", 1)]   # hint that forces a full collection scan


def main():
    db = AnimalShelter()
    col = db.collection

    lines = [
        f"Documents in collection: {col.count_documents({})}",
        f"Repetitions per timing: {REPS} (1 warm-up run discarded)",
        "",
    ]
    header = (f"{'Profile':<10}{'Plan':<12}{'Returned':>9}{'Keys':>8}"
              f"{'Docs':>8}{'Mean ms':>10}{'Median ms':>11}")
    lines += [header, "-" * len(header)]

    for profile in RESCUE_PROFILES:
        query = AnimalShelter.rescue_query(profile)
        for label, hint in (("COLLSCAN", SCAN), ("IXSCAN", INDEX_NAME)):
            stats = col.find(query).hint(hint).explain()["executionStats"]

            list(col.find(query).hint(hint))          # warm-up run
            runs = []
            for _ in range(REPS):
                start = time.perf_counter()
                list(col.find(query).hint(hint))
                runs.append((time.perf_counter() - start) * 1000)

            lines.append(
                f"{profile:<10}{label:<12}{stats['nReturned']:>9}"
                f"{stats['totalKeysExamined']:>8}{stats['totalDocsExamined']:>8}"
                f"{statistics.mean(runs):>10.2f}{statistics.median(runs):>11.2f}")

    db.close()

    text = "\n".join(lines)
    print(text)
    with open("benchmark_results.txt", "w") as f:
        f.write(text)
    print("\nSaved to benchmark_results.txt")


if __name__ == "__main__":
    main()