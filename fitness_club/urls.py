from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views

from accounts.views import logout_view
from django.urls import include, path, re_path

from trainers.views import TrainerDetailView

urlpatterns = [
    path('__debug__/', include('debug_toolbar.urls')),
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('clubs/', include('clubs.urls')),
    path('trainers/', include('trainers.urls')),
    path('memberships/', include('memberships.urls')),
    path('schedule/', include('schedule.urls')),
    path('accounts/', include('accounts.urls')),
    path('login/', auth_views.LoginView.as_view(template_name='accounts/login.html'), name='login'),
    path('logout/', logout_view, name='logout'),
    re_path(r'^trainer-regex/(?P<slug>[-a-zA-Z0-9_]+)/$', TrainerDetailView.as_view(), name='trainer_detail_regex'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
