from flask import Flask, render_template, request, redirect, make_response
import pymysql

pymysql.install_as_MySQLdb()

from flask_mysqldb import MySQL
import config
import csv
import io

app = Flask(__name__)
app.config["MYSQL_HOST"] = config.MYSQL_HOST
app.config["MYSQL_USER"] = config.MYSQL_USER
app.config["MYSQL_PASSWORD"] = config.MYSQL_PASSWORD
app.config["MYSQL_DB"] = config.MYSQL_DB
app.config["MYSQL_PORT"] = config.MYSQL_PORT
print("HOST:", config.MYSQL_HOST)
print("PORT:", config.MYSQL_PORT)
print("USER:", config.MYSQL_USER)
print("DB:", config.MYSQL_DB)
print("PASSWORD:", config.MYSQL_PASSWORD)

mysql = MySQL(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        cursor = mysql.connection.cursor()
        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cursor.fetchone()
        cursor.close()

        if user:
            return render_template("dashboard.html")
        else:
            return "Invalid Email or Password"

    return render_template("login.html")
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        fullname = request.form["fullname"]
        email = request.form["email"]
        password = request.form["password"]

        cursor = mysql.connection.cursor()
        cursor.execute(
            "INSERT INTO users(fullname, email, password) VALUES(%s, %s, %s)",
            (fullname, email, password)
        )
        mysql.connection.commit()
        cursor.close()

        return redirect("/login")

    return render_template("register.html")
@app.route("/predict", methods=["POST"])
def predict():

    # Get data from form
    name = request.form["name"]
    cgpa = float(request.form["cgpa"])
    skill = request.form["skill"]

    # Career Prediction
    if skill == "Python":
        career = "Python Developer"
    elif skill == "Java":
        career = "Java Developer"
    elif skill == "SQL":
        career = "Data Analyst"
    elif skill == "Web Development":
        career = "Web Developer"
    else:
        career = "Software Engineer"

    # Career Details
    if career == "Data Analyst":
        skills = ["SQL", "Power BI", "Python", "Excel"]
        salary = "₹4 - ₹8 LPA"
        score = "92%"
        course = "Google Data Analytics Professional Certificate"
        tip = "Practice SQL, Power BI, Excel and build dashboard projects."

    elif career == "Python Developer":
        skills = ["Python", "Flask", "Django", "MySQL"]
        salary = "₹4 - ₹9 LPA"
        score = "90%"
        course = "Python for Everybody"
        tip = "Build Flask projects and strengthen Python fundamentals."

    elif career == "Java Developer":
        skills = ["Java", "Spring Boot", "MySQL", "Git"]
        salary = "₹4 - ₹9 LPA"
        score = "89%"
        course = "Spring Boot Fundamentals"
        tip = "Learn Core Java, Spring Boot and REST APIs."

    elif career == "Web Developer":
        skills = ["HTML", "CSS", "JavaScript", "Flask"]
        salary = "₹3 - ₹7 LPA"
        score = "88%"
        course = "Responsive Web Design"
        tip = "Practice HTML, CSS, JavaScript and responsive websites."

    else:
        skills = ["Programming", "Problem Solving"]
        salary = "₹3 - ₹6 LPA"
        score = "80%"
        course = "Introduction to Programming"
        tip = "Improve programming fundamentals and problem solving."

    # Save prediction to database
    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        INSERT INTO predictions (name, cgpa, skill, career, score)
        VALUES (%s, %s, %s, %s, %s)
        """,
        (name, cgpa, skill, career, score)
    )

    mysql.connection.commit()
    cursor.close()

    # Show result page
    return render_template(
        "result.html",
        name=name,
        career=career,
        cgpa=cgpa,
        skills=skills,
        salary=salary,
        score=score,
        course=course,
        tip=tip
    )
@app.route("/history")
def history():

    search = request.args.get("search", "").strip()
    print("Search:", search)

    cursor = mysql.connection.cursor()

    if search != "":
        keyword = "%" + search + "%"

        cursor.execute(
            """
            SELECT id, name, skill, career, score, created_at
            FROM predictions
            WHERE name LIKE %s
               OR skill LIKE %s
               OR career LIKE %s
            ORDER BY id DESC
            """,
            (keyword, keyword, keyword)
        )
    else:
        cursor.execute(
            """
            SELECT id, name, skill, career, score, created_at
            FROM predictions
            ORDER BY id DESC
            """
        )

    data = cursor.fetchall()

    cursor.close()

    return render_template(
        "history.html",
        data=data,
        search=search
    )
@app.route("/export")
def export():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT id, name, skill, career, score, created_at
        FROM predictions
        ORDER BY id DESC
    """)

    data = cursor.fetchall()
    cursor.close()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Name",
        "Skill",
        "Career",
        "Score",
        "Date & Time"
    ])

    for row in data:
        writer.writerow(row)

    response = make_response(output.getvalue())

    response.headers["Content-Disposition"] = "attachment; filename=prediction_history.csv"
    response.headers["Content-type"] = "text/csv"

    return response
@app.route("/dashboard")
def dashboard():

    cursor = mysql.connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM predictions")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE career='Python Developer'")
    python_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE career='Java Developer'")
    java_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE career='Data Analyst'")
    data_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM predictions WHERE career='Web Developer'")
    web_count = cursor.fetchone()[0]

    cursor.close()

    return render_template(
        "dashboard.html",
        total=total,
        python_count=python_count,
        java_count=java_count,
        data_count=data_count,
        web_count=web_count
    )
@app.route("/delete/<int:id>")
def delete(id):
    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM predictions WHERE id = %s",
        (id,)
    )

    mysql.connection.commit()
    cursor.close()

    return redirect("/history")


if __name__ == "__main__":
    app.run(debug=True)
