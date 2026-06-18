from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.schemas.course import CourseResponse


class EnrollmentResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    enrolled_at: datetime
    progress: float
    last_access_at: datetime
    course: CourseResponse | None = None

    model_config = {"from_attributes": True}


class LessonProgressCreate(BaseModel):
    lesson_id: int
    score: int | None = None


class ProgressResponse(BaseModel):
    enrollment_id: int
    course_id: int
    progress: float
    completed_lessons: int
    total_lessons: int


class StudentProgressResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    enrolled_at: datetime
    progress: float
    last_access_at: datetime
    completed_lessons: int
    total_lessons: int

    model_config = {"from_attributes": True}
