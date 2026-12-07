from django.urls import path

from . import views

app_name = 'library'

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('books/<int:pk>/', views.book_detail, name='book_detail'),
    path('books/new/', views.book_create, name='book_create'),
    path('books/<int:pk>/edit/', views.book_update, name='book_update'),
    path('api/authors/', views.AuthorListCreateAPIView.as_view(), name='api_author_list'),
    path('api/books/', views.BookListCreateAPIView.as_view(), name='api_book_list'),
    path('api/books/<int:pk>/', views.BookDetailAPIView.as_view(), name='api_book_detail'),
    path('api/quote/', views.book_quote_api_view, name='api_book_quote'),
]
