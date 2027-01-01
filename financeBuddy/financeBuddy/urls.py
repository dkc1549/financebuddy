"""Project URL configuration for financeBuddy."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('apps.landing.urls')),
    path('users/', include('apps.users.urls')),
    path('finance/', include('apps.finance.urls')),
    path('dashboard/', include('apps.dashboard.urls')),
    path('alerts/', include('apps.alerts.urls')),
    path('audit/', include('apps.audit.urls')),
    path('logs/', include('apps.logs.urls')),
    path('notifications/', include('apps.notifications.urls')),
    path('reports/', include('apps.reports.urls')),
    path('integrations/', include('apps.integrations.urls')),
    path('settings/', include('apps.settings.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
