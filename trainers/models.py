from uuid import uuid4
from django.contrib.auth import get_user_model
from django.db import models
from simple_history.models import HistoricalRecords
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from clubs.models import Club

User = get_user_model()


class TrainerQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)

    def experienced(self):
        return self.filter(experience_years__gte=3)


class ActiveTrainerManager(models.Manager):
    def get_queryset(self):
        return TrainerQuerySet(self.model, using=self._db).filter(is_active=True)


class Trainer(models.Model):
    class Level(models.TextChoices):
        JUNIOR = 'junior', 'Junior'
        MIDDLE = 'middle', 'Middle'
        SENIOR = 'senior', 'Senior'

    user = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='trainer_profile', verbose_name='Пользователь'
    )
    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='trainers', verbose_name='Клуб')
    full_name = models.CharField('ФИО', max_length=150)
    slug = models.SlugField('Слаг', max_length=170, unique=True, blank=True)
    photo = models.ImageField('Фото', upload_to='trainers/', blank=True, null=True)
    specialization = models.CharField('Специализация', max_length=120)
    experience_years = models.PositiveIntegerField('Опыт (лет)', default=1)
    bio = models.TextField('Биография')
    achievements = models.TextField('Сертификаты и достижения', blank=True, help_text='По одному пункту на строке')
    instagram_url = models.URLField('Instagram / соцсеть', blank=True)
    achievements_file = models.FileField('Файл достижений', upload_to='trainer_docs/', blank=True, null=True)
    level = models.CharField('Уровень', max_length=20, choices=Level.choices, default=Level.MIDDLE)
    rating = models.DecimalField('Рейтинг', max_digits=3, decimal_places=1, default=5.0)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создано', default=timezone.now)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    history = HistoricalRecords()

    objects = models.Manager()
    active_objects = ActiveTrainerManager()

    class Meta:
        ordering = ['-rating', 'full_name']
        verbose_name = 'Тренер'
        verbose_name_plural = 'Тренеры'

    def __str__(self):
        return self.full_name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.full_name) or f'trainer-{uuid4().hex[:8]}'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('trainers:detail', kwargs={'slug': self.slug})

    @property
    def short_bio(self):
        return self.bio[:80] + '...' if len(self.bio) > 80 else self.bio
