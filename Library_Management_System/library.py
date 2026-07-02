from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

BASE_DIR = Path(__file__).resolve().parent
BOOKS_FILE = BASE_DIR / "books.txt"
ISSUED_FILE = BASE_DIR / "issued_books.txt"


def get_data_files(base_dir: Path | None = None) -> Tuple[Path, Path]:
    base = base_dir or BASE_DIR
    return base / "books.txt", base / "issued_books.txt"


def load_issued_books(base_dir: Path | None = None) -> Dict[str, str]:
    _, issued_file = get_data_files(base_dir)
    issued_books: Dict[str, str] = {}
    if issued_file.exists():
        for line in issued_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split("|", 1)]
            if len(parts) == 2:
                title, borrower = parts
                issued_books[title.casefold()] = borrower
    return issued_books


def save_issued_books(issued_books: Dict[str, str], base_dir: Path | None = None) -> None:
    _, issued_file = get_data_files(base_dir)
    lines = [f"{title}|{borrower}" for title, borrower in issued_books.items()]
    issued_file.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def load_books(base_dir: Path | None = None) -> List[Dict[str, str]]:
    books_file, _ = get_data_files(base_dir)
    issued_books = load_issued_books(base_dir)
    books: List[Dict[str, str]] = []

    if books_file.exists():
        for line in books_file.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = [part.strip() for part in line.split("|", 3)]
            if len(parts) >= 3:
                title, author, status = parts[0], parts[1], parts[2]
                borrower = parts[3] if len(parts) > 3 else ""
                if title.casefold() in issued_books:
                    borrower = issued_books[title.casefold()]
                    status = "issued"
                books.append(
                    {
                        "title": title,
                        "author": author,
                        "status": status,
                        "borrower": borrower,
                    }
                )
    return books


def save_books(books: List[Dict[str, str]], base_dir: Path | None = None) -> None:
    books_file, _ = get_data_files(base_dir)
    lines = [f"{book['title']}|{book['author']}|{book['status']}|{book.get('borrower', '')}" for book in books]
    books_file.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def add_book(title: str, author: str, base_dir: Path | None = None) -> Tuple[bool, str]:
    books = load_books(base_dir)
    if any(book["title"].casefold() == title.casefold() for book in books):
        return False, "Book already exists."

    books.append({"title": title, "author": author, "status": "available", "borrower": ""})
    save_books(books, base_dir)
    return True, f"Book '{title}' added successfully."


def view_books(base_dir: Path | None = None) -> List[Dict[str, str]]:
    return load_books(base_dir)


def search_books(keyword: str, base_dir: Path | None = None) -> List[Dict[str, str]]:
    books = load_books(base_dir)
    keyword = keyword.casefold()
    return [
        book
        for book in books
        if keyword in book["title"].casefold() or keyword in book["author"].casefold()
    ]


def issue_book(title: str, borrower: str, base_dir: Path | None = None) -> Tuple[bool, str]:
    books = load_books(base_dir)
    for book in books:
        if book["title"].casefold() == title.casefold():
            if book["status"] == "issued":
                return False, f"'{title}' is already issued."
            book["status"] = "issued"
            book["borrower"] = borrower
            save_books(books, base_dir)

            issued_books = load_issued_books(base_dir)
            issued_books[title.casefold()] = borrower
            save_issued_books(issued_books, base_dir)
            return True, f"Book '{title}' issued successfully to {borrower}."

    return False, "Book not found."


def return_book(title: str, base_dir: Path | None = None) -> Tuple[bool, str]:
    books = load_books(base_dir)
    for book in books:
        if book["title"].casefold() == title.casefold():
            if book["status"] != "issued":
                return False, f"'{title}' is not currently issued."
            book["status"] = "available"
            book["borrower"] = ""
            save_books(books, base_dir)

            issued_books = load_issued_books(base_dir)
            issued_books.pop(title.casefold(), None)
            save_issued_books(issued_books, base_dir)
            return True, f"Book '{title}' returned successfully."

    return False, "Book not found."


def show_menu() -> None:
    print("\n=== Library Management System ===")
    print("1. Add Book")
    print("2. View Books")
    print("3. Search Book")
    print("4. Issue Book")
    print("5. Return Book")
    print("6. Exit")


def main() -> None:
    print("Welcome to Library Management System")
    while True:
        show_menu()
        choice = input("Enter your choice: ").strip()

        if choice == "1":
            title = input("Enter book title: ").strip()
            author = input("Enter author name: ").strip()
            ok, message = add_book(title, author)
            print(message)
        elif choice == "2":
            books = view_books()
            if not books:
                print("No books available.")
            else:
                print("\nAvailable Books:")
                for book in books:
                    print(f"- {book['title']} by {book['author']} [{book['status']}]")
        elif choice == "3":
            keyword = input("Enter title or author to search: ").strip()
            results = search_books(keyword)
            if not results:
                print("No matching books found.")
            else:
                print("\nSearch Results:")
                for book in results:
                    print(f"- {book['title']} by {book['author']} [{book['status']}]")
        elif choice == "4":
            title = input("Enter book title to issue: ").strip()
            borrower = input("Enter borrower name: ").strip()
            ok, message = issue_book(title, borrower)
            print(message)
        elif choice == "5":
            title = input("Enter book title to return: ").strip()
            ok, message = return_book(title)
            print(message)
        elif choice == "6":
            print("Thank you for using the Library Management System!")
            break
        else:
            print("Invalid choice. Please select a valid option.")


if __name__ == "__main__":
    main()
