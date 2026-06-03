from uuid import uuid4
from django.contrib.auth import get_user_model
from django.db import models
from simple_history.models import HistoricalRecords
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from clubs.models import Club

User = get_user_model()


class ActivePlanManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(status='active')


class MembershipPlan(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Черновик'
        ACTIVE = 'active', 'Активный'
        ARCHIVED = 'archived', 'Архивный'

    club = models.ForeignKey(Club, on_delete=models.CASCADE, related_name='membership_plans', verbose_name='Клуб')
    title = models.CharField('Название', max_length=120)
    slug = models.SlugField('Слаг', max_length=170, unique=True, blank=True)
    duration_days = models.PositiveIntegerField('Срок (дней)', default=30)
    visits_count = models.PositiveIntegerField('Количество посещений', default=8)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    status = models.CharField('Статус', max_length=20, choices=Status.choices, default=Status.ACTIVE)
    description = models.TextField('Описание')
    image = models.ImageField('Изображение', upload_to='plans/', blank=True, null=True)
    rules_file = models.FileField('Файл правил', upload_to='membership_docs/', blank=True, null=True)
    created_at = models.DateTimeField('Создано', default=timezone.now)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    history = HistoricalRecords()

    objects = models.Manager()
    active = ActivePlanManager()

    class Meta:
        ordering = ['price', 'title']
        verbose_name = 'Абонемент'
        verbose_name_plural = 'Абонементы'

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title) or f'plan-{uuid4().hex[:8]}'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('memberships:detail', kwargs={'slug': self.slug})


class ClientMembership(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='client_memberships', verbose_name='Клиент')
    membership_plan = models.ForeignKey(MembershipPlan, on_delete=models.CASCADE, related_name='client_memberships', verbose_name='План')
    start_date = models.DateField('Дата начала', default=timezone.localdate)
    end_date = models.DateField('Дата окончания')
    remaining_visits = models.PositiveIntegerField('Осталось посещений', default=0)
    is_active = models.BooleanField('Активен', default=True)
    created_at = models.DateTimeField('Создано', default=timezone.now)
    updated_at = models.DateTimeField('Обновлено', auto_now=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Купленный абонемент'
        verbose_name_plural = 'Купленные абонементы'

    def __str__(self):
        return f'{self.user.username} - {self.membership_plan.title}'
