from django.core.cache import cache
from django.db.models import Avg, Count, Q
from django.shortcuts import render
from django.utils import timezone

from clubs.models import Club
from memberships.models import MembershipPlan
from schedule.models import ScheduleSlot, TrainingCategory
from trainers.models import Trainer

from .demo_content import build_club_ui, build_plan_ui, build_trainer_ui, enrich_slots


def home_view(request):
    homepage_stats = cache.get('homepage_stats_v4')
    if homepage_stats is None:
        active_slots = ScheduleSlot.objects.filter(is_active=True)
        homepage_stats = {
            'clubs_total': Club.objects.filter(is_active=True).count(),
            'trainers_total': Trainer.active_objects.count(),
            'weekly_workouts': active_slots.count(),
            'avg_membership_price': MembershipPlan.active.aggregate(avg=Avg('price'))['avg'],
        }
        cache.set('homepage_stats_v4', homepage_stats, 120)

    clubs = list(Club.objects.filter(is_active=True).annotate(trainers_count=Count('trainers')).order_by('name')[:3])
    for club in clubs:
        club.ui = build_club_ui(club)

    top_trainers = list(Trainer.active_objects.select_related('club').order_by('-rating', 'full_name')[:3])
    for trainer in top_trainers:
        trainer.ui = build_trainer_ui(trainer)

    next_slots = enrich_slots(
        ScheduleSlot.objects.select_related('club', 'trainer', 'category')
        .filter(is_active=True, start_at__date__gte=timezone.localdate())
        .order_by('start_at')[:3]
    )

    popular_clubs = list(
        Club.objects.filter(is_active=True)
        .annotate(active_trainers=Count('trainers', filter=Q(trainers__is_active=True)))
        .order_by('-active_trainers', 'name')[:5]
    )
    for club in popular_clubs:
        club.ui = build_club_ui(club)

    widget_trainers = list(Trainer.active_objects.select_related('club').order_by('-rating', 'full_name')[:5])
    for trainer in widget_trainers:
        trainer.ui = build_trainer_ui(trainer)

    widget_plans = list(MembershipPlan.active.select_related('club').order_by('price')[:5])
    for plan in widget_plans:
        plan.ui = build_plan_ui(plan)

    try:
        featured_plan = MembershipPlan.active.select_related('club').get(slug='premium')
        featured_plan.ui = build_plan_ui(featured_plan)
    except MembershipPlan.DoesNotExist:
        featured_plan = widget_plans[0] if widget_plans else None

    q = (request.GET.get('q') or '').strip()
    search_results = None
    if q:
        club_results = list(Club.objects.filter(is_active=True).filter(Q(name__icontains=q) | Q(city__icontains=q) | Q(address__icontains=q)).order_by('name')[:5])
        for club in club_results:
            club.ui = build_club_ui(club)
        trainer_results = list(Trainer.active_objects.select_related('club').filter(Q(full_name__icontains=q) | Q(specialization__icontains=q) | Q(bio__icontains=q)).order_by('full_name')[:5])
        for trainer in trainer_results:
            trainer.ui = build_trainer_ui(trainer)
        slot_results = enrich_slots(list(ScheduleSlot.objects.select_related('club', 'trainer', 'category').filter(is_active=True).filter(Q(title__icontains=q) | Q(hall_name__icontains=q) | Q(category__name__icontains=q)).order_by('start_at')[:5]))
        search_results = {
            'clubs': club_results,
            'trainers': trainer_results,
            'slots': slot_results,
            'counts': {
                'clubs': len(club_results),
                'trainers': len(trainer_results),
                'slots': len(slot_results),
            },
        }

    context = {
        'clubs': clubs,
        'top_trainers': top_trainers,
        'plans': widget_plans[:3],
        'next_slots': next_slots,
        'stats': homepage_stats,
        'is_guest_view': not request.user.is_authenticated,
        'popular_clubs': popular_clubs,
        'widget_trainers': widget_trainers,
        'widget_plans': widget_plans,
        'featured_plan': featured_plan,
        'search_query': q,
        'search_results': search_results,
        'all_category_names': list(TrainingCategory.objects.order_by('name').values_list('name', flat=True)),
    }
    return render(request, 'core/home.html', context)


def requirements_map_view(request):
    return render(request, 'core/requirements_map.html')


def privacy_policy_view(request):
    return render(request, 'core/privacy_policy.html')


def user_agreement_view(request):
    return render(request, 'core/user_agreement.html')
