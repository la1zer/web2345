from django.contrib.auth import get_user_model
from django.db import models
from simple_history.models import HistoricalRecords
from django.db.models import F
from django.urls import reverse
from django.utils import timezone

from clubs.models import Club
from trainers.models import Trainer

User = get_user_model()


class TrainingCategory(models.Model):
    name = models.CharField('Название', max_length=120)
    slug = models.SlugField('Слаг', unique=True)
    description = models.TextField('Описание', blank=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Категория тренировки'
        verbose_name_plural = 'Категории тренировок'

    def __str__(self):
        return self.name


class ScheduleSlot(models.Model):
    class Level(models.TextChoices):
        BEGINNER = 'beginner', 'Начальный'
        MIDDLE = 'middle', 'Средний'
        PRO = 'pro', 'Продвинутый'

    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='schedule_slots', verbose_name='Клуб')
    trainer = models.ForeignKey(Trainer, on_delete=models.CASCADE, related_name='schedule_slots', verbose_name='Тренер')
    category = models.ForeignKey(TrainingCategory, on_delete=models.CASCADE, related_name='schedule_slots', verbose_name='Категория')
    title = models.CharField('Название занятия', max_length=150)
    start_at = models.DateTimeField('Начало')
    end_at = models.DateTimeField('Окончание')
    hall_name = models.CharField('Зал', max_length=120)
    capacity = models.PositiveIntegerField('Вместимость', default=15)
    booked_count = models.PositiveIntegerField('Записано', default=0)
    level = models.CharField('Уровень', max_length=20, choices=Level.choices, default=Level.BEGINNER)
    is_active = models.BooleanField('Активно', default=True)
    created_at = models.DateTimeField('Создано', default=timezone.now)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    clients = models.ManyToManyField(User, through='Booking', related_name='schedule_slots', verbose_name='Клиенты')
    history = HistoricalRecords()

    class Meta:
        ordering = ['start_at']
        verbose_name = 'Слот расписания'
        verbose_name_plural = 'Слоты расписания'

    def __str__(self):
        return f'{self.title} ({self.start_at:%d.%m %H:%M})'

    def get_absolute_url(self):
        return reverse('schedule:list')

    def has_free_places(self):
        return self.booked_count < self.capacity

    has_free_places.short_description = 'Есть свободные места'


class Booking(models.Model):
    class Status(models.TextChoices):
        BOOKED = 'booked', 'Записан'
        ATTENDED = 'attended', 'Посетил'
        CANCELED = 'canceled', 'Отменено'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings', verbose_name='Клиент')
    schedule_slot = models.ForeignKey(ScheduleSlot, on_delete=models.CASCADE, related_name='bookings', verbose_name='Слот')
    status = models.CharField('Статус', max_length=20, choices=Status.choices, default=Status.BOOKED)
    note = models.TextField('Комментарий', blank=True)
    booked_at = models.DateTimeField('Время записи', default=timezone.now)
    canceled_at = models.DateTimeField('Время отмены', blank=True, null=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ['-booked_at']
        unique_together = ('user', 'schedule_slot')
        verbose_name = 'Запись на занятие'
        verbose_name_plural = 'Записи на занятия'

    def __str__(self):
        return f'{self.user.username} -> {self.schedule_slot.title}'

    def cancel(self):
        self.status = self.Status.CANCELED
        self.canceled_at = timezone.now()
        self.save(update_fields=['status', 'canceled_at'])
        ScheduleSlot.objects.filter(pk=self.schedule_slot_id).update(booked_count=F('booked_count') - 1)
