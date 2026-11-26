from django.urls import path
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

app_name = 'fcns_logistics'

urlpatterns = [
    path('', dashboard_view, name='dashboard'),
    path('login/', CustomLoginView.as_view(), name='login'),
    path('logout/', CustomLogoutView.as_view(), name='logout'),
    path('gastos/nuevo/', add_expense_view, name='add_expense'),
    path('rutas/nueva/', create_route_view, name='create_route'),
    path('ruta/<uuid:pk>/', route_detail_view, name='route_detail'),
    path('ruta/<uuid:pk>/editar/', edit_route_view, name='edit_route'),
    path('ruta/<uuid:pk>/eliminar/', delete_route_view, name='delete_route'),
]