from flask import Flask, render_template, abort, request, redirect, url_for, session
from bookshelf import books
import sqlite3
from auth import auth, login_required
import nh3
from flask_wtf import CSRFProtect

from db import get_db

app = Flask(__name__)
csrf = CSRFProtect(app)
app.register_blueprint(auth)
with open("secret_key") as file:
    app.secret_key = file.read()

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/books/<id>")
def book_details(id):
    connection = get_db()
    book_cursor = connection.execute("SELECT * FROM books WHERE book_id=?", [id])
    book = book_cursor.fetchone()

    book_tags = connection.execute("""
    SELECT * FROM BookTags
    LEFT JOIN Tags
    ON BookTags.tag_id = Tags.tag_id
    WHERE book_id=?
    """, [id])

    if book is None:
        return abort(404)
    return render_template(
        "details.html", book=book, tags = book_tags
    )

@app.get("/search")
def search_page():
    query = request.args.get("query", "").lower()

    connection = get_db()
    book_cursor = connection.execute("""
    SELECT * FROM books
    WHERE LOWER(title) LIKE ? OR LOWER(author) LIKE ?
    """, ["%"+query+"%", "%"+query+"%"])

    results = book_cursor.fetchall()

    return render_template("search.html", books=results, query=query)

@app.get("/tags/<id>")
def tag_page(id):
    conn = get_db()
    tag = conn.execute("SELECT * FROM Tags WHERE tag_id=?", [id]).fetchone()
    books = conn.execute("""
    SELECT * FROM BookTags
    LEFT JOIN Books
    ON Books.book_id = BookTags.book_id
    WHERE tag_id=?
    """, [id])

    return render_template("tags.html", tag=tag, books=books)

@app.get("/add")
@login_required
def add_book_page():
    return render_template("add.html")

@app.post("/add")
@login_required
def add_book():
    title = nh3.clean(request.form['title'])
    author = nh3.clean(request.form['author'])
    description = nh3.clean(request.form['description'])
    year = request.form['year']

    tags = request.form["tags"].split(",") # separating tags with ,
    cleaned_tags = set()
    for tag in tags:
        clean_tag = tag.strip().title()
        cleaned_tags.add(clean_tag)

    conn = get_db()
    book_id = conn.execute("""
    INSERT INTO books
    (title, author, description, year, user_id)
    VALUES (?, ?, ?, ?, ?)
    """, [title, author, description, year, session['user_id']]).lastrowid

    # searching for tags and creating new ones
    for i in cleaned_tags:
        cursor = conn.execute("SELECT * FROM Tags WHERE name = ?", [i])
        result = cursor.fetchone()
        if result is None:
            tag_id = conn.execute("INSERT INTO Tags (name) VALUES (?)", [i]).lastrowid
        else: 
            tag_id = result['tag_id']
        conn.execute("INSERT INTO BookTags (book_id, tag_id) VALUES (?, ?)", [book_id, tag_id])

    conn.commit()
    return redirect(url_for("book_details", id=book_id))

@app.errorhandler(404)
def generic_error(e):
    return render_template("error.html"), 404


if __name__ == "__main__":
    app.run(debug=True)