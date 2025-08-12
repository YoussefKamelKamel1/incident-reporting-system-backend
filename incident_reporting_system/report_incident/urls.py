from django.urls import path
from . import views

urlpatterns = [
    # Define your report-related views here
    path('submit/', views.submit_report, name='submit_report'),
    path('my_reports/', views.my_reports, name='my_reports'),
    path('review_reports/', views.review_reports, name='review_reports'),
    path('update_report_status/<int:report_id>/', views.update_report_status, name='update_report_status'),
    path('report_detail/<int:report_id>/', views.report_detail, name='report_detail'),
    path('incidents_in_review/', views.incidents_in_review, name='incidents_in_review'),
     path('api/pending-locations/', views.pending_report_locations, name='pending_report_locations'),
    path('add_comment/<int:report_id>/', views.add_comment, name='add_comment'),
    path('update_report_scores/<int:report_id>/', views.update_report_scores, name='update_report_scores'),
    path('vote_report/<int:report_id>/', views.vote_report, name='vote_report'),
    path('edit_or_remove_comment/<int:report_id>/', views.edit_or_remove_comment, name='edit_or_remove_comment'),
    path('incident-feed/', views.incident_feed, name='incident_feed'),
]
