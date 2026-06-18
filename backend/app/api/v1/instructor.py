from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_role
from app.constants.enums import UserRole
from app.core.database import get_db
from app.exceptions.course import CourseNotFoundException, CoursePermissionException
from app.models.course import Course
from app.models.user import User
from app.schemas.course import CourseResponse
from app.schemas.enrollment import StudentProgressResponse
from app.services.course_service import CourseService
from app.services.enrollment_service import EnrollmentService

router = APIRouter(prefix="/instructor", tags=["instructor"])


@router.get("/courses", response_model=list[CourseResponse])
def instructor_courses(user: User = Depends(require_role(UserRole.INSTRUCTOR, UserRole.ADMIN)), db: Session = Depends(get_db)):
    return CourseService.instructor_courses(db, user)


@router.get("/courses/{course_id}/students", response_model=list[StudentProgressResponse])
def course_students(course_id: int, user: User = Depends(require_role(UserRole.INSTRUCTOR, UserRole.ADMIN)), db: Session = Depends(get_db)):
    course = db.get(Course, course_id)
    if not course:
        raise CourseNotFoundException()
    if user.role != UserRole.ADMIN and course.instructor_id != user.id:
        raise CoursePermissionException()
    return EnrollmentService.list_course_students(db, course_id)
