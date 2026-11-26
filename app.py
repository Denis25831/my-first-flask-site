
from flask import Flask, render_template, request, redirect, flash, session
from flask_wtf.csrf import CSRFProtect
from waitress import serve
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
import secrets

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
csrf = CSRFProtect(app)
def create_db():
    conn = sqlite3.connect("users.db")

    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            age INTEGER NOT NULL,
            city TEXT NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL
        )
    """)


    conn.commit()
    conn.close()

@app.route("/")
def home():
    user_name = "Алексей"
    age = 25
    city = "Гомель"
    hobby = "Программирование"

    return render_template(
        "index.html",
        name=user_name,
        user_age=age,
        user_city=city,
        user_hobby=hobby
    )
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if not username or not password:
            return "Заполни все поля!"

        if len(password) < 8:
            return "Пароль должен содержать минимум 8 символов!"

        password_hash = generate_password_hash(password)

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        try:
            cursor.execute(
                "INSERT INTO accounts (username, password_hash) VALUES (?, ?)",
                (username, password_hash)
            )

            conn.commit()

        except sqlite3.IntegrityError:
            conn.close()
            return "Такой логин уже занят!"

        conn.close()

        return "Регистрация успешна!"

    return render_template("register.html")
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM accounts WHERE username = ?",
            (username,)
        )

        account = cursor.fetchone()

        conn.close()

        if account is None:
            return "Такой пользователь не зарегистрирован!"

        if check_password_hash(account[2], password):

            session["account_id"] = account[0]
            session["username"] = account[1]

            return redirect("/profile")

        return "Неправильный пароль!"

    return render_template("login.html")
@app.route("/profile")
def profile():

    if "account_id" not in session:
        return redirect("/login")

    username = session.get("username")
    account_id = session.get("account_id")

    return render_template(
    "profile.html",
    username=username,
    account_id=account_id
)
@app.route("/logout", methods=["POST"])
def logout():

    session.clear()

    return redirect("/login")
@app.route("/about")
def about():
    return render_template("about.html")

@app.route("/contacts")
def contacts():
    return render_template("contacts.html")
@app.route("/api/user")
def api_user():

    return {
        "username": "student",
        "age": 20,
        "city": "Gomel"
    }
    
@app.route("/api/users")
def api_users():

    city = request.args.get("city", "")
    age = request.args.get("age", "")
    if age and not age.isdigit():
        return {"error": "Возраст должен содержать только цифры"}, 400

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    if city and age:
        cursor.execute(
        "SELECT * FROM users WHERE city LIKE ? AND age = ?",
        (f"%{city}%", age)
    )
    elif city:
        cursor.execute(
        "SELECT * FROM users WHERE city LIKE ?",
        (f"%{city}%",)
    )
    elif age:
        cursor.execute(
        "SELECT * FROM users WHERE age = ?",
        (age,)
    )
    else:
        cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    conn.close()

    return {
        "users": users
    }
@app.route("/users")
def show_users():
    city = request.args.get("city", "")
    age = request.args.get("age", "")
    if age and age.isdigit():
     age = int(age)
    else:
     age = ""
    print("Ищем город:", city)
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

   
    # Получаем список пользователей

    if city and age:
        cursor.execute(
            "SELECT * FROM users WHERE city LIKE ? AND age = ? ORDER BY age DESC",
            (f"%{city}%", age)
        )
    elif city:
        cursor.execute(
            "SELECT * FROM users WHERE city LIKE ? ORDER BY age ASC",
            (f"%{city}%",)
        )
    elif age:
        cursor.execute(
            "SELECT * FROM users WHERE age = ? ORDER BY username ASC",
            (age,)
        )
    else:
        cursor.execute("SELECT * FROM users ORDER BY username ASC")

    users_list = cursor.fetchall()


    # Считаем количество пользователей
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # Считаем средний возраст
    cursor.execute("SELECT AVG(age) FROM users")
    average_age = cursor.fetchone()[0]

    if average_age is not None:
        average_age = round(average_age, 2)

    # Находим максимальный возраст
    cursor.execute("SELECT MAX(age) FROM users")
    max_age = cursor.fetchone()[0]
    cursor.execute("""
    SELECT city, COUNT(*)
    FROM users
    GROUP BY city
""")

    city_stats = cursor.fetchall()

    conn.close()

    return render_template(
        "users.html",
        users=users_list,
        total_users=total_users,
        average_age=average_age,
        max_age=max_age,
        city_stats=city_stats
    )

@app.route("/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE id = ?",
        (user_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/users")

@app.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):

    if request.method == "POST":
        username = request.form.get("username")
        age = request.form.get("age")
        city = request.form.get("city")

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE users SET username = ?, age = ?, city = ? WHERE id = ?",
            (username, age, city, user_id)
        )

        conn.commit()
        conn.close()

        return redirect("/users")

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE id = ?",
        (user_id,)
    )

    user = cursor.fetchone()

    conn.close()

    return render_template("edit.html", user=user)

@app.route("/greeting", methods=["POST"])
def greeting():
    username = request.form.get("username", "").strip()
    age = request.form.get("age", "").strip()
    city = request.form.get("city", "").strip()

    if not username or not age or not city:
        flash("Заполни все поля")
        return redirect("/")

    if not age.isdigit():
        flash("Возраст должен содержать только цифры!")
        return redirect("/")

    age = int(age)

    if age < 1 or age > 120:
        flash("Возраст должен быть от 1 до 120 лет!")
        return redirect("/")

    # Сохраняем анкету в базу данных
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO users (username, age, city) VALUES (?, ?, ?)",
        (username, age, city)
    )

    conn.commit()
    conn.close()

    # Показываем результат
    return render_template(
        "result.html",
        username=username,
        age=age,
        city=city
    )


if __name__ == "__main__":
    create_db()
    print("Запускаем Waitress...")
    serve(app, host="127.0.0.1", port=5000)
