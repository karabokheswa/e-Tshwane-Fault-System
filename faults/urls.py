from django.urls import path
from . import views

urlpatterns = [
    path('report/', views.report_fault, name='report_fault'),
    path('track/<str:reference_number>/', views.track_fault, name='track_fault'),
    path('my-reports/', views.my_reports, name='my_reports'),
]
