from django.shortcuts import redirect, get_object_or_404
from django.views.generic import ListView, DetailView, View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Notification

class NotificationListView(LoginRequiredMixin, ListView):
    """
    Display a list of notifications for the logged-in user.
    """
    model = Notification
    template_name = 'notifications/notification_list.html'
    context_object_name = 'notifications'
    paginate_by = 10  # Optional pagination

    def get_queryset(self):
        return Notification.objects.filter(recipient=self.request.user)

class NotificationDetailView(LoginRequiredMixin, DetailView):
    """
    Display the details of a single notification.
    """
    model = Notification
    template_name = 'notifications/notification_detail.html'
    context_object_name = 'notification'

class NotificationMarkAsReadView(LoginRequiredMixin, View):
    """
    Mark a notification as read.
    """
    def post(self, request, pk, *args, **kwargs):
        notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
        if not notification.is_read:
            notification.is_read = True
            notification.save()
        return redirect('notifications:notification_detail', pk=pk)
