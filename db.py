import sqlite3

def get_db():
    connection = sqlite3.connect("instance/db.db")
    connection.row_factory = sqlite3.Row
    return connection
