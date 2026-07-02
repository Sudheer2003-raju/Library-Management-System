import tempfile
import unittest
from pathlib import Path

import library


class LibrarySystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.base_dir = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_add_book(self) -> None:
        ok, message = library.add_book("Python Programming", "John Doe", self.base_dir)
        self.assertTrue(ok)
        self.assertIn("added successfully", message)

        books = library.load_books(self.base_dir)
        self.assertEqual(len(books), 1)
        self.assertEqual(books[0]["title"], "Python Programming")

    def test_issue_and_return_book(self) -> None:
        library.add_book("Data Science Basics", "Jane Smith", self.base_dir)
        ok, _ = library.issue_book("Data Science Basics", "Alice", self.base_dir)
        self.assertTrue(ok)

        books = library.load_books(self.base_dir)
        self.assertEqual(books[0]["status"], "issued")
        self.assertEqual(books[0]["borrower"], "Alice")

        ok, _ = library.return_book("Data Science Basics", self.base_dir)
        self.assertTrue(ok)

        books = library.load_books(self.base_dir)
        self.assertEqual(books[0]["status"], "available")
        self.assertEqual(books[0]["borrower"], "")

    def test_search_books(self) -> None:
        library.add_book("Python Programming", "John Doe", self.base_dir)
        library.add_book("Data Science Basics", "Jane Smith", self.base_dir)

        results = library.search_books("python", self.base_dir)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["title"], "Python Programming")


if __name__ == "__main__":
    unittest.main()
