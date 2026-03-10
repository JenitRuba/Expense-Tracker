from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView,LoginView

urlpatterns = [
    path('', views.home, name='home'),
    path('add-category/', views.add_category, name='add_category'),
    path('add-expense/', views.add_expense, name='add_expense'),
    path('edit-expense/<int:expense_id>/', views.edit_expense, name='edit_expense'),
    path('delete-expense/<int:expense_id>/', views.delete_expense, name='delete_expense'),
    path('add-budget/', views.add_budget, name='add_budget'),
    path('edit-budget/<int:budget_id>/', views.edit_budget, name='edit_budget'),
    path('delete-budget/<int:budget_id>/', views.delete_budget, name='delete_budget'),
    path('add-income/', views.add_income, name='add_income'),
    path('export-report/', views.export_report, name='export_report'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
    path('login/', LoginView.as_view(template_name='login.html'), name='login'),
    path('register/',views.register,name='register'),
]