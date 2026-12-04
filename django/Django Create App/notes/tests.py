from django.test import TestCase
from django.urls import reverse

from .models import Note


class NoteModelTests(TestCase):
    def test_str_returns_title(self):
        note = Note.objects.create(title='Practice Models', content='Define fields')
        self.assertEqual(str(note), 'Practice Models')
        self.assertFalse(note.is_done)


class NoteViewsTests(TestCase):
    def setUp(self):
        self.note = Note.objects.create(
            title='Initial Note',
            content='Testing Django views',
        )

    def test_note_list_renders(self):
        response = self.client.get(reverse('notes:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Initial Note')

    def test_note_list_search_filters(self):
        Note.objects.create(title='Second Item', content='Other content')
        response = self.client.get(reverse('notes:list'), {'q': 'Initial'})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Initial Note')
        self.assertNotContains(response, 'Second Item')

    def test_create_note_via_post(self):
        response = self.client.post(
            reverse('notes:list'),
            {'title': 'New Practice Note', 'content': 'Created via POST'},
        )
        self.assertRedirects(response, reverse('notes:list'))
        self.assertTrue(Note.objects.filter(title='New Practice Note').exists())

    def test_create_note_rejects_blank_title(self):
        response = self.client.post(
            reverse('notes:list'),
            {'title': '   ', 'content': 'No title'},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Note.objects.count(), 1)

    def test_note_detail_view(self):
        response = self.client.get(reverse('notes:detail', args=[self.note.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Testing Django views')

    def test_note_edit_view(self):
        response = self.client.post(
            reverse('notes:edit', args=[self.note.pk]),
            {'title': 'Updated Note', 'content': 'Updated body'},
        )
        self.assertRedirects(response, reverse('notes:detail', args=[self.note.pk]))
        self.note.refresh_from_db()
        self.assertEqual(self.note.title, 'Updated Note')
        self.assertEqual(self.note.content, 'Updated body')

    def test_note_toggle_requires_post_and_flips_status(self):
        get_response = self.client.get(reverse('notes:toggle', args=[self.note.pk]))
        self.assertEqual(get_response.status_code, 405)

        post_response = self.client.post(reverse('notes:toggle', args=[self.note.pk]))
        self.assertRedirects(post_response, reverse('notes:list'))
        self.note.refresh_from_db()
        self.assertTrue(self.note.is_done)

    def test_note_delete_view(self):
        confirm_response = self.client.get(reverse('notes:delete', args=[self.note.pk]))
        self.assertEqual(confirm_response.status_code, 200)

        delete_response = self.client.post(reverse('notes:delete', args=[self.note.pk]))
        self.assertRedirects(delete_response, reverse('notes:list'))
        self.assertFalse(Note.objects.filter(pk=self.note.pk).exists())
