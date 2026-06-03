from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Count, F
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from clubs.models import Club
from memberships.models import ClientMembership
from core.demo_content import enrich_slots
from trainers.models import Trainer

from .forms import BookingForm
from .models import Booking, ScheduleSlot, TrainingCategory


def schedule_list(request):
    base_qs = (
        ScheduleSlot.objects.select_related('club', 'trainer', 'category')
        .filter(is_active=True, start_at__date__gte=timezone.localdate())
        .order_by('start_at')
    )

    club = (request.GET.get('club') or '').strip()
    direction = (request.GET.get('direction') or '').strip()
    trainer = (request.GET.get('trainer') or '').strip()
    time_of_day = (request.GET.get('time') or '').strip()

    qs = base_qs
    if club:
        qs = qs.filter(club__slug=club)
    if direction:
        qs = qs.filter(category__slug=direction)
    if trainer:
        qs = qs.filter(trainer__slug=trainer)
    if time_of_day == 'morning':
        qs = qs.filter(start_at__hour__lt=12)
    elif time_of_day == 'day':
        qs = qs.filter(start_at__hour__gte=12, start_at__hour__lt=18)
    elif time_of_day == 'evening':
        qs = qs.filter(start_at__hour__gte=18)

    clubs_qs = Club.objects.filter(is_active=True).order_by('name')
    directions_qs = TrainingCategory.objects.filter(schedule_slots__is_active=True).distinct().order_by('name')
    trainers_qs = Trainer.active_objects.select_related('club').order_by('full_name')

    if club:
        directions_qs = directions_qs.filter(schedule_slots__club__slug=club).distinct()
        trainers_qs = trainers_qs.filter(club__slug=club)
    if direction:
        trainers_qs = trainers_qs.filter(schedule_slots__category__slug=direction).distinct()

    found_count = qs.count()
    paginator = Paginator(qs, 8)
    page = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    slots = enrich_slots(page_obj.object_list)

    context = {
        'slots': slots,
        'page_obj': page_obj,
        'found_count': found_count,
        'stats': qs.aggregate(total_bookings=Count('bookings')),
        'clubs': clubs_qs,
        'directions': directions_qs,
        'trainers': trainers_qs,
        'selected_club': club,
        'selected_direction': direction,
        'selected_trainer': trainer,
        'selected_time': time_of_day,
    }
    return render(request, 'schedule/list.html', context)


@login_required
def book_slot(request, pk):
    slot = get_object_or_404(
        ScheduleSlot.objects.select_related('club', 'trainer', 'category'),
        pk=pk,
        is_active=True,
    )
    back_url = request.GET.get('back') or request.META.get('HTTP_REFERER') or reverse('schedule:list')
    form = BookingForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        if Booking.objects.filter(user=request.user, schedule_slot=slot).exclude(status=Booking.Status.CANCELED).exists():
            messages.warning(request, 'Вы уже записаны на это занятие.')
            return redirect('accounts:my_bookings')
        has_active_membership = ClientMembership.objects.filter(
            user=request.user,
            is_active=True,
            end_date__gte=timezone.localdate(),
        ).exists()
        if not has_active_membership:
            messages.warning(request, 'Для записи нужен активный абонемент.')
            return redirect('memberships:list')
        if slot.booked_count >= slot.capacity:
            messages.warning(request, 'Свободных мест больше нет.')
            return redirect('schedule:list')
        booking = form.save(commit=False)
        booking.user = request.user
        booking.schedule_slot = slot
        booking.save()
        ScheduleSlot.objects.filter(pk=slot.pk).update(booked_count=F('booked_count') + 1)
        messages.success(request, 'Запись создана.')
        return redirect('accounts:my_bookings')

    context = {
        'slot': slot,
        'form': form,
        'back_url': back_url,
        'free_places': max(slot.capacity - slot.booked_count, 0),
    }
    return render(request, 'schedule/book.html', context)


@login_required
def cancel_booking(request, pk):
    booking = get_object_or_404(Booking, pk=pk, user=request.user)
    booking.cancel()
    messages.info(request, 'Запись отменена.')
    return redirect('accounts:my_bookings')
