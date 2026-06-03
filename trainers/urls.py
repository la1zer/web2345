from django.urls import path

from .views import TrainerCreateView, TrainerDeleteView, TrainerDetailView, TrainerUpdateView, trainer_list

app_name = 'trainers'

urlpatterns = [
    path('', trainer_list, name='list'),
    path('add/', TrainerCreateView.as_view(), name='add'),
    path('<slug:slug>/', TrainerDetailView.as_view(), name='detail'),
    path('<slug:slug>/edit/', TrainerUpdateView.as_view(), name='edit'),
    path('<slug:slug>/delete/', TrainerDeleteView.as_view(), name='delete'),
]
