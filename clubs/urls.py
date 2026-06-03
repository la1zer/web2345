from django.urls import path

from .views import club_detail, club_list, set_selected_club

app_name = 'clubs'

urlpatterns = [
    path('', club_list, name='list'),
    path('<slug:slug>/', club_detail, name='detail'),
    path('<slug:slug>/select/', set_selected_club, name='select'),
]
