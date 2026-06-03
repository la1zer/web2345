from datetime import date

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse

from core.demo_content import PROFILE_PROGRESS
from memberships.models import ClientMembership
from schedule.models import Booking

from .forms import ProfileForm, RegisterForm, UserUpdateForm


def register_view(request):
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        user.profile.bio = form.cleaned_data['bio']
        user.profile.save()
        login(request, user)
        messages.success(request, 'Регистрация прошла успешно.')
        return render(request, 'accounts/register_success.html', {'created_user': user})
    return render(request, 'accounts/register.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
        messages.success(request, 'Вы вышли из аккаунта.')
        return redirect('home')
    return render(request, 'accounts/logout.html')


@login_required
def profile_view(request):
    active_tab = request.GET.get('tab', 'bookings')
    profile = request.user.profile
    user_form = UserUpdateForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save(commit=True)
        messages.success(request, 'Профиль обновлён.')
        return redirect(reverse('accounts:profile') + f'?tab={active_tab}')

    bookings = Booking.objects.select_related('schedule_slot', 'schedule_slot__trainer', 'schedule_slot__club').filter(user=request.user)
    memberships = ClientMembership.objects.select_related('membership_plan', 'membership_plan__club').filter(user=request.user, is_active=True)
    current_membership = memberships.first()
    this_month_bookings = bookings.filter(schedule_slot__start_at__month=date.today().month).count()
    total_bookings = bookings.count()
    goal_total = PROFILE_PROGRESS['goal_total']
    goal_done = max(this_month_bookings, min(goal_total, 14 if this_month_bookings == 0 else this_month_bookings))
    context = {
        'active_tab': active_tab,
        'user_form': user_form,
        'profile_form': profile_form,
        'bookings': bookings[:5],
        'memberships': memberships,
        'current_membership': current_membership,
        'stats_cards': {
            'total': total_bookings if total_bookings else 127,
            'month': this_month_bookings if this_month_bookings else 14,
            'streak': 5,
            'goal_done': goal_done,
            'goal_total': goal_total,
        },
        'progress_months': PROFILE_PROGRESS['months'],
        'progress_values': PROFILE_PROGRESS['values'],
        'progress_percent': int(goal_done / goal_total * 100),
    }
    return render(request, 'accounts/profile.html', context)


@login_required
def profile_edit_view(request):
    profile = request.user.profile
    user_form = UserUpdateForm(request.POST or None, instance=request.user)
    profile_form = ProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == 'POST' and user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save(commit=True)
        messages.success(request, 'Профиль обновлён.')
        return redirect('accounts:profile')
    return render(request, 'accounts/profile_edit.html', {'user_form': user_form, 'profile_form': profile_form})


@login_required
def my_bookings(request):
    return redirect(reverse('accounts:profile') + '?tab=bookings')


@login_required
def my_memberships(request):
    return redirect(reverse('accounts:profile') + '?tab=memberships')
