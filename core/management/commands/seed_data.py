from __future__ import annotations

import shutil
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.core.management.base import BaseCommand
from django.utils import timezone

from clubs.models import Club
from memberships.models import ClientMembership, MembershipPlan
from schedule.models import Booking, ScheduleSlot, TrainingCategory
from trainers.models import Trainer


class Command(BaseCommand):
    help = 'Заполняет проект тестовыми данными под дизайн FITCLUB и требования заданий 11-13'

    def _copy_seed_asset(self, static_relative: str, media_relative: str) -> str:
        src = settings.BASE_DIR / 'static' / static_relative
        dst = settings.MEDIA_ROOT / media_relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        if src.exists() and (not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime):
            shutil.copyfile(src, dst)
        return media_relative.replace('\\', '/')

    def handle(self, *args, **options):
        self.stdout.write('Подготовка тестовых данных...')
        Session.objects.all().delete()
        Booking.objects.all().delete()
        ClientMembership.objects.all().delete()
        ScheduleSlot.objects.all().delete()

        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={'email': 'admin@example.com', 'is_staff': True, 'is_superuser': True},
        )
        admin.set_password('admin12345')
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        club_image_paths = [
            self._copy_seed_asset('img/clubs/central.png', 'clubs/central.png'),
            self._copy_seed_asset('img/clubs/north.png', 'clubs/north.png'),
            self._copy_seed_asset('img/clubs/south.png', 'clubs/south.png'),
        ]
        trainer_image_paths = [
            self._copy_seed_asset('img/trainers/alexandra-list.png', 'trainers/alexandra-list.png'),
            self._copy_seed_asset('img/trainers/dmitry-list.png', 'trainers/dmitry-list.png'),
            self._copy_seed_asset('img/trainers/elena-list.png', 'trainers/elena-list.png'),
        ]
        rules_file = self._copy_seed_asset('img/hero-bg.png', 'plans/plan-cover.png')
        sample_rules = self._copy_seed_asset('sample_docs/rules.txt', 'membership_docs/rules.txt')

        clubs_data = [
            ('central', 'ФИТНЕС-КЛУБ "ЦЕНТРАЛЬНЫЙ"', 'Москва', 'ул. Тверская, 10', '+7 (495) 123-45-67'),
            ('north', 'ФИТНЕС-КЛУБ "СЕВЕРНЫЙ"', 'Москва', 'Ленинградский пр-т, 45', '+7 (495) 234-56-78'),
            ('south', 'ФИТНЕС-КЛУБ "ЮЖНЫЙ"', 'Москва', 'Варшавское ш., 78', '+7 (495) 345-67-89'),
            ('west', 'ФИТНЕС-КЛУБ "ЗАПАДНЫЙ"', 'Москва', 'Кутузовский пр-т, 32', '+7 (495) 456-78-90'),
            ('east', 'ФИТНЕС-КЛУБ "ВОСТОЧНЫЙ"', 'Москва', 'Щёлковское ш., 12', '+7 (495) 567-89-01'),
            ('center-plus', 'ФИТНЕС-КЛУБ "ЦЕНТР ПЛЮС"', 'Москва', 'ул. Арбат, 19', '+7 (495) 678-90-12'),
            ('river', 'ФИТНЕС-КЛУБ "РЕЧНОЙ"', 'Москва', 'Ленинский пр-т, 104', '+7 (495) 789-01-23'),
            ('park', 'ФИТНЕС-КЛУБ "ПАРКОВЫЙ"', 'Москва', 'ул. Яблочкова, 17', '+7 (495) 890-12-34'),
            ('arena', 'ФИТНЕС-КЛУБ "АРЕНА"', 'Москва', 'пр-т Мира, 88', '+7 (495) 901-23-45'),
            ('comfort', 'ФИТНЕС-КЛУБ "КОМФОРТ"', 'Москва', 'ул. Бутырская, 21', '+7 (495) 912-34-56'),
        ]
        clubs = {}
        for idx, (slug, name, city, address, phone) in enumerate(clubs_data):
            club, _ = Club.objects.update_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'city': city,
                    'address': address,
                    'phone': phone,
                    'email': f'{slug}@fitclub.ru',
                    'description': f'{name} — современный клуб сети FITCLUB с зонами силовых и групповых тренировок.',
                    'image': club_image_paths[idx % len(club_image_paths)],
                    'map_url': 'https://yandex.ru/maps/',
                    'is_active': True,
                    'created_by': admin,
                    'updated_by': admin,
                },
            )
            clubs[slug] = club
        Club.objects.exclude(slug__in=clubs.keys()).delete()

        category_specs = [
            ('Yoga', 'yoga'),
            ('Cross Training', 'cross-training'),
            ('Stretching', 'stretching'),
            ('Pilates', 'pilates'),
            ('Functional', 'functional'),
            ('Boxing', 'boxing'),
            ('Mobility', 'mobility'),
            ('HIIT', 'hiit'),
            ('Body Balance', 'body-balance'),
            ('Recovery', 'recovery'),
        ]
        categories = {}
        for name, slug in category_specs:
            category, _ = TrainingCategory.objects.update_or_create(
                slug=slug,
                defaults={'name': name, 'description': f'Направление {name} в сети FITCLUB.'},
            )
            categories[slug] = category
        TrainingCategory.objects.exclude(slug__in=categories.keys()).delete()

        trainer_specs = [
            ('aleksandra-petrova', 'Александра Петрова', 'central', 'Yoga, Stretching, Mobility', 8, 'senior', Decimal('4.9')),
            ('dmitrii-sokolov', 'Дмитрий Соколов', 'central', 'Cross Training, Functional, HIIT', 6, 'senior', Decimal('4.8')),
            ('elena-volkova', 'Елена Волкова', 'north', 'Pilates, Stretching, Body Balance', 10, 'senior', Decimal('4.9')),
            ('alina-sergeeva', 'Алина Сергеева', 'west', 'Functional, Stretching, TRX', 7, 'middle', Decimal('4.7')),
            ('nikita-zhukov', 'Никита Жуков', 'south', 'Boxing, Functional, Cross Training', 5, 'middle', Decimal('4.6')),
            ('marina-orlova', 'Марина Орлова', 'north', 'Yoga, Pilates, Recovery', 9, 'senior', Decimal('4.8')),
            ('pavel-belyaev', 'Павел Беляев', 'center-plus', 'Functional, Cross Training, HIIT', 6, 'middle', Decimal('4.7')),
            ('olga-romanova', 'Ольга Романова', 'park', 'Stretching, Body Balance, Pilates', 6, 'middle', Decimal('4.6')),
            ('ivan-mikhailov', 'Иван Михайлов', 'south', 'Boxing, Functional, Strength', 7, 'senior', Decimal('4.7')),
            ('anna-voronina', 'Анна Воронина', 'comfort', 'Yoga, Stretching, Mobility', 5, 'middle', Decimal('4.6')),
            ('maksim-orlov', 'Максим Орлов', 'arena', 'Functional, Strength, HIIT', 8, 'senior', Decimal('4.8')),
            ('irina-morozova', 'Ирина Морозова', 'east', 'Pilates, Body Balance, Recovery', 7, 'middle', Decimal('4.7')),
            ('sergei-kuznetsov', 'Сергей Кузнецов', 'river', 'Cross Training, Functional, HIIT', 9, 'senior', Decimal('4.9')),
            ('ulia-egorova', 'Юлия Егорова', 'west', 'Yoga, Pilates, Stretching', 6, 'middle', Decimal('4.7')),
            ('roman-borisov', 'Роман Борисов', 'arena', 'Boxing, Functional, HIIT', 8, 'senior', Decimal('4.8')),
        ]
        trainers = {}
        for idx, (slug, full_name, club_slug, specialization, experience, level, rating) in enumerate(trainer_specs):
            trainer, _ = Trainer.objects.update_or_create(
                slug=slug,
                defaults={
                    'club': clubs[club_slug],
                    'full_name': full_name,
                    'specialization': specialization,
                    'experience_years': experience,
                    'bio': f'{full_name} — тренер клуба {clubs[club_slug].name}, помогает клиентам достигать результатов безопасно и системно.',
                    'achievements': f'Сертифицированный тренер по направлениям: {specialization}\nОпыт работы: {experience} лет\nРегулярно повышает квалификацию и ведет групповые программы.',
                    'instagram_url': '',
                    'achievements_file': '',
                    'level': level,
                    'rating': rating,
                    'is_active': True,
                    'photo': trainer_image_paths[idx % len(trainer_image_paths)],
                },
            )
            trainers[slug] = trainer
        Trainer.objects.exclude(slug__in=trainers.keys()).delete()

        plan_specs = [
            ('start-central', clubs['central'], 'START Центральный', 30, 8, Decimal('3990')),
            ('premium-central', clubs['central'], 'PREMIUM Центральный', 30, 30, Decimal('6990')),
            ('vip-central', clubs['central'], 'VIP Центральный', 30, 60, Decimal('12990')),
            ('start-north', clubs['north'], 'START Северный', 30, 8, Decimal('3790')),
            ('premium-north', clubs['north'], 'PREMIUM Северный', 30, 24, Decimal('6590')),
            ('vip-north', clubs['north'], 'VIP Северный', 30, 48, Decimal('11990')),
            ('start-south', clubs['south'], 'START Южный', 30, 8, Decimal('3890')),
            ('premium-south', clubs['south'], 'PREMIUM Южный', 30, 24, Decimal('6790')),
            ('vip-south', clubs['south'], 'VIP Южный', 30, 48, Decimal('12490')),
            ('premium', clubs['central'], 'PREMIUM', 30, 30, Decimal('6990')),
        ]
        plans = {}
        for idx, (slug, club, title, duration, visits, price) in enumerate(plan_specs):
            plan, _ = MembershipPlan.objects.update_or_create(
                slug=slug,
                defaults={
                    'club': club,
                    'title': title,
                    'duration_days': duration,
                    'visits_count': visits,
                    'price': price,
                    'status': MembershipPlan.Status.ACTIVE,
                    'description': f'{title}\nДоступ в тренажерный зал\nГрупповые тренировки\nОнлайн-запись и личный кабинет',
                    'image': rules_file,
                    'rules_file': sample_rules,
                },
            )
            plans[slug] = plan
        MembershipPlan.objects.exclude(slug__in=plans.keys()).delete()

        users = []
        for idx in range(1, 13):
            username = f'user{idx:02d}' if idx != 1 else 'ivan'
            first_name = 'Иван' if idx == 1 else f'Клиент{idx}'
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={'first_name': first_name, 'last_name': 'FitClub', 'email': f'{username}@example.com'},
            )
            user.set_password('ivan12345' if idx == 1 else 'user12345')
            user.save()
            user.profile.phone = f'+7 (999) 000-{idx:02d}-{idx:02d}'
            user.profile.city = 'Москва'
            user.profile.bio = 'Активный клиент FITCLUB, использует сайт для записи на занятия и управления абонементом.'
            user.profile.save()
            users.append(user)

        today = timezone.localdate()
        active_plan_cycle = list(plans.values())
        for idx, user in enumerate(users[:12]):
            plan = active_plan_cycle[idx % len(active_plan_cycle)]
            ClientMembership.objects.update_or_create(
                user=user,
                membership_plan=plan,
                start_date=today - timedelta(days=idx),
                defaults={
                    'end_date': today + timedelta(days=30 - idx % 10),
                    'remaining_visits': max(plan.visits_count - (idx % 5), 1),
                    'is_active': True,
                },
            )

        start_base = timezone.now().replace(hour=7, minute=0, second=0, microsecond=0)
        hall_map = {
            'yoga': 'Зал йоги', 'cross-training': 'Функциональный зал', 'stretching': 'Студия растяжки',
            'pilates': 'Студия пилатеса', 'functional': 'Тренажерный зал', 'boxing': 'Бокс-зал',
            'mobility': 'Зал восстановления', 'hiit': 'Функциональный зал', 'body-balance': 'Студия баланса', 'recovery': 'Зал восстановления',
        }
        category_list = list(categories.values())
        trainer_list = list(trainers.values())
        slot_ids = []
        for idx in range(40):
            trainer = trainer_list[idx % len(trainer_list)]
            category = category_list[idx % len(category_list)]
            start_at = start_base + timedelta(days=idx // 4, hours=(idx % 4) * 3 + (idx % 2))
            duration_minutes = 55 if idx % 3 else 60
            slot, _ = ScheduleSlot.objects.update_or_create(
                title=f'{category.name} {idx + 1}',
                start_at=start_at,
                defaults={
                    'club': trainer.club,
                    'trainer': trainer,
                    'category': category,
                    'end_at': start_at + timedelta(minutes=duration_minutes),
                    'hall_name': hall_map.get(category.slug, 'Зал групповых программ'),
                    'capacity': 12 + (idx % 7),
                    'booked_count': 0,
                    'level': [ScheduleSlot.Level.BEGINNER, ScheduleSlot.Level.MIDDLE, ScheduleSlot.Level.PRO][idx % 3],
                    'is_active': True,
                },
            )
            slot_ids.append(slot.id)

        slots = list(ScheduleSlot.objects.filter(id__in=slot_ids).order_by('start_at'))
        for idx, user in enumerate(users[:12]):
            slot = slots[idx * 2 % len(slots)]
            booking, _ = Booking.objects.update_or_create(
                user=user,
                schedule_slot=slot,
                defaults={
                    'status': Booking.Status.BOOKED,
                    'note': 'Запись создана через тестовое наполнение базы.',
                },
            )
        for slot in ScheduleSlot.objects.all():
            slot.booked_count = Booking.objects.filter(schedule_slot=slot).exclude(status=Booking.Status.CANCELED).count()
            slot.save(update_fields=['booked_count'])

        self.stdout.write(self.style.SUCCESS('Тестовые данные успешно созданы.'))
        self.stdout.write('Создано: 10 клубов, 10 категорий, 15 тренеров, 10 тарифов, 40 тренировок, 12 пользователей, 12 абонементов, 12 записей.')
