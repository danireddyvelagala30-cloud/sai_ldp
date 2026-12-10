from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Author, Book, Genre
from .serializers import BookReadSerializer, BookWriteSerializer


class LibraryModelAndTemplateTests(TestCase):
    def setUp(self) -> None:
        self.author = Author.objects.create(
            name='Ada Lovelace',
            email='ada@example.com',
            bio='Pioneer of computing.',
        )
        self.genre = Genre.objects.create(name='Computer Science', slug='computer-science')
        self.book = Book.objects.create(
            title='Notes on the Analytical Engine',
            isbn='9780123456789',
            author=self.author,
            published_date=date(1843, 9, 1),
            pages=380,
            price=Decimal('29.99'),
            is_available=True,
            summary='Foundational notes describing the first published algorithm.',
        )
        self.book.genres.add(self.genre)

    def test_model_properties_and_relations(self) -> None:
        self.assertEqual(self.author.books.count(), 1)
        self.assertTrue(self.book.is_long_read)
        self.assertEqual(self.book.reading_tier(), 'Long')
        self.assertEqual(
            self.book.get_absolute_url(),
            reverse('library:book_detail', kwargs={'pk': self.book.pk}),
        )

    def test_book_list_template_renders_and_filters(self) -> None:
        url = reverse('library:book_list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/book_list.html')
        self.assertTemplateUsed(response, 'library/partials/book_card.html')
        self.assertContains(response, 'Notes on the Analytical Engine')
        self.assertContains(response, 'Computer Science')

        filtered = self.client.get(url, {'q': 'Nonexistent'})
        self.assertContains(filtered, 'No books found.')

    def test_book_detail_template_renders(self) -> None:
        response = self.client.get(self.book.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'library/book_detail.html')
        self.assertContains(response, 'Ada Lovelace')
        self.assertContains(response, 'Long Read')

    def test_book_create_and_update_via_template_form(self) -> None:
        create_response = self.client.post(
            reverse('library:book_create'),
            {
                'title': 'Clean Architecture Practice',
                'isbn': '9781111111111',
                'author': self.author.pk,
                'genres': [self.genre.pk],
                'published_date': '2025-01-15',
                'pages': 220,
                'price': '19.50',
                'is_available': True,
                'summary': 'Short guide to structured Django apps.',
            },
        )
        self.assertEqual(create_response.status_code, 302)
        created = Book.objects.get(isbn='9781111111111')
        self.assertEqual(created.reading_tier(), 'Medium')

        update_response = self.client.post(
            reverse('library:book_update', kwargs={'pk': created.pk}),
            {
                'title': 'Clean Architecture Practice (2nd Ed)',
                'isbn': '9781111111111',
                'author': self.author.pk,
                'genres': [self.genre.pk],
                'published_date': '2025-01-15',
                'pages': 240,
                'price': '21.00',
                'is_available': True,
                'summary': 'Updated guide.',
            },
        )
        self.assertEqual(update_response.status_code, 302)
        created.refresh_from_db()
        self.assertEqual(created.title, 'Clean Architecture Practice (2nd Ed)')


class LibrarySerializerAPITests(APITestCase):
    def setUp(self) -> None:
        self.author = Author.objects.create(
            name='Grace Hopper',
            email='grace@example.com',
        )
        self.genre = Genre.objects.create(name='Compilers', slug='compilers')
        self.book = Book.objects.create(
            title='Compilers & Flow-Matic',
            isbn='9780987654321',
            author=self.author,
            published_date=date(1958, 5, 1),
            pages=140,
            price=Decimal('20.00'),
            is_available=True,
        )
        self.book.genres.add(self.genre)

    def test_nested_read_serializer(self) -> None:
        data = BookReadSerializer(self.book).data
        self.assertEqual(data['author']['name'], 'Grace Hopper')
        self.assertEqual(data['author']['book_count'], 1)
        self.assertEqual(data['genres'][0]['slug'], 'compilers')
        self.assertEqual(data['reading_tier'], 'Short')

    def test_write_serializer_validation(self) -> None:
        invalid_payload = {
            'title': 'Bad Book',
            'isbn': 'abc',
            'author': self.author.pk,
            'published_date': '2025-01-01',
            'pages': 0,
            'price': '0.00',
            'is_available': True,
        }
        serializer = BookWriteSerializer(data=invalid_payload)
        self.assertFalse(serializer.is_valid())
        self.assertIn('isbn', serializer.errors)
        self.assertIn('pages', serializer.errors)

        zero_price_available = {
            'title': 'Free But Marked Available',
            'isbn': '978-0-123456-47-2',
            'author': self.author.pk,
            'published_date': '2025-01-01',
            'pages': 100,
            'price': '0.00',
            'is_available': True,
        }
        serializer_obj_error = BookWriteSerializer(data=zero_price_available)
        self.assertFalse(serializer_obj_error.is_valid())
        self.assertIn('price', serializer_obj_error.errors)

    def test_api_endpoints_and_plain_quote_serializer(self) -> None:
        list_resp = self.client.get(reverse('library:api_book_list'))
        self.assertEqual(list_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_resp.data), 1)

        create_resp = self.client.post(
            reverse('library:api_book_list'),
            {
                'title': 'New Serialized Book',
                'isbn': '978-1-4028-9462-6',
                'author': self.author.pk,
                'genres': [self.genre.pk],
                'published_date': '2024-06-10',
                'pages': 310,
                'price': '25.00',
                'is_available': True,
                'summary': 'Created via DRF API.',
            },
            format='json',
        )
        self.assertEqual(create_resp.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_resp.data['isbn'], '9781402894626')

        quote_resp = self.client.post(
            reverse('library:api_book_quote'),
            {'book_id': self.book.pk, 'quantity': 5, 'discount_percent': '10.00'},
            format='json',
        )
        self.assertEqual(quote_resp.status_code, status.HTTP_200_OK)
        self.assertEqual(quote_resp.data['total_price'], '90.00')
