from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "portfolio_secret"

UPLOAD_FOLDER = "static/uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# สร้างโฟลเดอร์ถ้ายังไม่มี
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# สร้างฐานข้อมูล
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS works (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        description TEXT,
        file TEXT,
        username TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

# หน้า Login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = username
            return redirect(url_for("add_work"))
        else:
            flash("ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง")

    return render_template("login.html")

# สมัครสมาชิก
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        try:
            conn = sqlite3.connect("database.db")
            c = conn.cursor()
            c.execute("INSERT INTO users (username, password) VALUES (?,?)", (username, password))
            conn.commit()
            conn.close()
            flash("สมัครสมาชิกสำเร็จ")
            return redirect(url_for("login"))
        except:
            flash("ชื่อผู้ใช้นี้มีแล้ว")

    return render_template("register.html")

# เพิ่มผลงาน
@app.route("/add", methods=["GET", "POST"])
def add_work():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        file = request.files["file"]

        filename = ""
        if file:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("""
        INSERT INTO works (title, description, file, username)
        VALUES (?,?,?,?)
        """, (title, description, filename, session["user"]))
        conn.commit()
        conn.close()

        flash("ส่งผลงานเรียบร้อย")
        return redirect(url_for("dashboard"))

    return render_template("add_work.html")
    return render_template("add_work.html")

# หน้าแสดงผลงาน
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM works WHERE username=?", (session["user"],))
    works = c.fetchall()
    conn.close()

    return render_template("dashboard.html", works=works)

# ออกจากระบบ
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))

# แก้ไขผลงาน
@app.route("/edit/<int:work_id>", methods=["GET", "POST"])
def edit_work(work_id):
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT * FROM works WHERE id=? AND username=?", (work_id, session["user"]))
    work = c.fetchone()
    conn.close()

    if not work:
        flash("ไม่พบผลงาน")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        file = request.files.get("file")

        filename = work[3]
        if file and file.filename:
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], filename))

        conn = sqlite3.connect("database.db")
        c = conn.cursor()
        c.execute("""
        UPDATE works SET title=?, description=?, file=? WHERE id=?
        """, (title, description, filename, work_id))
        conn.commit()
        conn.close()

        flash("อัปเดตผลงานเรียบร้อย")
        return redirect(url_for("dashboard"))

    return render_template("edit_work.html", work=work)

# ลบผลงาน
@app.route("/delete/<int:work_id>", methods=["POST"])
def delete_work(work_id):
    if "user" not in session:
        return redirect(url_for("login"))

    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("DELETE FROM works WHERE id=? AND username=?", (work_id, session["user"]))
    conn.commit()
    conn.close()

    flash("ลบผลงานเรียบร้อย")
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)