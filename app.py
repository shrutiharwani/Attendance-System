from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///attendance.db'
db = SQLAlchemy(app)

# Models
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_no = db.Column(db.String(20), unique=True, nullable=False)

class Attendance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    date = db.Column(db.Date, default=datetime.today)
    status = db.Column(db.String(20), default="Absent")
    time = db.Column(db.Time, default=datetime.now().time)
    student = db.relationship('Student')

# ---------------- Routes ---------------- #

@app.route('/')
def dashboard():
    return render_template("dashboard.html")

@app.route('/add-student', methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"]
        roll_no = request.form["roll_no"]
        if Student.query.filter_by(roll_no=roll_no).first():
            flash("⚠️ Roll No already exists!", "danger")
        else:
            db.session.add(Student(name=name, roll_no=roll_no))
            db.session.commit()
            flash("✅ Student added successfully!", "success")
            return redirect(url_for("view_students"))
    return render_template("add_student.html")

@app.route('/students')
def view_students():
    students = Student.query.all()
    today = datetime.today().date()
    attendance_dict = {}
    for student in students:
        record = Attendance.query.filter_by(student_id=student.id, date=today).first()
        if record:
            attendance_dict[student.id] = record
        else:
            attendance_dict[student.id] = Attendance(student_id=student.id, status="Absent", date=today)
    return render_template("students.html", students=students, attendance_dict=attendance_dict, today=today)

@app.route("/mark/<int:student_id>/<status>")
def mark_attendance(student_id, status):
    today = datetime.today().date()
    record = Attendance.query.filter_by(student_id=student_id, date=today).first()
    if record:
        record.status = status
        record.time = datetime.now().time()
    else:
        record = Attendance(student_id=student_id, status=status, date=today, time=datetime.now().time())
        db.session.add(record)
    db.session.commit()
    flash(f"✔ Attendance updated!", "success")
    return redirect(url_for("view_students"))

@app.route('/report')
def report():
    # Fetch all attendance records and join with Student
    records = db.session.query(Attendance).join(Student).order_by(Attendance.date.desc()).all()
    return render_template("report.html", records=records)
                                


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
