from django.contrib import messages
from django.db.models import Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.request import Request
from rest_framework.response import Response

from .forms import BookForm
from .models import Author, Book, Genre
from .serializers import (
    AuthorSerializer,
    BookOrderQuoteSerializer,
    BookReadSerializer,
    BookWriteSerializer,
)


def book_list(request: HttpRequest) -> HttpResponse:
    query = request.GET.get('q', '').strip()
    genre_slug = request.GET.get('genre', '').strip()

    books = Book.objects.select_related('author').prefetch_related('genres')
    if query:
        books = books.filter(
            Q(title__icontains=query) | Q(author__name__icontains=query)
        )
    if genre_slug:
        books = books.filter(genres__slug=genre_slug)

    context = {
        'books': books,
        'genres': Genre.objects.all(),
        'query': query,
        'selected_genre': genre_slug,
    }
    return render(request, 'library/book_list.html', context)


def book_detail(request: HttpRequest, pk: int) -> HttpResponse:
    book = get_object_or_404(
        Book.objects.select_related('author').prefetch_related('genres'),
        pk=pk,
    )
    return render(request, 'library/book_detail.html', {'book': book})


def book_create(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        form = BookForm(request.POST)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Created "{book.title}".')
            return redirect(book.get_absolute_url())
    else:
        form = BookForm()

    return render(
        request,
        'library/book_form.html',
        {'form': form, 'page_heading': 'Add New Book'},
    )


def book_update(request: HttpRequest, pk: int) -> HttpResponse:
    book = get_object_or_404(Book, pk=pk)
    if request.method == 'POST':
        form = BookForm(request.POST, instance=book)
        if form.is_valid():
            book = form.save()
            messages.success(request, f'Updated "{book.title}".')
            return redirect(book.get_absolute_url())
    else:
        form = BookForm(instance=book)

    return render(
        request,
        'library/book_form.html',
        {'form': form, 'book': book, 'page_heading': f'Edit: {book.title}'},
    )


class AuthorListCreateAPIView(generics.ListCreateAPIView):
    queryset = Author.objects.prefetch_related('books')
    serializer_class = AuthorSerializer


class BookListCreateAPIView(generics.ListCreateAPIView):
    queryset = Book.objects.select_related('author').prefetch_related('genres')

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookWriteSerializer
        return BookReadSerializer


class BookDetailAPIView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Book.objects.select_related('author').prefetch_related('genres')

    def get_serializer_class(self):
        if self.request.method in ('PUT', 'PATCH'):
            return BookWriteSerializer
        return BookReadSerializer


@api_view(['POST'])
def book_quote_api_view(request: Request) -> Response:
    serializer = BookOrderQuoteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    return Response(serializer.build_quote(), status=status.HTTP_200_OK)
