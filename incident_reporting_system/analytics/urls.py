from django.urls import path
from . import views
from .views import dashboard_view
app_name = "analytics"
urlpatterns = [
    # path('incident-type-distribution/', views.incident_type_distribution, name='incident_type_distribution'),
    # path('severity-distribution/', views.severity_distribution, name='severity_distribution'),
    path('incident_type_distribution/', views.incident_type_distribution, name='incident_type_distribution'),
    path('severity_distribution/', views.severity_distribution, name='severity_distribution'),
    path('status_distribution/', views.status_distribution, name='status_distribution'),
    path('score_averages/', views.score_averages, name='score_averages'),
    path('task_completion_rate/', views.task_completion_rate, name='task_completion_rate'),
    path('top_incident_types/', views.top_incident_types, name='top_incident_types'),
    path('handler_performance/', views.handler_performance, name='handler_performance'),
    path('assignment_load/', views.assignment_load, name='assignment_load'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('refresh_scores/', views.refresh_scores, name='refresh_scores')
]