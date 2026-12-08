"""
Practice scripts for Django ORM: Insert, Update, and Delete data.

Run inside Django shell:
    python manage.py shell
Then import and call `run_crud_practice()` (or copy-paste individual blocks).
"""

from students.models import Student


def insert_examples() -> None:
    """1. INSERT DATA"""
    s1 = Student(name="Alice", email="alice@example.com", age=20)
    s1.save()

    s2 = Student.objects.create(name="Bob", email="bob@example.com", age=22)

    Student.objects.bulk_create(
        [
            Student(name="Charlie", email="charlie@example.com", age=21),
            Student(name="Diana", email="diana@example.com", age=23),
        ]
    )

    student, created = Student.objects.get_or_create(
        email="eve@example.com",
        defaults={"name": "Eve", "age": 19},
    )
    print(f"Inserted: {s1}, {s2}, Eve created={created} ({student})")


def update_examples() -> None:
    """2. UPDATE DATA"""
    alice = Student.objects.get(email="alice@example.com")
    alice.age = 21
    alice.save(update_fields=["age"])

    updated_count = Student.objects.filter(age__lt=21).update(age=21)
    print(f"Bulk updated rows: {updated_count}")

    bob, created = Student.objects.update_or_create(
        email="bob@example.com",
        defaults={"name": "Bob Updated", "age": 24},
    )
    print(f"Updated Bob (created={created}): {bob}")


def delete_examples() -> None:
    """3. DELETE DATA"""
    charlie = Student.objects.get(email="charlie@example.com")
    charlie.delete()

    deleted_count, details = Student.objects.filter(name="Diana").delete()
    print(f"Deleted count={deleted_count}, details={details}")


def run_crud_practice() -> None:
    insert_examples()
    update_examples()
    delete_examples()
    print("Remaining students:", list(Student.objects.values("id", "name", "email", "age")))
