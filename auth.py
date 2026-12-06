from flask import Blueprint, render_template, request, session, redirect, flash, url_for
from werkzeug.security import generate_password_hash, check_password_hash
from db import get_db
import functools

auth = Blueprint("auth", __name__, url_prefix="/auth")

def login_required(view):
    @functools.wraps(view)
    def wrapped_view(**kwargs):
        if not session.get("user_id"):
            return redirect(url_for("auth.login_page"))
        return view(**kwargs)
    return wrapped_view

@auth.get("/login")
def login_page():
    return render_template("auth/login.html")

@auth.post("/login")
def login_user():
    username = request.form['username']
    password = request.form['password']

    conn = get_db()
    # searching for user in database
    user = conn.execute("SELECT * FROM Users WHERE username=?", [username]).fetchone()

    if user is None:
        flash("User not found.")
        return redirect(url_for("auth.login_page"))

    if not check_password_hash(user['password'], password):
        flash("Password incorrect.") 
        # change this to user not found when finished
        return redirect(url_for("auth.login_page"))

    session['user_id'] = user['user_id']
    flash("Welcome back.")
    return redirect("/")

@auth.get("/register")
def register_page():
    return render_template("auth/register.html")

@auth.post("/register")
def register_user():
    username = request.form['username']
    password = request.form['password']

    conn = get_db()
    cursor = conn.execute("SELECT username FROM Users WHERE username=? LIMIT 1", [username])
    user = cursor.fetchone()
    if user is not None:
        flash("This username is taken.")
        return redirect(url_for("auth.register_page"))
    
    # password hash but not hash

    password_hashed = generate_password_hash(password)
    user_id = conn.execute("INSERT INTO Users (username, password) VALUES (?, ?)", [username, password_hashed]).lastrowid
    conn.commit()
    conn.close()

    # user session

    session['user_id'] = user_id
    flash("Account was created successfully.")
    return redirect("/")

@auth.get("/logout")
def logout_user():
    session.clear()
    flash("You were successfully logged out.")
    return redirect("/")