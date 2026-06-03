from django.urls import path

from .views import logout_view, my_bookings, my_memberships, profile_edit_view, profile_view, register_view

app_name = 'accounts'

urlpatterns = [
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout_page'),
    path('profile/', profile_view, name='profile'),
    path('profile/edit/', profile_edit_view, name='profile_edit'),
    path('my-bookings/', my_bookings, name='my_bookings'),
    path('my-memberships/', my_memberships, name='my_memberships'),
]
