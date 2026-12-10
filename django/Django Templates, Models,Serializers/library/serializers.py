from decimal import Decimal
from rest_framework import serializers

from .models import Author, Book, Genre


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name', 'slug']


class AuthorSerializer(serializers.ModelSerializer):
    book_count = serializers.SerializerMethodField()

    class Meta:
        model = Author
        fields = ['id', 'name', 'email', 'birth_date', 'bio', 'book_count', 'created_at']
        read_only_fields = ['id', 'created_at']

    def get_book_count(self, obj: Author) -> int:
        return obj.books.count()


class BookReadSerializer(serializers.ModelSerializer):
    author = AuthorSerializer(read_only=True)
    genres = GenreSerializer(many=True, read_only=True)
    reading_tier = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = [
            'id',
            'title',
            'isbn',
            'author',
            'genres',
            'published_date',
            'pages',
            'price',
            'is_available',
            'is_long_read',
            'reading_tier',
            'summary',
            'created_at',
            'updated_at',
        ]

    def get_reading_tier(self, obj: Book) -> str:
        return obj.reading_tier()


class BookWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Book
        fields = [
            'id',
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
        read_only_fields = ['id']

    def to_internal_value(self, data):
        if hasattr(data, 'copy') and isinstance(data.get('isbn'), str):
            data = data.copy()
            data['isbn'] = data['isbn'].replace('-', '').strip()
        return super().to_internal_value(data)

    def validate_pages(self, value: int) -> int:
        if value <= 0:
            raise serializers.ValidationError('Pages must be greater than zero.')
        return value

    def validate_isbn(self, value: str) -> str:
        cleaned = value.replace('-', '').strip()
        if len(cleaned) not in (10, 13) or not cleaned.isdigit():
            raise serializers.ValidationError('ISBN must contain 10 or 13 digits.')
        return cleaned

    def validate(self, attrs: dict) -> dict:
        price = attrs.get('price', getattr(self.instance, 'price', None))
        is_available = attrs.get('is_available', getattr(self.instance, 'is_available', True))
        if is_available and price is not None and price <= Decimal('0.00'):
            raise serializers.ValidationError(
                {'price': 'Available books must have a price greater than 0.00.'}
            )
        return attrs


class BookOrderQuoteSerializer(serializers.Serializer):
    book_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=500)
    discount_percent = serializers.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=Decimal('0.00'),
        min_value=Decimal('0.00'),
        max_value=Decimal('50.00'),
    )

    def validate_book_id(self, value: int) -> int:
        if not Book.objects.filter(pk=value).exists():
            raise serializers.ValidationError('No book found with this ID.')
        return value

    def build_quote(self) -> dict:
        book = Book.objects.get(pk=self.validated_data['book_id'])
        qty = self.validated_data['quantity']
        discount = self.validated_data['discount_percent']
        subtotal = book.price * qty
        total = (subtotal * (Decimal('100.00') - discount) / Decimal('100.00')).quantize(
            Decimal('0.01')
        )
        return {
            'book_id': book.pk,
            'title': book.title,
            'unit_price': str(book.price),
            'quantity': qty,
            'discount_percent': str(discount),
            'total_price': str(total),
        }
