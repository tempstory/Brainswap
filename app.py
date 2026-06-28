ADMIN_USERNAME = "admin"
from flask import Flask, render_template, request, redirect, session
from flask import request, redirect, session
import sqlite3
import sqlite3
from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
from zoneinfo import ZoneInfo
from flask import jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from ai_engine import generate_mcq
from ai_engine import generate_mcq, generate_mcq_from_notes, explain_answer

import os
import fitz
from werkzeug.utils import secure_filename


app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

#  ------- for PDF ---------
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)




# ======================
# DATABASE CONNECTION
# ======================
def get_db_connection():
    conn = sqlite3.connect("database.db")  # <-- put your DB file name here
    conn.row_factory = sqlite3.Row
    return conn

from flask import flash
from database import init_db
from flask import flash




import os
print("Flask is using database at:", os.path.abspath("database.db"))     
    
import random
question_bank = {
    "computer": {
        "python": [
            {
                "question": "Which keyword is used to define a function in Python?",
                "options": ["func", "def", "function", "lambda"],
                "answer": "def"
            },
            {
                "question": "Which data type is immutable?",
                "options": ["List", "Dictionary", "Tuple", "Set"],
                "answer": "Tuple"
            }
        ],
        "html": [
            {
                "question": "Which tag is used to create a hyperlink?",
                "options": ["<a>", "<link>", "<href>", "<url>"],
                "answer": "<a>"
            }
        ]
    },
    "science": {
        "physics": [
            {
                "question": "What is the unit of force?",
                "options": ["Joule", "Newton", "Pascal", "Watt"],
                "answer": "Newton"
            }
        ]
    },
    "gk": {
        "general": [
            {
                "question": "Who is the Prime Minister of India (2024)?",
                "options": ["Narendra Modi", "Rahul Gandhi", "Amit Shah", "Yogi Adityanath"],
                "answer": "Narendra Modi"
            }
        ]
    }
}



app.secret_key = "brainswap_secret"

# Initialize database
init_db()


#  for PDF ------
def extract_text_from_pdf(pdf_path):
    text = ""
    doc = fitz.open(pdf_path)

    for page in doc:
        text += page.get_text()

    return text.strip()



# ---------- HOME ----------
@app.route("/")
def home():
    return render_template("index.html")


# ---------- REGISTER ----------
from werkzeug.security import generate_password_hash, check_password_hash
from flask import request, redirect, render_template, flash, url_for, session
import sqlite3


# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        # hash password
        hashed_password = generate_password_hash(password)

        try:
            cursor.execute(
                "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
                (username, email, hashed_password),  # ✅ use hashed password
            )

            conn.commit()
            conn.close()

            flash("Account created successfully 🎉", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            conn.close()
            flash("Username or Email already exists", "error")
            return redirect(url_for("register"))

    return render_template("register.html")

# ---------- LOGIN ----------

# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()

        conn.close()

        if user and check_password_hash(user[3], password):

            session["user"] = user[1]

            if user[1] == ADMIN_USERNAME:
                return redirect("/admin")

            return redirect("/dashboard")

        flash("Invalid email or password", "error")

    return render_template("login.html")


# ---------- DASHBOARD ----------
# ---------- DASHBOARD ----------
@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    if session["user"] == ADMIN_USERNAME:
        return redirect("/admin")

    username = session["user"]

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT score, total FROM progress WHERE username = ?", (username,))
    rows = cursor.fetchall()

    cursor.execute("SELECT id, name FROM subjects")
    subjects = cursor.fetchall()

    conn.close()

    if len(rows) > 0:
        percentages = [(r["score"] / r["total"]) * 100 for r in rows]
        avg_score = round(sum(percentages) / len(percentages), 2)
    else:
        avg_score = 0

    return render_template("dashboard.html", avg_score=avg_score, subjects=subjects)
# import json   # 👈 Make sure this is at top of file


# @app.route("/dashboard")
# def dashboard():
#     if "user" not in session:
#         return redirect("/")

#     # 👇 ADD THIS
#     if session["user"] == ADMIN_USERNAME:
#         return redirect("/admin")
        

        
#     conn = sqlite3.connect("database.db")
#     cursor = conn.cursor()

#     cursor.execute("""
#         SELECT subject, topic, difficulty, score, total, date
#         FROM progress
#         WHERE username = ?
#         ORDER BY date ASC
#     """, (session["user"],))

#     history = cursor.fetchall()

#     # 🏆 Calculate average percentage
#     cursor.execute("""
#         SELECT SUM(score), SUM(total)
#         FROM progress
#         WHERE username = ?
#     """, (session["user"],))

#     result = cursor.fetchone()

#     avg_percentage = 0
#     if result[0] and result[1]:
#         avg_percentage = round((result[0] / result[1]) * 100, 2)

#     # 📈 Prepare graph data
#     percentages = []
#     dates = []

#     for row in history:
#         score = row[3]
#         total = row[4]
#         date = row[5]

#         if total > 0:
#             percent = round((score / total) * 100, 2)
#             percentages.append(percent)
#             dates.append(date)

#     conn.close()

#     return render_template(
#         "dashboard.html",
#         history=history,
#         avg_percentage=avg_percentage,
#         percentages=json.dumps(percentages),
#         dates=json.dumps(dates)
#     )




# ---------- get topics ----------
@app.route("/get_topics/<int:subject_id>")
def get_topics(subject_id):

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id, name FROM topics WHERE subject_id = ?", (subject_id,))
    topics = cursor.fetchall()

    conn.close()

    topic_list = []
    for t in topics:
        topic_list.append({"id": t[0], "name": t[1]})

    return jsonify(topic_list)





# ---------- delete histtory ----------

@app.route("/delete_history", methods=["POST"])
def delete_history():
    if "user" not in session:
        return redirect("/")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM progress WHERE username = ?",
        (session["user"],)
    )

    conn.commit()
    conn.close()

    return redirect("/dashboard")
# ---------- GENERATE QUIZ ----------
def generate_mcqs(topic, difficulty, num_questions=5):
    questions = []

    for i in range(num_questions):
        questions.append({
            "question": f"{difficulty} question {i+1} about {topic}?",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option A"
        })

    return questions


# ---------- GENERATE ----------
@app.route("/generate", methods=["POST"])
def generate():
    if "user" not in session:
        return redirect("/login")

    subject_id = request.form.get("subject", "").strip()
    topic_id = request.form.get("topic", "").strip()
    custom_topic = request.form.get("custom_topic", "").strip()
    notes = request.form.get("notes", "").strip()
    difficulty = request.form.get("difficulty", "medium")

    # ✅ NEW: Get number of questions
    num_questions = int(request.form.get("num_questions", 5))

    # limit safety
    if num_questions > 50:
        num_questions = 50
    if num_questions < 1:
        num_questions = 5

    # ---------- PDF UPLOAD ----------
    pdf_file = request.files.get("pdf_file")
    extracted_pdf_text = ""

    if pdf_file and pdf_file.filename != "":
        filename = secure_filename(pdf_file.filename)
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        pdf_file.save(filepath)

        extracted_pdf_text = extract_text_from_pdf(filepath)

    # If notes empty, use PDF text
    if not notes and extracted_pdf_text:
        notes = extracted_pdf_text
    # -------------------------------

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Get subject name from subject_id
    subject_name = ""
    if subject_id:
        cursor.execute("SELECT name FROM subjects WHERE id = ?", (subject_id,))
        row = cursor.fetchone()
        if row:
            subject_name = row[0]

    # Get topic name from topic_id
    selected_topic_name = ""
    if topic_id:
        cursor.execute("SELECT name FROM topics WHERE id = ?", (topic_id,))
        row = cursor.fetchone()
        if row:
            selected_topic_name = row[0]

    conn.close()

    # Decide topic
    if custom_topic:
        topic = custom_topic
    elif selected_topic_name:
        topic = selected_topic_name
    else:
        topic = subject_name if subject_name else "General"

    # Full topic for AI
    full_topic = f"{subject_name} - {topic}" if subject_name else topic

    # AI logic
    if notes:
        questions = generate_mcq_from_notes(notes, difficulty, num_questions)
    else:
        questions = generate_mcq(full_topic, difficulty, num_questions)

    # Safety fallback
    if not questions:
        questions = generate_mcqs(topic, difficulty, num_questions)

    return render_template(
        "quiz.html",
        questions=questions,
        subject=subject_name,
        topic=topic,
        difficulty=difficulty
    )



# ---------- SUBMIT QUIZ ----------
@app.route("/submit", methods=["POST"])
def submit():
    if "user" not in session:
        return redirect("/login")
    
    score = 0
    total = 0
    results = []

    i = 0
    while True:
        user_answer = request.form.get(f"q{i}")
        correct_answer = request.form.get(f"correct{i}")

        if user_answer is None:
            break

        total += 1
        is_correct = user_answer == correct_answer
        if is_correct:
            score += 1

        results.append({
            "question_no": i + 1,
            "user_answer": user_answer,
            "correct_answer": correct_answer,
            "is_correct": is_correct
        })

        i += 1

    percentage = round((score / total) * 100, 2) if total > 0 else 0

    # Performance message
    if percentage >= 90:
        message = "🏆 Excellent Performance!"
    elif percentage >= 70:
        message = "👍 Great Job!"
    elif percentage >= 40:
        message = "🙂 Good Try!"
    else:
        message = "📚 Needs More Practice!"

    # 🔥 ADD THIS BLOCK HERE
    subject = request.form.get("subject")or "General"
    topic = request.form.get("topic") or "General"
    difficulty = request.form.get("difficulty") or "Normal"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO progress (username, subject, topic, difficulty, score, total)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        session["user"],
        subject,
        topic,
        difficulty,
        score,
        total
    ))

    conn.commit()
    conn.close()
    # 🔥 END OF NEW BLOCK

    return render_template(
        "result.html",
        score=score,
        total=total,
        percentage=percentage,
        message=message,
        results=results
    )



# ---------- LOGOUT ----------
    import random
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")
    
    
# ---------- admin ----------
@app.route("/admin")
def admin():
    
    if "user" not in session:
        return redirect("/")

    if session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Get users
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    # Get subjects from subjects table
    cursor.execute("SELECT * FROM subjects")
    subjects = cursor.fetchall()

    # Get topics with subject name
    cursor.execute("""
        SELECT topics.id, topics.name, subjects.name
        FROM topics
        JOIN subjects ON topics.subject_id = subjects.id
    """)
    topics = cursor.fetchall()

    conn.close()

    return render_template(
        "admin.html",
        users=users,
        subjects=subjects,
        topics=topics
    )

    
# ---------- admin  for subject ----------

@app.route("/add_subject", methods=["POST"])
def add_subject():

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    subject_name = request.form["subject"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Prevent duplicate subject
    cursor.execute("SELECT * FROM subjects WHERE name = ?", (subject_name,))
    existing = cursor.fetchone()

    if not existing:
        cursor.execute("INSERT INTO subjects (name) VALUES (?)", (subject_name,))
        conn.commit()

    conn.close()

    return redirect("/admin")


        
# ---------- admin  for topic ----------
@app.route("/add_topic", methods=["POST"])
def add_topic():

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    subject_id = request.form["subject_id"]
    topic_name = request.form["topic"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO topics (subject_id, name) VALUES (?, ?)",
        (subject_id, topic_name)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# ---------- admin  for delete  topic ----------

@app.route("/delete_topic/<int:topic_id>")
def delete_topic(topic_id):

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM topics WHERE id = ?", (topic_id,))
    conn.commit()
    conn.close()

    return redirect("/admin")



# ---------- admin  for delete subject  ----------

@app.route("/delete_subject/<int:subject_id>")
def delete_subject(subject_id):

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    # Delete topics under this subject first
    cursor.execute("DELETE FROM topics WHERE subject_id = ?", (subject_id,))

    # Delete subject
    cursor.execute("DELETE FROM subjects WHERE id = ?", (subject_id,))

    conn.commit()
    conn.close()

    return redirect("/admin")


# for deletig subject 


@app.route("/edit_subject", methods=["POST"])
def edit_subject():
    subject_id = request.form["id"]
    new_name = request.form["new_name"]

    conn = get_db_connection()
    conn.execute(
        "UPDATE subjects SET name = ? WHERE id = ?",
        (new_name, subject_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# for deletig topic


@app.route("/edit_topic", methods=["POST"])
def edit_topic():
    topic_id = request.form["id"]
    new_name = request.form["new_name"]

    conn = get_db_connection()
    conn.execute(
        "UPDATE topics SET name = ? WHERE id = ?",
        (new_name, topic_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("admin"))



# ---------------          profile              ----------
@app.route("/profile")
def profile():
    if "user" not in session:
        return redirect("/")

    username = session["user"]

    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM progress WHERE username = ? ORDER BY date DESC",
        (username,)
    )

    quizzes = cursor.fetchall()

    total_quizzes = len(quizzes)
    

    if total_quizzes > 0:
        percentages = []
        for q in quizzes:
            percentage = (q["score"] / q["total"]) * 100
            percentages.append(percentage)

        average = round(sum(percentages) / total_quizzes, 2)
        best = round(max(percentages), 2)
    else:
        average = 0
        best = 0

    conn.close()

    
    return render_template(
        "profile.html",
        quizzes=quizzes,
        total=total_quizzes,
        average=average,
        best=best
        
    )

from flask import flash

# -------- admin_change_password ----------
from werkzeug.security import generate_password_hash

@app.route("/admin_change_password", methods=["POST"])
def admin_change_password():

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return "Access Denied ❌"

    user_id = request.form["user_id"]
    new_password = request.form["new_password"]
    confirm_password = request.form["confirm_password"]

    if new_password != confirm_password:
        flash("Passwords do not match!", "error")
        return redirect("/admin")

    # hash the password
    hashed_password = generate_password_hash(new_password)

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET password=? WHERE id=?",
        (hashed_password, user_id)
    )

    conn.commit()
    conn.close()

    flash("Password updated successfully!", "success")

    return redirect("/admin")


# ----------- for delete users -------

@app.route("/delete_user/<int:user_id>")
def delete_user(user_id):

    if "user" not in session or session["user"] != ADMIN_USERNAME:
        return redirect("/login")

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=?", (user_id,))

    conn.commit()
    conn.close()

    flash("User deleted successfully", "success")

    return redirect("/admin")




# pass change by user

from werkzeug.security import generate_password_hash

# pass change by user
@app.route("/reset_password", methods=["POST"])
def reset_password():

    username = request.form["username"]
    new_password = request.form["new_password"]

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user = cursor.fetchone()

    if user:

        # hash the new password
        hashed_password = generate_password_hash(new_password)

        cursor.execute(
            "UPDATE users SET password=? WHERE username=?",
            (hashed_password, username)
        )

        conn.commit()
        flash("Password updated successfully!", "success")

    else:
        flash("Username not found!", "error")

    conn.close()
    return redirect("/login")





# change password from profile
# Change password route

from werkzeug.security import generate_password_hash, check_password_hash

@app.route("/change_password", methods=["GET", "POST"])
def change_password():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        username = session["user"]
        new_password = request.form.get("new_password")
        confirm_password = request.form.get("confirm_password")

        if new_password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect("/profile")

        # hash the new password
        hashed_password = generate_password_hash(new_password)

        conn = sqlite3.connect("database.db")
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE users SET password=? WHERE username=?",
            (hashed_password, username)
        )

        conn.commit()
        conn.close()

        flash("Password updated successfully!", "success")
        return redirect("/profile")

    return redirect("/profile")




#  for maybe MCQ
@app.route("/AI_generate_ai", methods=["POST"])
def generate_ai():
    topic = request.form["topic"]

    questions = generate_mcq(topic)

    return render_template(
        "quick.html",
        questions=questions,
        subject="AI",
        topic=topic,
        difficulty="Medium"
    )

#   /explain
@app.route("/explain", methods=["POST"])
def explain():
    question = request.form["question"]
    answer = request.form["answer"]

    explanation = explain_answer(question, answer)

    return explanation


#  to run this code
if __name__ == "__main__":
    app.run(debug=True)


