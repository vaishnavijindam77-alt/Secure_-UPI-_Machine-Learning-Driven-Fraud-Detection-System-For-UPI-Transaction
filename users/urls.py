from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('predict/', views.predict_fraud, name='predict'),
    path('history/', views.history, name='history'),      # ⭐ LEVEL 1
    path('dashboard/', views.dashboard, name='dashboard'),# ⭐ LEVEL 2
    path('logout/', views.logout_view, name='logout'),
]
