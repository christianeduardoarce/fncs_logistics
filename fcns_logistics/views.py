from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Sum
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm, RouteForm
from .models import Expense, Route


def _es_admin(user):
    return getattr(user, 'role', None) == 'ADMIN' or user.is_superuser


class CustomLoginView(LoginView):
    template_name = 'fcns_logistics/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'fcns_logistics:login'


@login_required
def dashboard_view(request):
    if getattr(request.user, 'role', None) == 'DRIVER':
        routes = Route.objects.filter(driver=request.user)
    else:
        routes = Route.objects.all()

    return render(request, 'fcns_logistics/dashboard.html', {'routes': routes})


@login_required
def add_expense_view(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            form.save()
            return redirect('fcns_logistics:dashboard')
    else:
        form = ExpenseForm(user=request.user)

    return render(request, 'fcns_logistics/add_expense.html', {'form': form})


@login_required
def route_detail_view(request, pk):
    route = get_object_or_404(Route, pk=pk)
    if getattr(request.user, 'role', None) == 'DRIVER' and route.driver != request.user:
        return HttpResponseForbidden("No tienes permiso para ver esta ruta.")

    expenses = Expense.objects.filter(route=route)
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or 0

    return render(
        request,
        'fcns_logistics/route_detail.html',
        {
            'route': route,
            'expenses': expenses,
            'total_expenses': total_expenses,
        },
    )


@login_required
def create_route_view(request):
    if not _es_admin(request.user):
        return HttpResponseForbidden("Solo los administradores pueden crear rutas.")

    if request.method == 'POST':
        form = RouteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('fcns_logistics:dashboard')
    else:
        form = RouteForm()

    return render(request, 'fcns_logistics/route_form.html', {'form': form})


@login_required
def delete_route_view(request, pk):
    if not _es_admin(request.user):
        return HttpResponseForbidden("Solo los administradores pueden eliminar rutas.")

    route = get_object_or_404(Route, pk=pk)
    if request.method == 'POST':
        route.delete()
        return redirect('fcns_logistics:dashboard')

    return render(request, 'fcns_logistics/route_confirm_delete.html', {'route': route})