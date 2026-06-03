from uuid import uuid4
from django.contrib.auth import get_user_model
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

User = get_user_model()


class Club(models.Model):
    name = models.CharField('Название клуба', max_length=150)
    slug = models.SlugField('Слаг', max_length=170, unique=True, blank=True)
    city = models.CharField('Город', max_length=120)
    address = models.CharField('Адрес', max_length=255)
    phone = models.CharField('Телефон', max_length=30)
    email = models.EmailField('Email')
    description = models.TextField('Описание')
    image = models.ImageField('Изображение', upload_to='clubs/', blank=True, null=True)
    map_url = models.URLField('Ссылка на карту', blank=True)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создано', default=timezone.now)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_clubs', verbose_name='Кем создано'
    )
    updated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='updated_clubs', verbose_name='Кем обновлено'
    )

    class Meta:
        ordering = ['city', 'name']
        verbose_name = 'Клуб'
        verbose_name_plural = 'Клубы'

    def __str__(self):
        return f'{self.name} ({self.city})'

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name) or f'club-{uuid4().hex[:8]}'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('clubs:detail', kwargs={'slug': self.slug})

    @property
    def active_trainers_count(self):
        return self.trainers.filter(is_active=True).count()
