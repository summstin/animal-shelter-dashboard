"""Unit tests for the AnimalShelter data layer (CRUD_Python_Module.py).

Runs against a throwaway database named aac_test, so the real aac data is
never touched. The test database is dropped when the tests finish.
"""
import os
import unittest

from CRUD_Python_Module import AnimalShelter


def sample_docs():
    return [
        {"animal_id": "A1", "breed": "Labrador Retriever Mix",
         "sex_upon_outcome": "Intact Female", "age_upon_outcome_in_weeks": 52},
        {"animal_id": "A2", "breed": "Labrador Retriever Mix",
         "sex_upon_outcome": "Intact Female", "age_upon_outcome_in_weeks": 10},
        {"animal_id": "A3", "breed": "German Shepherd",
         "sex_upon_outcome": "Intact Male", "age_upon_outcome_in_weeks": 60},
        {"animal_id": "A4", "breed": "Beagle",
         "sex_upon_outcome": "Neutered Male", "age_upon_outcome_in_weeks": 200},
    ]


class TestAnimalShelter(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ["MONGO_DB"] = "aac_test"   # throwaway database
        cls.db = AnimalShelter()

    @classmethod
    def tearDownClass(cls):
        cls.db.client.drop_database("aac_test")
        cls.db.close()
        os.environ.pop("MONGO_DB", None)

    def setUp(self):
        self.db.collection.delete_many({})
        self.db.collection.insert_many(sample_docs())

    def count(self):
        return self.db.collection.count_documents({})

    # ---- validation (_check) ----
    def test_check_rejects_empty_and_non_dict(self):
        for bad in ({}, None, "text", [1, 2]):
            with self.assertRaises(ValueError):
                AnimalShelter._check(bad)

    def test_check_rejects_unknown_field(self):
        with self.assertRaises(ValueError):
            AnimalShelter._check({"animal_id": "X", "hacker": 1})

    def test_check_rejects_non_numeric_age(self):
        with self.assertRaises(ValueError):
            AnimalShelter._check({"age_upon_outcome_in_weeks": "ten"})

    def test_check_accepts_valid_doc(self):
        AnimalShelter._check({"animal_id": "X", "location_lat": 30.5})

    # ---- create ----
    def test_create_valid(self):
        self.assertTrue(self.db.create({"animal_id": "A5", "breed": "Poodle"}))
        self.assertEqual(self.count(), 5)

    def test_create_invalid_is_refused(self):
        self.assertFalse(self.db.create({"bad_field": 1}))
        self.assertFalse(self.db.create({}))
        self.assertEqual(self.count(), 4)

    # ---- read ----
    def test_read_non_dict_query_returns_empty(self):
        self.assertEqual(self.db.read("not a dict"), [])

    def test_read_hides_id_by_default(self):
        rows = self.db.read({"animal_id": "A1"})
        self.assertEqual(len(rows), 1)
        self.assertNotIn("_id", rows[0])

    # ---- update safeguards ----
    def test_update_empty_query_refused(self):
        self.assertEqual(self.db.update({}, {"name": "X"}, multiple=True), 0)

    def test_update_empty_values_refused(self):
        self.assertEqual(self.db.update({"animal_id": "A1"}, {}), 0)

    def test_update_operator_injection_refused(self):
        self.assertEqual(
            self.db.update({"animal_id": "A1"}, {"$unset": {"breed": ""}}), 0)
        self.assertEqual(self.db.read({"animal_id": "A1"})[0]["breed"],
                         "Labrador Retriever Mix")

    def test_update_valid_plain_and_set(self):
        self.assertEqual(self.db.update({"animal_id": "A1"}, {"name": "Lucy"}), 1)
        self.assertEqual(
            self.db.update({"animal_id": "A1"}, {"$set": {"name": "Lu"}}), 1)
        self.assertEqual(self.db.read({"animal_id": "A1"})[0]["name"], "Lu")

    # ---- delete safeguards ----
    def test_delete_empty_query_refused(self):
        self.assertEqual(self.db.delete({}, multiple=True), 0)
        self.assertEqual(self.count(), 4)

    def test_delete_valid(self):
        self.assertEqual(self.db.delete({"animal_id": "A4"}), 1)
        self.assertEqual(self.count(), 3)

    # ---- rescue queries and aggregation ----
    def test_rescue_query_unknown_profile_is_all(self):
        self.assertEqual(AnimalShelter.rescue_query("reset"), {})

    def test_water_profile_filters_by_breed_sex_age(self):
        rows = self.db.read(AnimalShelter.rescue_query("water"))
        self.assertEqual([r["animal_id"] for r in rows], ["A1"])

    def test_breed_counts_groups_and_buckets_other(self):
        rows = self.db.breed_counts(top=1)
        self.assertEqual(rows[0], {"breed": "Labrador Retriever Mix", "count": 2})
        self.assertEqual(rows[1], {"breed": "Other", "count": 2})


def main():
    unittest.main(module=__name__, argv=["tests"], exit=False, verbosity=2)


if __name__ == "__main__":
    main()