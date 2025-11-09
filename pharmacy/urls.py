from django.urls import path
from . import views

app_name = "pharmacy"

urlpatterns = [
    path("", views.login_register, name="login_register"),
    path("logout/", views.logout_view, name="logout"),
    path("base/", views.base, name="base"),  ## base.html landing page after login
    path("dashboard/", views.dashboard, name="dashboard"),

    path("sales/new/", views.sales_new, name="sales_new"),
    path("sales/list/", views.sales_list, name="sales_list"),

    #path("medicine/add/", views.medicine_add, name="medicine_add"),
    #path("medicine/edit/<int:pk>/", views.medicine_edit, name="medicine_edit"),

    #path("stock/adjustment/", views.stock_adjustment, name="stock_adjustment"),
   # path("audit/logs/", views.audit_log, name="audit_log"),
]
