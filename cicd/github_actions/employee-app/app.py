from flask import Flask, render_template, request, redirect, url_for
import database
import settings

app = Flask(__name__)


@app.route("/")
def index():
    employees = database.get_all_employees()
    return render_template("index.html", employees=employees)


@app.route("/add", methods=["POST"])
def add_employee():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    department = request.form.get("department", "").strip()

    if not name or not email or not department:
        return "All fields are required", 400

    database.add_employee(name, email, department)
    return redirect(url_for("index"))


@app.route("/delete/<int:employee_id>", methods=["POST"])
def delete_employee(employee_id):
    database.delete_employee(employee_id)
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    database.init_db()
    app.run(
        host=settings.HOST,
        port=settings.PORT,
        debug=settings.DEBUG
    )
