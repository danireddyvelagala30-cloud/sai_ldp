import json
from typing import Any

from django.contrib import messages
from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from students.models import Student


def _parse_payload(request: HttpRequest) -> dict[str, Any]:
    """Read request data from JSON body or form-encoded POST data."""
    if request.content_type == "application/json" and request.body:
        return json.loads(request.body)
    return request.POST.dict()


def _serialize_student(student: Student) -> dict[str, Any]:
    return {
        "id": student.id,
        "name": student.name,
        "email": student.email,
        "age": student.age,
    }


def _validate_student_fields(data: dict[str, Any]) -> tuple[str, str, int]:
    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip()
    age_raw = data.get("age", "")
    if not name or not email:
        raise ValueError("Name and email are required.")
    age = int(age_raw)
    if age < 0:
        raise ValueError("Age must be a positive number.")
    return name, email, age


@require_http_methods(["GET", "POST"])
def student_dashboard(request: HttpRequest) -> HttpResponse:
    """Render HTML CRUD page and handle Insert/Update form submissions."""
    editing_student = None
    form_error = None
    form_data: dict[str, Any] = {}

    if request.method == "POST":
        student_id = request.POST.get("student_id")
        if student_id:
            editing_student = get_object_or_404(Student, pk=student_id)

        form_data = {
            "name": request.POST.get("name", ""),
            "email": request.POST.get("email", ""),
            "age": request.POST.get("age", ""),
        }
        try:
            name, email, age = _validate_student_fields(form_data)
            if editing_student:
                editing_student.name = name
                editing_student.email = email
                editing_student.age = age
                editing_student.save()
                messages.success(request, f"Updated {editing_student.name}.")
            else:
                created_student = Student.objects.create(name=name, email=email, age=age)
                messages.success(request, f"Added {created_student.name}.")
            return redirect("home")
        except (ValueError, TypeError) as exc:
            form_error = str(exc) if str(exc) else "Please enter valid student details."
        except IntegrityError:
            form_error = "A student with this email already exists."
    else:
        edit_id = request.GET.get("edit")
        if edit_id:
            editing_student = get_object_or_404(Student, pk=edit_id)
            form_data = {
                "name": editing_student.name,
                "email": editing_student.email,
                "age": editing_student.age,
            }

    query = request.GET.get("q", "").strip()
    students = Student.objects.order_by("id")
    if query:
        students = students.filter(Q(name__icontains=query) | Q(email__icontains=query))

    return render(
        request,
        "students/dashboard.html",
        {
            "students": students,
            "editing_student": editing_student,
            "form_data": form_data,
            "form_error": form_error,
            "query": query,
        },
    )


@require_POST
def student_ui_delete(request: HttpRequest, pk: int) -> HttpResponse:
    """Delete a student from the HTML UI and redirect back."""
    student = get_object_or_404(Student, pk=pk)
    name = student.name
    student.delete()
    messages.success(request, f"Deleted {name}.")
    return redirect("home")


@require_GET
def student_list(request: HttpRequest) -> JsonResponse:
    """List all students."""
    students = [_serialize_student(s) for s in Student.objects.order_by("id")]
    return JsonResponse({"students": students})


@require_POST
def student_create(request: HttpRequest) -> JsonResponse:
    """Insert a new student."""
    data = _parse_payload(request)
    try:
        name, email, age = _validate_student_fields(data)
        student = Student.objects.create(name=name, email=email, age=age)
    except (KeyError, ValueError, TypeError):
        return JsonResponse({"error": "Valid name, email, and age are required."}, status=400)
    except IntegrityError:
        return JsonResponse({"error": "A student with this email already exists."}, status=400)

    return JsonResponse(_serialize_student(student), status=201)


@require_http_methods(["POST", "PATCH", "PUT"])
def student_update(request: HttpRequest, pk: int) -> JsonResponse:
    """Update an existing student."""
    student = get_object_or_404(Student, pk=pk)
    data = _parse_payload(request)

    if "name" in data:
        student.name = data["name"]
    if "email" in data:
        student.email = data["email"]
    if "age" in data:
        try:
            student.age = int(data["age"])
        except (ValueError, TypeError):
            return JsonResponse({"error": "age must be an integer."}, status=400)

    try:
        student.save()
    except IntegrityError:
        return JsonResponse({"error": "A student with this email already exists."}, status=400)

    return JsonResponse(_serialize_student(student))


@require_http_methods(["POST", "DELETE"])
def student_delete(request: HttpRequest, pk: int) -> JsonResponse:
    """Delete an existing student."""
    student = get_object_or_404(Student, pk=pk)
    student.delete()
    return JsonResponse({"deleted": pk})
