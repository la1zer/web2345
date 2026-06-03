from django.contrib import messages
from django.core.paginator import EmptyPage, PageNotAnInteger, Paginator
from django.db.models import Avg
from django.http import Http404, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views.generic import CreateView, DeleteView, DetailView, UpdateView

from core.demo_content import build_trainer_ui, enrich_slots
from schedule.models import ScheduleSlot

from .forms import TrainerForm
from .models import Trainer


def trainer_list(request):
    qs = Trainer.objects.select_related('club').filter(is_active=True).order_by('full_name')
    average_rating = qs.aggregate(avg_rating=Avg('rating'))['avg_rating']
    paginator = Paginator(qs, 12)
    page = request.GET.get('page', 1)
    try:
        page_obj = paginator.page(page)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    for trainer in page_obj.object_list:
        trainer.ui = build_trainer_ui(trainer)

    return render(request, 'trainers/list.html', {'page_obj': page_obj, 'average_rating': average_rating})


class TrainerDetailView(DetailView):
    model = Trainer
    template_name = 'trainers/detail.html'
    context_object_name = 'trainer'

    def get_object(self, queryset=None):
        trainer = get_object_or_404(Trainer.objects.select_related('club'), slug=self.kwargs['slug'])
        if not trainer.is_active:
            raise Http404('Тренер не найден')
        return trainer

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        trainer = context['trainer']
        context['trainer_ui'] = build_trainer_ui(trainer)
        context['next_slots'] = enrich_slots(
            ScheduleSlot.objects.select_related('club', 'category')
            .filter(trainer=trainer, is_active=True)
            .order_by('start_at')[:3]
        )
        return context


class TrainerCreateView(CreateView):
    model = Trainer
    form_class = TrainerForm
    template_name = 'generic_form.html'
    success_url = reverse_lazy('trainers:list')

    def form_valid(self, form):
        messages.success(self.request, 'Тренер создан.')
        return super().form_valid(form)


class TrainerUpdateView(UpdateView):
    model = Trainer
    form_class = TrainerForm
    template_name = 'generic_form.html'

    def form_valid(self, form):
        messages.success(self.request, 'Тренер обновлен.')
        super().form_valid(form)
        return HttpResponseRedirect(self.object.get_absolute_url())


class TrainerDeleteView(DeleteView):
    model = Trainer
    template_name = 'generic_confirm_delete.html'
    success_url = reverse_lazy('trainers:list')

    def form_valid(self, form):
        messages.success(self.request, 'Тренер удален.')
        return super().form_valid(form)
