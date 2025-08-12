from django.urls import path
from .views import NotificationListView, NotificationDetailView, NotificationMarkAsReadView

app_name = 'notifications'

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification_list'),
    path('<int:pk>/', NotificationDetailView.as_view(), name='notification_detail'),
    path('mark-as-read/<int:pk>/', NotificationMarkAsReadView.as_view(), name='notification_mark_as_read'),
]
