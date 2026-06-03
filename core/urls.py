from django.urls import path

from .views import (
    home_view,
    privacy_policy_view,
    requirements_map_view,
    user_agreement_view,
)

urlpatterns = [
    path('', home_view, name='home'),
    path('requirements-map/', requirements_map_view, name='requirements_map'),
    path('privacy-policy/', privacy_policy_view, name='privacy_policy'),
    path('user-agreement/', user_agreement_view, name='user_agreement'),
]
