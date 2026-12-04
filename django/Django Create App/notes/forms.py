from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']
        widgets = {
            'title': forms.TextInput(
                attrs={
                    'placeholder': 'e.g. Learn Django URL routing',
                    'maxlength': '120',
                    'autocomplete': 'off',
                }
            ),
            'content': forms.Textarea(
                attrs={
                    'rows': 3,
                    'placeholder': 'Optional details or practice notes...',
                }
            ),
        }

    def clean_title(self) -> str:
        title = self.cleaned_data.get('title', '').strip()
        if not title:
            raise forms.ValidationError('Please enter a non-empty title.')
        return title
