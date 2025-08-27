import random
from faker import Faker
from faker.providers import BaseProvider
from database import engine, SessionLocal
from models import Base, Student, Group, Teacher, Subject, Grade

fake = Faker("en_US")


class GroupProvider(BaseProvider):
    def group_name(self) -> str:
        return random.choice(["Group A", "Group B", "Group C"])


class SubjectProvider(BaseProvider):
    def subject_name(self) -> str:
        return random.choice(
            ["Math", "Physics", "Chemistry", "History", "Programming", "English", "Biology", "Philosophy"]
        )


fake.add_provider(GroupProvider)
fake.add_provider(SubjectProvider)

Base.metadata.create_all(engine)
session = SessionLocal()

groups = [Group(name=fake.unique.group_name()) for _ in range(3)]
session.add_all(groups)

teachers = [Teacher(name=fake.name()) for _ in range(random.randint(3, 5))]
session.add_all(teachers)

subjects = [
    Subject(name=fake.unique.subject_name(), teacher=random.choice(teachers))
    for _ in range(random.randint(5, 8))
]
session.add_all(subjects)

students = [Student(name=fake.name(), group=random.choice(groups)) for _ in range(random.randint(30, 50))]
session.add_all(students)

session.commit()

for student in students:
    for subject in subjects:
        for _ in range(random.randint(1, 20)):
            grade = Grade(
                grade=random.randint(1, 12),
                student=student,
                subject=subject,
                date=fake.date_time_this_year()
            )
            session.add(grade)

session.commit()
session.close()
