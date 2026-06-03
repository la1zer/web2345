from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from core.demo_content import FAQ_ITEMS, build_plan_ui

from .forms import PurchaseMembershipForm
from .models import MembershipPlan


def membership_list(request):
    plans = list(MembershipPlan.active.select_related('club').order_by('price'))
    for plan in plans:
        plan.ui = build_plan_ui(plan)
    context = {
        'plans': plans,
        'faq_items': FAQ_ITEMS,
    }
    return render(request, 'memberships/list.html', context)


def membership_detail(request, slug):
    plan = get_object_or_404(MembershipPlan.objects.select_related('club'), slug=slug)
    return render(request, 'memberships/detail.html', {'plan': plan})


@login_required
def buy_membership(request, slug):
    plan = get_object_or_404(MembershipPlan, slug=slug, status=MembershipPlan.Status.ACTIVE)
    form = PurchaseMembershipForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save(commit=True, user=request.user, plan=plan)
        messages.success(request, 'Абонемент успешно оформлен.')
        return redirect('accounts:my_memberships')
    return render(request, 'memberships/buy.html', {'plan': plan, 'form': form})
