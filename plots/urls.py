from django.urls import path
from . import views
 
urlpatterns = [
    # Auth
    path('login/',  views.login_view,  name='login'),
    path('logout/', views.logout_view, name='logout'),
 
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    path('estates/', views.estates, name='estates'),

 path('documents/<int:pk>/delete/', views.document_delete, name='document_delete'),
    # Plots
    path('plots/',                  views.plot_list,   name='plot_list'),
    path('plots/create/',           views.plot_create, name='plot_create'),
    path('plots/<str:pk>/',         views.plot_detail, name='plot_detail'),
    path('plots/<str:pk>/update/',  views.plot_update, name='plot_update'),
    path('plots/<str:pk>/delete/',  views.plot_delete, name='plot_delete'),
 
    # User Management (admin only)
    path('users/',               views.user_list,   name='user_list'),
    path('users/create/',        views.user_create, name='user_create'),
    path('users/<int:pk>/edit/', views.user_edit,   name='user_edit'),
    path('users/<int:pk>/delete/', views.user_delete, name='user_delete'),

    path('excel-upload/',      views.excel_upload,      name='excel_upload'),
path('download-template/', views.download_template, name='download_template'),
]
