from django.urls import path

from .views import book_slot, cancel_booking, schedule_list

app_name = 'schedule'

urlpatterns = [
    path('', schedule_list, name='list'),
    path('book/<int:pk>/', book_slot, name='book'),
    path('cancel/<int:pk>/', cancel_booking, name='cancel'),
]
