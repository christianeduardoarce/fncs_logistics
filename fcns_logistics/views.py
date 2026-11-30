from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
<<<<<<< HEAD
from django.db.models import Count, Sum
=======
from django.db.models import Sum
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm, RouteForm
from .models import Expense, Route, Truck

User = get_user_model()


def _es_admin(user):
    return getattr(user, 'role', None) == 'ADMIN' or user.is_superuser


def _denegar_acceso(request, mensaje):
    return render(
        request,
        'fcns_logistics/403.html',
        {'mensaje': mensaje},
        status=403,
    )


class CustomLoginView(LoginView):
    template_name = 'fcns_logistics/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'fcns_logistics:login'


@login_required
def dashboard_view(request):
    if getattr(request.user, 'role', None) == 'DRIVER':
        routes = Route.objects.filter(driver=request.user)
        expenses = Expense.objects.filter(route__driver=request.user)
    else:
        routes = Route.objects.all()
        expenses = Expense.objects.all()

    total_routes = routes.count()
    total_expenses_count = expenses.count()
    total_expenses_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0
    total_trucks = Truck.objects.count()
    total_drivers = User.objects.filter(role='DRIVER').count()

    context = {
        'routes': routes,
        'total_routes': total_routes,
        'total_expenses_count': total_expenses_count,
        'total_expenses_amount': total_expenses_amount,
        'total_trucks': total_trucks,
        'total_drivers': total_drivers,
    }
    return render(request, 'fcns_logistics/dashboard.html', context)


@login_required
def add_expense_view(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            expense = form.save(commit=False)
            if (
                getattr(request.user, 'role', None) == 'DRIVER'
                and expense.route.driver != request.user
            ):
                return _denegar_acceso(
                    request,
                    "No puedes registrar gastos en una ruta asignada a otro conductor.",
                )
            expense.save()
            messages.success(request, "Gasto registrado correctamente.")
<<<<<<< HEAD
            return redirect('fcns_logistics:expenses_total')
=======
            return redirect('fcns_logistics:dashboard')
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575
    else:
        form = ExpenseForm(user=request.user)

    return render(request, 'fcns_logistics/add_expense.html', {'form': form})


<<<<<<< HEAD
@login_required
def expenses_total_view(request):
    if getattr(request.user, 'role', None) == 'DRIVER':
        expenses = Expense.objects.filter(route__driver=request.user).select_related('route', 'route__truck')
    else:
        expenses = Expense.objects.all().select_related('route', 'route__truck')

    total_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0
    total_count = expenses.count()

    por_categoria = (
        expenses.values('category')
        .annotate(total=Sum('amount'), cantidad=Count('id'))
        .order_by('-total')
    )

    context = {
        'expenses': expenses,
        'total_amount': total_amount,
        'total_count': total_count,
        'por_categoria': por_categoria,
    }
    return render(request, 'fcns_logistics/expenses_total.html', context)


=======
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575
@login_required
def route_detail_view(request, pk):
    route = get_object_or_404(Route, pk=pk)
    if getattr(request.user, 'role', None) == 'DRIVER' and route.driver != request.user:
        return _denegar_acceso(
            request,
            "No tienes permiso para consultar una ruta asignada a otro conductor.",
        )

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
        return _denegar_acceso(
            request,
            "Solo los administradores pueden crear nuevas rutas.",
        )

    if request.method == 'POST':
        form = RouteForm(request.POST)
        if form.is_valid():
            ruta = form.save()
            messages.success(
                request,
                f"Ruta '{ruta.origin} → {ruta.destination}' creada exitosamente.",
            )
            return redirect('fcns_logistics:dashboard')
    else:
        form = RouteForm()

    return render(request, 'fcns_logistics/route_form.html', {'form': form})


@login_required
def edit_route_view(request, pk):
    if not _es_admin(request.user):
        return _denegar_acceso(
            request,
            "Solo los administradores pueden editar rutas existentes.",
        )

    route = get_object_or_404(Route, pk=pk)
    if request.method == 'POST':
        form = RouteForm(request.POST, instance=route)
        if form.is_valid():
            ruta = form.save()
            messages.success(
                request,
                f"Ruta '{ruta.origin} → {ruta.destination}' actualizada correctamente.",
            )
            return redirect('fcns_logistics:dashboard')
    else:
        form = RouteForm(instance=route)

    return render(
        request,
        'fcns_logistics/route_form.html',
        {'form': form, 'is_edit': True, 'route': route},
    )


@login_required
def delete_route_view(request, pk):
    if not _es_admin(request.user):
        return _denegar_acceso(
            request,
            "Solo los administradores pueden eliminar rutas.",
        )

    route = get_object_or_404(Route, pk=pk)
    if request.method == 'POST':
        nombre_ruta = f"{route.origin} → {route.destination}"
        route.delete()
        messages.warning(request, f"La ruta '{nombre_ruta}' fue eliminada.")
        return redirect('fcns_logistics:dashboard')

    return render(request, 'fcns_logistics/route_confirm_delete.html', {'route': route})