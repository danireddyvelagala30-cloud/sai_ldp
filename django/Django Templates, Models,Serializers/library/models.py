from django.db import models
from django.urls import reverse


class Author(models.Model):
    name = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    birth_date = models.DateField(null=True, blank=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class Genre(models.Model):
    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class Book(models.Model):
    title = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    author = models.ForeignKey(
        Author,
        on_delete=models.CASCADE,
        related_name='books',
    )
    genres = models.ManyToManyField(
        Genre,
        blank=True,
        related_name='books',
    )
    published_date = models.DateField()
    pages = models.PositiveIntegerField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    is_available = models.BooleanField(default=True)
    summary = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-published_date', 'title']

    def __str__(self) -> str:
        return f'{self.title} ({self.author.name})'

    def get_absolute_url(self) -> str:
        return reverse('library:book_detail', kwargs={'pk': self.pk})

    @property
    def is_long_read(self) -> bool:
        return self.pages >= 350

    def reading_tier(self) -> str:
        if self.pages < 150:
            return 'Short'
        if self.pages < 350:
            return 'Medium'
        return 'Long'
