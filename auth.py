import re, secrets, sqlite3, time
from contextlib import closing
from flask import Blueprint, render_template, request, session, redirect, url_for, abort
from werkzeug.security import generate_password_hash, check_password_hash
from orders import connect

auth = Blueprint("auth", __name__)
PHONE = r"[6-9][0-9]{9}"
otps = {}  # phone -> [hash, expiry, tries, sent_at]; kept on the server only


def send_otp(phone, code):
    # DEMO: replace with an SMS provider before going live
    print(f"OTP for {phone}: {code}", flush=True)


def token():
    return session.setdefault("csrf", secrets.token_hex(16))


def log_in(user_id):
    cart = session.get("cart", [])
    session.clear()
    session["user_id"], session["cart"] = user_id, cart
    return redirect(url_for("cart" if cart else "home"))


def find_or_create(column, value, password=None):
    with closing(connect()) as conn, conn:
        row = conn.execute(f"SELECT * FROM users WHERE {column} = ?", (value,)).fetchone()
        if row:
            return row["id"]
        return conn.execute(f"INSERT INTO users ({column}, password) VALUES (?, ?)",
                            (value, password)).lastrowid


@auth.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        f = request.form
        if f.get("csrf") != session.get("csrf"):
            abort(400)
        action, now = f.get("action"), time.time()

        if action == "send":
            phone = f.get("phone", "").strip()
            if not re.fullmatch(PHONE, phone):
                error = "Enter a valid 10-digit mobile number."
            elif phone in otps and now - otps[phone][3] < 30:
                error = "Wait 30 seconds before asking again."
            else:
                code = f"{secrets.randbelow(10**6):06d}"
                otps[phone] = [generate_password_hash(code), now + 300, 0, now]
                send_otp(phone, code)
                session["otp_phone"] = phone

        elif action == "verify":
            phone = session.get("otp_phone")
            entry = otps.get(phone)
            if not entry or now > entry[1] or entry[2] >= 5:
                error = "OTP expired. Request a new one."
                session.pop("otp_phone", None)
            elif check_password_hash(entry[0], f.get("otp", "").strip()):
                del otps[phone]
                return log_in(find_or_create("phone", phone))
            else:
                entry[2] += 1
                error = "Wrong OTP."

        elif action == "change":
            session.pop("otp_phone", None)

        elif action in ("signin", "signup"):
            email, pw = f.get("email", "").strip().lower(), f.get("password", "")
            with closing(connect()) as conn:
                user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            if action == "signin":
                if user and check_password_hash(user["password"], pw):
                    return log_in(user["id"])
                error = "Wrong email or password."
            elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(pw) < 8:
                error = "Use a valid email and a password of 8+ characters."
            elif user:
                error = "Account already exists. Please log in."
            else:
                return log_in(find_or_create("email", email, generate_password_hash(pw)))

    return render_template("login.html", error=error, csrf=token(),
                           otp_phone=session.get("otp_phone"))


@auth.route("/logout", methods=["POST", "GET"])
def logout():
    session.clear()
    return redirect(url_for("home"))
