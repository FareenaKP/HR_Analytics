import streamlit as st
import streamlit_authenticator as stauth
import sqlite3
import datetime
import re

DB_NAME = "userauth.db"


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------


def get_connection():
    return sqlite3.connect(DB_NAME)


# --------------------------------------------------
# CREATE DATABASE TABLE
# --------------------------------------------------


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            email TEXT PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            date_joined TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


init_db()


# --------------------------------------------------
# INSERT USER
# --------------------------------------------------


def insert_user(email, username, password):

    date_joined = str(datetime.datetime.now())

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO users
        (email, username, password, date_joined)
        VALUES (?, ?, ?, ?)
    """,
        (email, username, password, date_joined),
    )

    conn.commit()

    conn.close()


# --------------------------------------------------
# FETCH USERS
# --------------------------------------------------


def fetch_users():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT email, username, password, date_joined
        FROM users
    """)

    rows = cursor.fetchall()

    conn.close()

    users = []

    for row in rows:
        users.append(
            {
                "key": row[0],
                "username": row[1],
                "password": row[2],
                "date_joined": row[3],
            }
        )

    return users


# --------------------------------------------------
# GET USER EMAILS
# --------------------------------------------------


def get_user_emails():

    users = fetch_users()

    emails = []

    for user in users:
        emails.append(user["key"])

    return emails


# --------------------------------------------------
# GET USERNAMES
# --------------------------------------------------


def get_usernames():

    users = fetch_users()

    usernames = []

    for user in users:
        usernames.append(user["username"])

    return usernames


# --------------------------------------------------
# VALIDATE EMAIL
# --------------------------------------------------


def validate_email(email):

    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"

    return re.match(pattern, email) is not None


# --------------------------------------------------
# VALIDATE USERNAME
# --------------------------------------------------


def validate_username(username):

    pattern = r"^[a-zA-Z0-9]*$"

    return re.match(pattern, username) is not None


# --------------------------------------------------
# SIGN UP
# --------------------------------------------------


def sign_up():

    with st.form(key="signup", clear_on_submit=True):

        st.subheader(":green[Sign Up]")

        email = st.text_input(":blue[Email]", placeholder="Enter Your Email")

        username = st.text_input(":blue[Username]", placeholder="Enter Your Username")

        password1 = st.text_input(
            ":blue[Password]", placeholder="Enter Your Password", type="password"
        )

        password2 = st.text_input(
            ":blue[Confirm Password]",
            placeholder="Confirm Your Password",
            type="password",
        )

        submitted = st.form_submit_button("Sign Up")

        if submitted:

            if not email:
                st.warning("Please enter your email.")
                return

            if not validate_email(email):
                st.warning("Invalid Email")
                return

            if email in get_user_emails():
                st.warning("Email Already Exists!")
                return

            if not validate_username(username):
                st.warning("Invalid Username")
                return

            if username in get_usernames():
                st.warning("Username Already Exists")
                return

            if len(username) < 2:
                st.warning("Username Too Short")
                return

            if len(password1) < 6:
                st.warning("Password must contain at least 6 characters")
                return

            if password1 != password2:
                st.warning("Passwords Do Not Match")
                return

            # Hash password
            hashed_password = stauth.Hasher([password2]).generate()[0]

            # Store user
            insert_user(email, username, hashed_password)

            st.success("Account created successfully!")
            st.balloons()


# --------------------------------------------------
# RUN SIGN UP PAGE
# --------------------------------------------------

sign_up()
