from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('plots/', views.plot_list, name='plot_list'),
    path('plots/create/', views.plot_create, name='plot_create'),
    path('plots/<str:pk>/', views.plot_detail, name='plot_detail'),
    path('plots/<str:pk>/update/', views.plot_update, name='plot_update'),
    path('plots/<str:pk>/delete/', views.plot_delete, name='plot_delete'),
]
