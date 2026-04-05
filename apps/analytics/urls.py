from django.urls import path
from . import views

urlpatterns = [
    path('summary/', views.SummaryView.as_view(), name='analytics_summary'),
    path('by-category/', views.CategoryBreakdownView.as_view(), name='analytics_by_category'),
    path('monthly/', views.MonthlyBreakdownView.as_view(), name='analytics_monthly'),
    path('recent/', views.RecentActivityView.as_view(), name='analytics_recent'),
]