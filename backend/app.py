
from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
import os

app = Flask(
    __name__,
    template_folder="../frontend",
    static_folder="../frontend",
    static_url_path=""
)

app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret")

# Database connection
def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("DB_USER", "root"),
        password=os.environ.get("DB_PASSWORD", ""),
        database=os.environ.get("DB_NAME", "student_db")
    )

# Home page
@app.route("/")
def index():
    db = get_db()
    cursor = db.cursor(dictionary=True)

    cursor.execute("SELECT * FROM students ORDER BY id DESC")
    students = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("index.html", students=students)

# Add student
@app.route("/add", methods=["GET", "POST"])
def add_student():

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        course = request.form["course"].strip()

        if not name or not email or not course:
            flash("All fields are required!")
            return redirect(url_for("add_student"))

        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO students (name,email,course) VALUES (%s,%s,%s)",
            (name, email, course)
        )

        db.commit()
        cursor.close()
        db.close()

        flash("Student added successfully!")
        return redirect(url_for("index"))

    return render_template("add_student.html")

# Edit student
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):

    db = get_db()
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":

        name = request.form["name"].strip()
        email = request.form["email"].strip()
        course = request.form["course"].strip()

        cursor.execute(
            "UPDATE students SET name=%s, email=%s, course=%s WHERE id=%s",
            (name, email, course, id)
        )

        db.commit()
        cursor.close()
        db.close()

        flash("Student updated successfully!")
        return redirect(url_for("index"))

    cursor.execute("SELECT * FROM students WHERE id=%s", (id,))
    student = cursor.fetchone()

    cursor.close()
    db.close()

    if student is None:
        db.close()
        return "Student not found", 404

    db.close()
    return render_template("edit_student.html", student=student)

# Delete student
@app.route("/delete/<int:id>", methods=["POST"])
def delete_student(id):

    db = get_db()
    cursor = db.cursor()

    cursor.execute("DELETE FROM students WHERE id=%s", (id,))
    db.commit()

    cursor.close()
    db.close()

    flash("Student deleted successfully!")
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
