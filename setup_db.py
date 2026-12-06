from flask import Flask
import sqlite3

from bookshelf import books

app = Flask(__name__)


def setup_database():
    conn = sqlite3.connect("instance/db.db")
    with open("schema.sql") as file: # domyślny format otwierania plików
        conn.executescript(file.read())

    for tag in ["Fiction", "Nonfiction"]:
        conn.execute("INSERT INTO Tags (name) VALUES (?)", [tag])
    
    for book in books.values():
        conn.execute(
            """
            INSERT INTO books (
            title, author, year,
            description)
            VALUES (?, ?, ?, ?)""",
            [book['title'], book['author'], book['year'], book['description']]
        )
    cur = conn.execute("SELECT MAX (book_id) as last_id FROM Books")
    last_id = cur.fetchone()[0]
    conn.execute("""
    INSERT INTO BookTags (book_id, tag_id)
    VALUES (?, ?)
    """, [last_id, 1])
    
    conn.commit() # baza danych zapisuje wykonane polecenie
    conn.close()

if __name__ == "__main__":
    with app.app_context():
        setup_database()
        print("Database created and filled with initial data.")