from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views import View


def home(request):
    return render(request, "practice_app/home.html")


def hello(request):
    return HttpResponse("Hello, Django!")


def about(request):
    context = {
        "title": "About Page",
        "description": "This page is rendered using Django's render() function.",
    }
    return render(request, "practice_app/about.html", context)


def greet(request, name):
    return render(request, "practice_app/greeting.html", {"name": name})


def user_detail(request, user_id):
    return HttpResponse(f"User ID: {user_id}")


def search(request):
    query = request.GET.get("q", "nothing")
    return HttpResponse(f"You searched for: {query}")


def json_data(request):
    data = {"message": "Hello from JsonResponse", "status": "ok"}
    return JsonResponse(data)


def go_home(request):
    return redirect("practice:home")


class SimpleCBV(View):
    def get(self, request):
        return HttpResponse("Hello from a basic Class-Based View!")
