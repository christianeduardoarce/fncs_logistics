from django.urls import path
<<<<<<< HEAD
from . import views
=======
from .views import (
    dashboard_view,
    add_expense_view,
    route_detail_view,
    create_route_view,
    edit_route_view,
    delete_route_view,
    CustomLoginView,
    CustomLogoutView,
)
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575

app_name = 'fcns_logistics'

urlpatterns = [
<<<<<<< HEAD
    path('', views.dashboard_view, name='dashboard'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.CustomLogoutView.as_view(), name='logout'),
    path('rutas/nueva/', views.create_route_view, name='create_route'),
    path('rutas/<uuid:pk>/', views.route_detail_view, name='route_detail'),
    path('rutas/<uuid:pk>/editar/', views.edit_route_view, name='edit_route'),
    path('rutas/<uuid:pk>/eliminar/', views.delete_route_view, name='delete_route'),
    path('gastos/nuevo/', views.add_expense_view, name='add_expense'),
    path('gastos/total/', views.expenses_total_view, name='expenses_total'),
=======
    path('', dashboard_view, name='dashboard'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('gastos/nuevo/', add_expense_view, name='add_expense'),
    path('rutas/nueva/', create_route_view, name='create_route'),
    path('ruta/<uuid:pk>/', route_detail_view, name='route_detail'),
    path('ruta/<uuid:pk>/editar/', edit_route_view, name='edit_route'),
    path('ruta/<uuid:pk>/eliminar/', delete_route_view, name='delete_route'),
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575
]