import json
import os
from abc import ABC, abstractmethod
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
FILE = "students.json"

class Person(ABC):
    def __init__(self, name, age):
        self._name = name
        self._age = age
    @property
    def name(self):
        return self._name
    @name.setter
    def name(self, value):
        self._name = value
    @abstractmethod
    def display_info(self):
        pass

class Student(Person):
    def __init__(self, name, age, roll, course):
        Person.__init__(self, name, age)
        self.roll = roll
        self.course = course
    def display_info(self):
        return f"{self.roll} | {self._name} | {self._age} | {self.course}"
    def to_dict(self):
        return {"name": self._name, "age": self._age, "roll": self.roll, "course": self.course}

class Teacher(Person):
    def __init__(self, name, age, subject):
        Person.__init__(self, name, age)
        self.subject = subject
    def display_info(self):
        return f"{self._name} | {self._age} | {self.subject}"

class TeachingAssistant(Student, Teacher):
    def __init__(self, name, age, roll, course, subject):
        Student.__init__(self, name, age, roll, course)
        self.subject = subject
    def display_info(self):
        return f"{self.roll} | {self._name} | TA | {self.course} | {self.subject}"

class StudentManager:
    def __init__(self):
        self.students = self.load()
    def load(self):
        if not os.path.exists(FILE):
            return []
        with open(FILE) as f:
            data = json.load(f)
        return [Student(d["name"], d["age"], d["roll"], d["course"]) for d in data]
    def save(self):
        with open(FILE, "w") as f:
            json.dump([s.to_dict() for s in self.students], f, indent=2)
    def add(self, student):
        self.students.append(student)
        self.save()
    def delete(self, roll):
        self.students = [s for s in self.students if s.roll != roll]
        self.save()
    def search(self, roll):
        for s in self.students:
            if s.roll == roll:
                return s
        return None

manager = StudentManager()

PAGE = """
<h2>Student Management System</h2>
<form action="/add" method="post">
<input name="name" placeholder="Name" required>
<input name="age" placeholder="Age" required>
<input name="roll" placeholder="Roll No" required>
<input name="course" placeholder="Course" required>
<button>Add Student</button>
</form>
<form action="/search" method="get">
<input name="roll" placeholder="Search by Roll No">
<button>Search</button>
</form>
<table border="1">
<tr><th>Roll</th><th>Name</th><th>Age</th><th>Course</th><th>Action</th></tr>
{{ rows|safe }}
</table>
"""

@app.route("/")
def home():
    rows = ""
    for s in manager.students:
        rows += f"<tr><td>{s.roll}</td><td>{s.name}</td><td>{s._age}</td><td>{s.course}</td><td><a href='/delete/{s.roll}'>Delete</a></td></tr>"
    return render_template_string(PAGE, rows=rows)

@app.route("/add", methods=["POST"])
def add():
    manager.add(Student(request.form["name"], request.form["age"], request.form["roll"], request.form["course"]))
    return redirect("/")

@app.route("/delete/<roll>")
def delete(roll):
    manager.delete(roll)
    return redirect("/")

@app.route("/search")
def search():
    found = manager.search(request.args.get("roll", ""))
    if found:
        rows = f"<tr><td>{found.roll}</td><td>{found.name}</td><td>{found._age}</td><td>{found.course}</td><td></td></tr>"
    else:
        rows = "<tr><td colspan='5'>Not found</td></tr>"
    return render_template_string(PAGE, rows=rows)

if __name__ == "__main__":
    app.run(debug=True)
