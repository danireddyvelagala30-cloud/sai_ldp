from django.contrib import admin

from .models import Author, Book, Genre


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'birth_date', 'created_at')
    search_fields = ('name', 'email')


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'isbn', 'pages', 'price', 'is_available', 'published_date')
    list_filter = ('is_available', 'genres', 'published_date')
    search_fields = ('title', 'isbn', 'author__name')
    filter_horizontal = ('genres',)
