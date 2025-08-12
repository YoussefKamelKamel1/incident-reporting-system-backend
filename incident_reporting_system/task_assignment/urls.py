from django.urls import path
from .views import   get_assigned_reports

app_name = "assign"
urlpatterns = [
    #path('auto_assign/', auto_assign_tasks, name='auto_assign_tasks'),
    path('api/assigned-reports/', get_assigned_reports, name='get_assigned_reports'),
]
