from django.contrib import messages
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import NoteForm
from .models import Note


def note_list(request):
    query = request.GET.get('q', '').strip()

    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save()
            messages.success(request, f'Created "{note.title}".')
            return redirect('notes:list')
    else:
        form = NoteForm()

    notes = Note.objects.all()
    if query:
        notes = notes.filter(Q(title__icontains=query) | Q(content__icontains=query))

    context = {
        'notes': notes,
        'form': form,
        'query': query,
        'total_count': Note.objects.count(),
        'done_count': Note.objects.filter(is_done=True).count(),
    }
    return render(request, 'notes/note_list.html', context)


def note_detail(request, pk: int):
    note = get_object_or_404(Note, pk=pk)
    return render(request, 'notes/note_detail.html', {'note': note})


def note_edit(request, pk: int):
    note = get_object_or_404(Note, pk=pk)
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated "{note.title}".')
            return redirect('notes:detail', pk=note.pk)
    else:
        form = NoteForm(instance=note)

    return render(request, 'notes/note_form.html', {'form': form, 'note': note})


@require_POST
def note_toggle(request, pk: int):
    note = get_object_or_404(Note, pk=pk)
    note.is_done = not note.is_done
    note.save(update_fields=['is_done', 'updated_at'])
    return redirect('notes:list')


def note_delete(request, pk: int):
    note = get_object_or_404(Note, pk=pk)
    if request.method == 'POST':
        title = note.title
        note.delete()
        messages.success(request, f'Deleted "{title}".')
        return redirect('notes:list')
    return render(request, 'notes/note_confirm_delete.html', {'note': note})
