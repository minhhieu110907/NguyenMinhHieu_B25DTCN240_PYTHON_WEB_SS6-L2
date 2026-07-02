from fastapi import FastAPI, HTTPException,Path
from pydantic import BaseModel,Field,EmailStr
from typing import Annotated,Optional


students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class studentSchema(BaseModel):
    code: Annotated[str,Field(...,min_length=5)]
    name: Annotated[str,Field(...,min_length=2)]
    email: EmailStr
    age: Annotated[int,Field(...,gt=0)]
    

app = FastAPI()

@app.get("/students")
def get_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    result = students

    if keyword:
        result = [
            s for s in students 
            if keyword.strip().lower() in s['email']
            or keyword.strip().lower() in s['name']
            or keyword.strip().lower() in s['code']
        ]

    if min_age is not None:
        result = [s for s in result if min_age <= s['age']]
            
    if max_age is not None:
        result = [s for s in result if max_age >= s['age']]

    return result 


@app.post("/students")
def create_students(student: studentSchema):
    std = next((s for s in students if student.code == s['code']))

    if std:
        raise HTTPException(
            status_code=409,
            detail="Code trùng"
        )
    

    new_id = max((s['id'] for s in students),default=0)+1

    students.append({
        "id": new_id,
        **student.model_dump()
    })

    return {
        "msg": "Thêm thành công sinh viên!",
        "data": students[-1]
    }

@app.get("/students{student_id}")
def get_students(student_id: Annotated[int,Path(gt=0)]):
    std = next((s for s in students if s['id'] == student_id),None)


    if not std:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy sinh viên!"
        )
    
    return {
        "msg": "Đã tìm thấy sinh viên",
        "data": std
    }


@app.put("/students{student_id}")
def get_students(student_id: Annotated[int,Path(gt=0)], student_update: studentSchema):
    std = next((s for s in students if s['id'] == student_id),None)


    if not std:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy sinh viên!"
        )
    duplicate = next(
    (
        s for s in students
        if s["code"] == student_update.code
        and s["id"] != student_id
    ),None
    )

    if duplicate:
        raise HTTPException(
            status_code=409,
            detail="Code đã tồn tại"
        )
    
    std.update(student_update.model_dump())

    return {
        "msg": "Đã cập nhật thành công sinh viên",
        "data": std
    }


@app.delete("/students{student_id}")
def get_students(student_id: Annotated[int,Path(gt=0)]):
    std = next((s for s in students if s['id'] == student_id),None)


    if not std:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy sinh viên!"
        )
    
    students.remove(std)


    return {
        "msg": "Đã xoá thành công sinh viên"
    }