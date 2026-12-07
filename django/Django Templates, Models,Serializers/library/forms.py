from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = [
            'title',
            'isbn',
            'author',
            'genres',
            'published_date',
            'pages',
            'price',
            'is_available',
            'summary',
        ]
        widgets = {
            'published_date': forms.DateInput(attrs={'type': 'date'}),
            'summary': forms.Textarea(attrs={'rows': 4}),
            'genres': forms.CheckboxSelectMultiple(),
        }
