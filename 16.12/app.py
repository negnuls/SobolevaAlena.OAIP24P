
from flask import Flask, render_template, request, redirect, flash
import sqlite3
app = Flask(__name__)
app.secret_key = "change-this-key"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/result", methods=["POST"])
def result():
    name = request.form["username"].strip()
    age_text = request.form["age"]
    direction = request.form["direction"]
    goal = request.form["goal"].strip()

    if not name:
        return render_template("index.html", error="Введите имя.")

    if len(goal) < 5:
        return render_template(
            "index.html",
            error="Цель должна содержать минимум 5 символов."
        )

    try:
        age = int(age_text)
    except ValueError:
        return render_template(
            "index.html",
            error="Возраст должен быть числом."
        )

    if age < 14 or age > 100:
        return render_template(
            "index.html",
            error="Возраст должен быть от 14 до 100 лет."
        )

    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO applications (name, age, direction, goal) VALUES (?, ?, ?, ?)",
        (name, age, direction, goal)
    )

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        name=name,
        age=age,
        direction=direction,
        goal=goal
    )

@app.route("/applications")
def show_applications():
    search = request.args.get("search", "").strip()
    direction = request.args.get("direction", "")
    sort = request.args.get("sort", "new")
    age_filter = request.args.get("age_filter", "")

    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    sql = "SELECT * FROM applications WHERE 1=1"
    params = []

    if search:
        sql += " AND name LIKE ?"
        params.append("%" + search + "%")

    if direction:
        sql += " AND direction = ?"
        params.append(direction)

    if age_filter == "under18":
        sql += " AND age < 18"
    elif age_filter == "18plus":
        sql += " AND age >= 18"

    if sort == "old":
        sql += " ORDER BY id ASC"
    else:
        sql += " ORDER BY id DESC"

    cursor.execute(sql, params)
    applications = cursor.fetchall()
    conn.close()

    total = len(applications)

    if total > 0:
        average_age = round(
            sum(item["age"] for item in applications) / total, 1
        )
    else:
        average_age = None

    return render_template(
        "applications.html",
        applications=applications,
        search=search,
        direction=direction,
        sort=sort,
        age_filter=age_filter,
        total=total,
        average_age=average_age
    )

def init_db():
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            direction TEXT NOT NULL,
            goal TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()

@app.route("/delete/<int:application_id>", methods=["POST"])
def delete_application(application_id):
    conn = sqlite3.connect("applications.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM applications WHERE id = ?",
        (application_id,)
    )

    conn.commit()
    conn.close()
    flash("Заявка успешно удалена!")

    return redirect("/applications")

@app.route("/edit/<int:application_id>", methods=["GET", "POST"])
def edit_application(application_id):
    conn = sqlite3.connect("applications.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["username"].strip()
        age = request.form["age"]
        direction = request.form["direction"]
        goal = request.form["goal"].strip()

        if not name:
            flash("Введите имя!")
            return redirect(f"/edit/{application_id}")

        try:
            age = int(age)
        except ValueError:
            flash("Возраст должен быть числом!")
            return redirect(f"/edit/{application_id}")

        if age < 14 or age > 100:
            flash("Возраст должен быть от 14 до 100 лет!")
            return redirect(f"/edit/{application_id}")

        if len(goal) < 5:
            flash("Цель должна содержать минимум 5 символов!")
            return redirect(f"/edit/{application_id}")

        cursor.execute(
            """UPDATE applications
               SET name = ?, age = ?, direction = ?, goal = ?
               WHERE id = ?""",
            (name, age, direction, goal, application_id)
        )

        conn.commit()
        conn.close()
        flash("Заявка успешно обновлена!")

        return redirect("/applications")

    cursor.execute(
        "SELECT * FROM applications WHERE id = ?",
        (application_id,)
    )

    application = cursor.fetchone()
    conn.close()

    if application is None:
        return "Заявка не найдена", 404

    return render_template("edit.html", application=application)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
