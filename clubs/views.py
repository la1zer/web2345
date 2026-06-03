from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from core.demo_content import build_club_ui, build_trainer_ui

from .models import Club


def club_list(request):
    qs = Club.objects.filter(is_active=True).annotate(trainers_count=Count('trainers')).order_by('name')
    paginator = Paginator(qs, 6)
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    for club in page_obj.object_list:
        club.ui = build_club_ui(club)

    return render(request, 'clubs/list.html', {'page_obj': page_obj})


def club_detail(request, slug):
    club = get_object_or_404(Club.objects.prefetch_related('trainers', 'membership_plans'), slug=slug, is_active=True)
    club.ui = build_club_ui(club)
    trainers = list(club.trainers.filter(is_active=True).order_by('full_name'))
    for trainer in trainers:
        trainer.ui = build_trainer_ui(trainer)
    return render(request, 'clubs/detail.html', {'club': club, 'trainers': trainers})


def set_selected_club(request, slug):
    club = get_object_or_404(Club, slug=slug)
    return redirect(f"{reverse('schedule:list')}?club={club.slug}")
