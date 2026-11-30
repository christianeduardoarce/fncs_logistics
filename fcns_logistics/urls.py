from django.urls import path
from . import views

app_name = 'fcns_logistics'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('signup/', views.signup_view, name='signup'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('rutas/nueva/', views.create_route_view, name='create_route'),
    path('rutas/<uuid:pk>/', views.route_detail_view, name='route_detail'),
    path('rutas/<uuid:pk>/editar/', views.edit_route_view, name='edit_route'),
    path('rutas/<uuid:pk>/eliminar/', views.delete_route_view, name='delete_route'),
    path('gastos/nuevo/', views.add_expense_view, name='add_expense'),
    path('gastos/total/', views.expenses_total_view, name='expenses_total'),
    path('gastos/<uuid:pk>/eliminar/', views.delete_expense_view, name='delete_expense'),
]