from fastapi import FastAPI
from pymongo import MongoClient
from bson import ObjectId

app = FastAPI()

# 🔴 REPLACE THIS URI WITH YOUR MONGODB URI
MONGO_URI = "mongodb+srv://wisdomkagyan_db_user:gqbCoXr99sKOcXEw@cluster0.itxqujm.mongodb.net/?appName=Cluster0"

client = MongoClient(MONGO_URI)
db = client["course_db"]

admins = db["admins"]
courses = db["courses"]
students = db["students"]

# ---------------- ADMIN ----------------

@app.get("/admin/register")
def admin_register(email: str, password: str):
    if admins.find_one({"email": email}):
        return {"message": "Admin already exists"}
    admins.insert_one({"email": email, "password": password})
    return {"message": "Admin registered successfully"}

@app.get("/admin/login")
def admin_login(email: str, password: str):
    admin = admins.find_one({"email": email, "password": password})
    if not admin:
        return {"message": "Invalid credentials"}
    return {"message": "Admin login successful"}

# ---------------- TEACHER / COURSE ----------------

@app.get("/course/create")
def create_course(course_name: str, total_seats: int, guide_name: str):
    course = {
        "course_name": course_name,
        "total_seats": total_seats,
        "available_seats": total_seats,
        "guide_name": guide_name
    }
    result = courses.insert_one(course)
    return {"message": "Course created", "course_id": str(result.inserted_id)}

@app.get("/courses")
def get_all_courses():
    data = []
    for c in courses.find():
        c["_id"] = str(c["_id"])
        data.append(c)
    return data

# ---------------- STUDENT ----------------

@app.get("/student/register")
def student_register(email: str):
    if students.find_one({"email": email}):
        return {"message": "Student already exists"}
    students.insert_one({"email": email, "courses": []})
    return {"message": "Student registered"}

@app.get("/student/enroll")
def enroll_course(email: str, course_id: str):
    student = students.find_one({"email": email})
    if not student:
        return {"message": "Student not found"}

    course = courses.find_one({"_id": ObjectId(course_id)})
    if not course:
        return {"message": "Course not found"}

    if course["available_seats"] <= 0:
        return {"message": "No seats available"}

    if course_id in student["courses"]:
        return {"message": "Already enrolled"}

    students.update_one(
        {"email": email},
        {"$push": {"courses": course_id}}
    )

    courses.update_one(
        {"_id": ObjectId(course_id)},
        {"$inc": {"available_seats": -1}}
    )

    return {"message": "Enrolled successfully"}

@app.get("/student/unregister")
def unregister_course(email: str, course_id: str):
    student = students.find_one({"email": email})
    if not student or course_id not in student["courses"]:
        return {"message": "Enrollment not found"}

    students.update_one(
        {"email": email},
        {"$pull": {"courses": course_id}}
    )

    courses.update_one(
        {"_id": ObjectId(course_id)},
        {"$inc": {"available_seats": 1}}
    )

    return {"message": "Unregistered successfully"}

@app.get("/student/courses")
def student_courses(email: str):
    student = students.find_one({"email": email})
    if not student:
        return {"message": "Student not found"}

    enrolled = []
    for cid in student["courses"]:
        course = courses.find_one({"_id": ObjectId(cid)})
        if course:
            course["_id"] = str(course["_id"])
            enrolled.append(course)

    return enrolled
