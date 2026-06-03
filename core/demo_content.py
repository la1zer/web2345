from __future__ import annotations

from pathlib import Path
from typing import Iterable

from django.templatetags.static import static

CLUB_META = {
    'central': {
        'image': 'img/clubs/central.png',
        'hours': '6:00 — 23:00',
        'route_label': 'Построить маршрут',
    },
    'north': {
        'image': 'img/clubs/north.png',
        'hours': '7:00 — 22:00',
        'route_label': 'Построить маршрут',
    },
    'south': {
        'image': 'img/clubs/south.png',
        'hours': '6:00 — 23:00',
        'route_label': 'Построить маршрут',
    },
}

PLAN_META = {
    'start': {
        'features': [
            'Безлимитное посещение клуба',
            'Доступ в тренажерный зал',
            'Групповые тренировки (до 8 в месяц)',
            'Раздевалки и душевые',
        ],
        'price_suffix': 'в месяц',
    },
    'premium': {
        'features': [
            'Все преимущества START',
            'Безлимитные групповые тренировки',
            'Доступ ко всем клубам сети',
            'Персональные тренировки (2 в месяц)',
            'Спа-зона и сауна',
            'Заморозка абонемента (7 дней)',
        ],
        'recommended': True,
        'price_suffix': 'в месяц',
    },
    'vip': {
        'features': [
            'Все преимущества PREMIUM',
            'Персональные тренировки (8 в месяц)',
            'Индивидуальная программа питания',
            'Приоритетная запись на тренировки',
            'Массаж (4 сеанса в месяц)',
            'Заморозка абонемента (14 дней)',
            'Гостевые визиты (4 в месяц)',
        ],
        'price_suffix': 'в месяц',
    },
}

FAQ_ITEMS = [
    ('Можно ли заморозить абонемент?', 'Да. Для PREMIUM доступно 7 дней заморозки, для VIP — 14 дней.'),
    ('Как происходит оплата?', 'Оплата доступна онлайн банковской картой или при посещении клуба.'),
    ('Можно ли посещать все клубы сети?', 'Да, доступ ко всем клубам сети включен в планы PREMIUM и VIP.'),
    ('Что делать, если не могу прийти на тренировку?', 'Вы можете отменить или перенести запись через личный кабинет до начала занятия.'),
]

PROFILE_PROGRESS = {
    'months': ['Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь'],
    'values': [12, 15, 13, 16, 14, 14],
    'goal_total': 16,
}

_DEFAULT_CLUB_IMAGES = [
    'img/clubs/central.png',
    'img/clubs/north.png',
    'img/clubs/south.png',
]

_DEFAULT_TRAINER_LIST_IMAGES = [
    'img/trainers/alexandra-list.png',
    'img/trainers/dmitry-list.png',
    'img/trainers/elena-list.png',
]

_DEFAULT_TRAINER_AVATARS = [
    'img/trainers/alexandra-avatar.png',
    'img/trainers/dmitry-avatar.png',
    'img/trainers/elena-avatar.png',
]

_GENERIC_CERTIFICATES = [
    'Сертифицированный тренер с регулярным повышением квалификации.',
    'Работает с клиентами разных уровней подготовки и целей.',
    'Подбирает программу тренировок с учетом состояния здоровья и нагрузки.',
]


def _clean_parts(value: str | None) -> list[str]:
    if not value:
        return []
    normalized = value.replace(';', ',').replace('|', ',')
    return [item.strip() for item in normalized.split(',') if item.strip()]


def _file_url(file_field) -> str:
    try:
        if file_field and getattr(file_field, 'name', None):
            file_path = Path(file_field.path)
            if file_path.exists() and file_path.is_file():
                return file_field.url
    except Exception:
        return ''
    return ''


def _static_url(path: str | None) -> str:
    return static(path) if path else ''


def build_club_ui(club) -> dict[str, str]:
    meta = CLUB_META.get(club.slug, {})
    fallback = _DEFAULT_CLUB_IMAGES[(getattr(club, 'pk', 1) - 1) % len(_DEFAULT_CLUB_IMAGES)]
    image_url = _file_url(getattr(club, 'image', None)) or _static_url(meta.get('image') or fallback)
    return {
        'image_url': image_url,
        'hours': meta.get('hours', '6:00 — 23:00'),
        'route_label': meta.get('route_label', 'Построить маршрут'),
    }


def _experience_label(years: int) -> str:
    years = max(int(years or 0), 0)
    remainder_10 = years % 10
    remainder_100 = years % 100
    if remainder_10 == 1 and remainder_100 != 11:
        suffix = 'год опыта'
    elif 2 <= remainder_10 <= 4 and not 12 <= remainder_100 <= 14:
        suffix = 'года опыта'
    else:
        suffix = 'лет опыта'
    return f"{years} {suffix}" if years else 'Опытный тренер'


def _build_generic_certificates(trainer, tags: list[str]) -> list[str]:
    primary = ', '.join(tags[:2]) if tags else 'фитнесу и групповым программам'
    years = max(int(getattr(trainer, 'experience_years', 0) or 0), 1)
    return [
        f'Специалист по направлениям: {primary}.',
        f'Практический опыт работы с клиентами разных уровней — более {years} лет.',
        'Подбирает безопасную и результативную программу под цель клиента и уровень нагрузки.',
    ]


def build_trainer_ui(trainer) -> dict[str, object]:
    fallback_list = _DEFAULT_TRAINER_LIST_IMAGES[(getattr(trainer, 'pk', 1) - 1) % len(_DEFAULT_TRAINER_LIST_IMAGES)]
    fallback_avatar = _DEFAULT_TRAINER_AVATARS[(getattr(trainer, 'pk', 1) - 1) % len(_DEFAULT_TRAINER_AVATARS)]
    uploaded = _file_url(getattr(trainer, 'photo', None))
    tags = _clean_parts(getattr(trainer, 'specialization', '')) or ['Fitness']
    achievements = getattr(trainer, 'achievements', '') or ''
    certificates = [line.strip('•- ') for line in achievements.splitlines() if line.strip()]
    if not certificates:
        certificates = _build_generic_certificates(trainer, tags)
    experience_label = _experience_label(getattr(trainer, 'experience_years', 1))
    return {
        'list_image_url': uploaded or _static_url(fallback_list),
        'avatar_image_url': uploaded or _static_url(fallback_avatar),
        'tags': tags,
        'certificates': certificates,
        'experience_label': experience_label,
    }


def build_plan_ui(plan) -> dict[str, object]:
    meta = PLAN_META.get(plan.slug.lower(), {})
    features = meta.get('features')
    if not features:
        features = [line.strip('•- ') for line in (plan.description or '').splitlines() if line.strip()]
    if not features:
        features = ['Доступ в клуб', 'Персональная поддержка', 'Удобное расписание занятий']
    return {
        'features': features,
        'recommended': meta.get('recommended', False),
        'price_suffix': meta.get('price_suffix', 'в месяц'),
    }


def enrich_slot(slot):
    slot.ui_image_url = build_club_ui(slot.club)['image_url']
    slot.ui_free_places = max(slot.capacity - slot.booked_count, 0)
    return slot


def enrich_slots(slots: Iterable):
    return [enrich_slot(slot) for slot in slots]
