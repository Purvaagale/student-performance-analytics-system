from flask import Flask, render_template, request, redirect, session, flash
import sqlite3

from flask import make_response

from reportlab.pdfgen import canvas

from io import BytesIO

connection = sqlite3.connect('students.db')

cursor = connection.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS students (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,

    roll INTEGER,

    python_marks INTEGER,

    java_marks INTEGER,

    dbms_marks INTEGER,

    statistics_marks INTEGER,

    activity_score INTEGER,

    attendance INTEGER

)
''')

connection.commit()

connection.close()

app = Flask(__name__)
app.secret_key = 'studentanalytics'

@app.route('/', methods=['GET', 'POST'])
def home():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        if username == 'admin' and password == 'admin123':

            session['user'] = username

            return redirect('/dashboard')

        else:

            return render_template(
                'index.html',
                error='Invalid Username or Password'
            )

    return render_template('index.html')


@app.route('/dashboard')
def dashboard():

    if 'user' not in session:

        return redirect('/')

    connection = sqlite3.connect('students.db')

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    subjects = ['Python', 'Java', 'DBMS', 'Statistics']

    python_total = 0
    java_total = 0
    dbms_total = 0
    statistics_total = 0

    for student in students:

        python_total += student[3]

        java_total += student[4]

        dbms_total += student[5]

        statistics_total += student[6]

    total_students = len(students)

    if total_students > 0:

        python_avg = round(python_total / total_students, 2)

        java_avg = round(java_total / total_students, 2)

        dbms_avg = round(dbms_total / total_students, 2)

        statistics_avg = round(statistics_total / total_students, 2)

    else:

        python_avg = 0
        java_avg = 0
        dbms_avg = 0
        statistics_avg = 0

    subject_marks = [

        python_avg,
        java_avg,
        dbms_avg,
        statistics_avg

    ]

    total_marks = (
        python_total +
        java_total +
        dbms_total +
        statistics_total
    )

    pass_count = 0

    excellent_count = 0

    good_count = 0

    average_count = 0

    needs_improvement_count = 0

    for student in students:

        average_student_marks = (

            student[3] +
            student[4] +
            student[5] +
            student[6]

        ) / 4

        if average_student_marks >= 40:

            pass_count += 1

        if average_student_marks >= 85:

            excellent_count += 1

        elif average_student_marks >= 70:

            good_count += 1

        elif average_student_marks >= 50:

            average_count += 1

        else:

            needs_improvement_count += 1

    overall_total = 0

    total_subjects = 0

    for student in students:

        overall_total += (

            student[3] +
            student[4] +
            student[5] +
            student[6]

        )

        total_subjects += 4

    if total_subjects > 0:

        average_marks = round(
            overall_total / total_subjects,
            2
        )

        pass_percentage = round(
            (pass_count / total_students) * 100,
            2
        )

    else:

        average_marks = 0

        pass_percentage = 0

    connection.close()

    return render_template(

        'dashboard.html',

        students=students,

        subjects=subjects,

        subject_marks=subject_marks,

        excellent_count=excellent_count,

        good_count=good_count,

        average_count=average_count,

        needs_improvement_count=needs_improvement_count,

        total_students=total_students,

        average_marks=average_marks,

        pass_percentage=pass_percentage

    )
@app.route('/add-student', methods=['GET', 'POST'])
def add_student():

    if request.method == 'POST':

        name = request.form['name']

        roll = request.form['roll']

        python_marks = request.form['python_marks']

        java_marks = request.form['java_marks']

        dbms_marks = request.form['dbms_marks']

        statistics_marks = request.form['statistics_marks']

        activity_score = request.form['activity_score']

        attendance = request.form['attendance']

        connection = sqlite3.connect('students.db')

        cursor = connection.cursor()

        cursor.execute(

            '''
            INSERT INTO students (

                name,
                roll,
                python_marks,
                java_marks,
                dbms_marks,
                statistics_marks,
                activity_score,
                attendance

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''',

            (
                name,
                roll,
                python_marks,
                java_marks,
                dbms_marks,
                statistics_marks,
                activity_score,
                attendance
            )

        )

        connection.commit()

        connection.close()

        return redirect('/dashboard')

    return render_template('add_student.html')
@app.route('/student/<int:id>')
def student_profile(id):

    connection = sqlite3.connect('students.db')

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()

    connection.close()

    return render_template(
        'student_profile.html',
        student=student
    )
@app.route('/edit-student/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    connection = sqlite3.connect('students.db')

    cursor = connection.cursor()

    if request.method == 'POST':

        name = request.form['name']

        roll = request.form['roll']

        python_marks = request.form['python_marks']

        java_marks = request.form['java_marks']

        dbms_marks = request.form['dbms_marks']

        statistics_marks = request.form['statistics_marks']

        activity_score = request.form['activity_score']

        attendance = request.form['attendance']

        cursor.execute(

            '''
            UPDATE students

            SET

                name = ?,
                roll = ?,
                python_marks = ?,
                java_marks = ?,
                dbms_marks = ?,
                statistics_marks = ?,
                activity_score = ?,
                attendance = ?

            WHERE id = ?
            ''',

            (
                name,
                roll,
                python_marks,
                java_marks,
                dbms_marks,
                statistics_marks,
                activity_score,
                attendance,
                id
            )

        )

        connection.commit()

        connection.close()

        return redirect('/dashboard')

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()

    connection.close()

    return render_template(
        'edit_student.html',
        student=student
    )
@app.route('/download-report/<int:id>')
def download_report(id):

    connection = sqlite3.connect('students.db')

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    )

    student = cursor.fetchone()

    connection.close()

    buffer = BytesIO()

    pdf = canvas.Canvas(buffer)

    pdf.setTitle("Student Report")

    pdf.drawString(200, 800, "Student Performance Report")

    pdf.drawString(100, 750, f"Name: {student[1]}")

    pdf.drawString(100, 720, f"Roll Number: {student[2]}")

    pdf.drawString(100, 690, f"Python Marks: {student[3]}")

    pdf.drawString(100, 660, f"Java Marks: {student[4]}")

    pdf.drawString(100, 630, f"DBMS Marks: {student[5]}")

    pdf.drawString(100, 600, f"Statistics Marks: {student[6]}")

    pdf.drawString(100, 570, f"Activity Score: {student[7]}")

    pdf.drawString(100, 540, f"Attendance: {student[8]}%")

    pdf.save()

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers['Content-Type'] = 'application/pdf'

    response.headers['Content-Disposition'] = (
        f'attachment; filename={student[1]}_Report.pdf'
    )

    return response
@app.route('/delete-student/<int:id>')
def delete_student(id):

    connection = sqlite3.connect('students.db')

    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    connection.commit()

    connection.close()

    flash('Student deleted successfully!')

    return redirect('/dashboard')

@app.route('/logout')
def logout():

    session.pop('user', None)

    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)