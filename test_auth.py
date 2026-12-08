"""Check that MongoDB authentication is enforced and the environment-based
configuration in CRUD_Python_Module.py works with it.

Expected: attempt 1 CONNECTED; attempts 2 and 3 REJECTED.
"""
import os
from getpass import getpass

from pymongo.errors import PyMongoError

from CRUD_Python_Module import AnimalShelter


def attempt(label, user, password):
    os.environ.pop("MONGO_USER", None)
    os.environ.pop("MONGO_PASS", None)
    if user:
        os.environ["MONGO_USER"] = user
        os.environ["MONGO_PASS"] = password
    try:
        db = AnimalShelter()
        found = len(db.read({}, limit=1))
        print(f"{label}: CONNECTED, read returned {found} document(s)")
        db.close()
    except PyMongoError as e:
        print(f"{label}: REJECTED ({type(e).__name__})")


def main():
    good = getpass("aacApp password: ")
    attempt("1. Correct credentials", "aacApp", good)
    attempt("2. No credentials     ", None, None)
    attempt("3. Wrong password     ", "aacApp", "definitely-wrong")
    os.environ.pop("MONGO_USER", None)
    os.environ.pop("MONGO_PASS", None)


if __name__ == "__main__":
    main()