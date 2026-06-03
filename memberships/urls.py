from django.urls import path

from .views import buy_membership, membership_detail, membership_list

app_name = 'memberships'

urlpatterns = [
    path('', membership_list, name='list'),
    path('<slug:slug>/', membership_detail, name='detail'),
    path('<slug:slug>/buy/', buy_membership, name='buy'),
]
