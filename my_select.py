from sqlalchemy import func, desc
from database import SessionLocal
from models import Student, Grade, Subject, Teacher, Group

session = SessionLocal()


def select_1():
    return (
        session.query(Student.name, func.round(func.avg(Grade.grade), 2).label("avg_grade"))
        .select_from(Grade)
        .join(Student)
        .group_by(Student.id)
        .order_by(desc("avg_grade"))
        .limit(5)
        .all()
    )


def select_2(subject_id: int):
    return (
        session.query(Student.name, func.round(func.avg(Grade.grade), 2).label("avg_grade"))
        .join(Grade)
        .filter(Grade.subject_id == subject_id)
        .group_by(Student.id)
        .order_by(desc("avg_grade"))
        .first()
    )


def select_3(subject_id: int):
    return (
        session.query(Group.name, func.round(func.avg(Grade.grade), 2).label("avg_grade"))
        .select_from(Grade)
        .join(Student).join(Group)
        .filter(Grade.subject_id == subject_id)
        .group_by(Group.id)
        .all()
    )


def select_4():
    return session.query(func.round(func.avg(Grade.grade), 2)).scalar()


def select_5(teacher_id: int):
    return (
        session.query(Subject.name)
        .filter(Subject.teacher_id == teacher_id)
        .all()
    )


def select_6(group_id: int):
    return (
        session.query(Student.name)
        .filter(Student.group_id == group_id)
        .all()
    )


def select_7(group_id: int, subject_id: int):
    return (
        session.query(Student.name, Grade.grade)
        .join(Grade).join(Subject)
        .filter(Student.group_id == group_id, Grade.subject_id == subject_id)
        .all()
    )


def select_8(teacher_id: int):
    return (
        session.query(Teacher.name, func.round(func.avg(Grade.grade), 2).label("avg_grade"))
        .select_from(Grade)
        .join(Subject).join(Teacher)
        .filter(Subject.teacher_id == teacher_id)
        .group_by(Teacher.id)
        .first()
    )


def select_9(student_id: int):
    return (
        session.query(Subject.name)
        .join(Grade).join(Student)
        .filter(Student.id == student_id)
        .distinct()
        .all()
    )


def select_10(student_id: int, teacher_id: int):
    return (
        session.query(Subject.name)
        .join(Grade).join(Student).join(Teacher, Subject.teacher_id == Teacher.id)
        .filter(Student.id == student_id, Teacher.id == teacher_id)
        .distinct()
        .all()
    )


def select_11(teacher_id: int, student_id: int):
    return (
        session.query(Student.name, Teacher.name, func.round(func.avg(Grade.grade), 2).label("avg_grade"))
        .select_from(Grade)
        .join(Student).join(Subject).join(Teacher)
        .filter(Teacher.id == teacher_id, Student.id == student_id)
        .group_by(Student.id, Teacher.id)
        .first()
    )


def select_12(group_id: int, subject_id: int):
    last_date = (
        session.query(func.max(Grade.date))
        .join(Student)
        .filter(Student.group_id == group_id, Grade.subject_id == subject_id)
        .scalar()
    )

    return (
        session.query(Student.name, Grade.grade, Grade.date)
        .join(Grade)
        .filter(Student.group_id == group_id, Grade.subject_id == subject_id, Grade.date == last_date)
        .all()
    )
