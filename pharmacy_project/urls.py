# pharmacy_project/urls.py
from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('pharmacy.urls')),

    # Logout uses LOGOUT_REDIRECT_URL from settings.py
   # path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
