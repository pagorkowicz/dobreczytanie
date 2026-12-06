-- DQL 

DROP TABLE IF EXISTS Books;
DROP TABLE IF EXISTS Tags;
DROP TABLE IF EXISTS BookTags;
DROP TABLE IF EXISTS Users;

CREATE TABLE IF NOT EXISTS Books (
    book_id INTEGER PRIMARY KEY,
    title TEXT,
    author TEXT,
    year INTEGER,
    description TEXT,
    genre TEXT,
    user_id INTEGER
);

CREATE TABLE IF NOT EXISTS Tags (
    tag_id INTEGER PRIMARY KEY,
    name TEXT
);

CREATE TABLE IF NOT EXISTS BookTags (
    booktag_id INTEGER PRIMARY KEY,
    book_id INTEGER,
    tag_id INTEGER
);

CREATE TABLE IF NOT EXISTS Users (
    user_id INTEGER PRIMARY KEY,
    username TEXT,
    password TEXT
);

-- DML 

--INSERT INTO 