from django.contrib import messages
from django.contrib.auth import get_user_model, login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ExpenseForm, RouteForm, SignUpForm
from .models import Expense, Route, Truck

User = get_user_model()


def _es_superusuario(user):
    return bool(user.is_authenticated and user.is_superuser)


def _denegar_acceso(request, mensaje):
    return render(
        request,
        'fcns_logistics/403.html',
        {'mensaje': mensaje},
        status=403,
    )


def _usuario_puede_gestionar_gasto(user, expense):
    if _es_superusuario(user):
        return True
    return expense.route.driver_id == user.id


class CustomLoginView(LoginView):
    template_name = 'fcns_logistics/login.html'
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    next_page = 'fcns_logistics:login'


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            new_user = form.save()
            if not request.user.is_authenticated:
                login(request, new_user)
                messages.success(
                    request,
                    f"Cuenta creada para '{new_user.username}'. Bienvenido.",
                )
            else:
                messages.success(
                    request,
                    f"Cuenta '{new_user.username}' creada correctamente.",
                )
            return redirect('fcns_logistics:dashboard')
    else:
        form = SignUpForm()

    return render(request, 'fcns_logistics/signup.html', {'form': form})


@login_required
def dashboard_view(request):
    es_super = _es_superusuario(request.user)

    if es_super:
        routes = Route.objects.all().select_related('truck', 'driver')
        expenses = Expense.objects.all()
        drivers = User.objects.filter(role='DRIVER')
    else:
        routes = Route.objects.filter(driver=request.user).select_related('truck', 'driver')
        expenses = Expense.objects.filter(route__driver=request.user)
        drivers = User.objects.none()

    # Filtros GET para rutas
    q = (request.GET.get('q') or '').strip()
    status_filter = (request.GET.get('status') or '').strip()
    driver_filter = (request.GET.get('driver') or '').strip()

    if q:
        routes = (
            routes.filter(origin__icontains=q)
            | routes.filter(destination__icontains=q)
            | routes.filter(truck__license_plate__icontains=q)
        ).distinct()

    if status_filter:
        routes = routes.filter(status=status_filter)

    if driver_filter and es_super:
        routes = routes.filter(driver__id=driver_filter)

    total_routes = routes.count()
    total_expenses_count = expenses.count()
    total_expenses_amount = expenses.aggregate(total=Sum('amount'))['total'] or 0
    total_trucks = Truck.objects.count()
    total_drivers = User.objects.filter(role='DRIVER').count()

    status_field = Route._meta.get_field('status')
    status_choices = status_field.choices if status_field.choices else []

    context = {
        'routes': routes,
        'es_superusuario': es_super,
        'total_routes': total_routes,
        'total_expenses_count': total_expenses_count,
        'total_expenses_amount': total_expenses_amount,
        'total_trucks': total_trucks,
        'total_drivers': total_drivers,
        'status_choices': status_choices,
        'drivers_list': drivers,
        'filtro_q': q,
        'filtro_status': status_filter,
        'filtro_driver': driver_filter,
    }
    return render(request, 'fcns_logistics/dashboard.html', context)


@login_required
def add_expense_view(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST, user=request.user)
        if form.is_valid():
            expense = form.save(commit=False)
            if not _es_superusuario(request.user) and expense.route.driver_id != request.user.id:
                return _denegar_acceso(
                    request,
                    "No puedes registrar gastos en una ruta que no te pertenece.",
                )
            expense.save()
            messages.success(request, "Gasto registrado correctamente.")
            return redirect('fcns_logistics:expenses_total')
    else:
        form = ExpenseForm(user=request.user)

    return render(request, 'fcns_logistics/add_expense.html', {'form': form})


@login_required
def expenses_total_view(request):
    if _es_superusuario(request.user):
        expenses_qs = Expense.objects.all().select_related('route', 'route__truck', 'route__driver')
        available_routes = Route.objects.all()
    else:
        expenses_qs = Expense.objects.filter(route__driver=request.user).select_related(
            'route', 'route__truck', 'route__driver'
        )
        available_routes = Route.objects.filter(driver=request.user)

    # Filtros GET para gastos
    category_filter = (request.GET.get('category') or '').strip()
    route_filter = (request.GET.get('route') or '').strip()
    q = (request.GET.get('q') or '').strip()

    if category_filter:
        expenses_qs = expenses_qs.filter(category=category_filter)

    if route_filter:
        expenses_qs = expenses_qs.filter(route__id=route_filter)

    if q:
        expenses_qs = (
            expenses_qs.filter(description__icontains=q)
            | expenses_qs.filter(route__origin__icontains=q)
            | expenses_qs.filter(route__destination__icontains=q)
        ).distinct()

    expenses_list = []
    subtotal_general = 0

    for expense in expenses_qs:
        unit_price = getattr(expense, 'unit_amount', None)
        quantity = getattr(expense, 'quantity', None)

        if unit_price is not None and quantity is not None:
            subtotal = unit_price * quantity
        else:
            subtotal = expense.amount or 0

        subtotal_general += subtotal
        expenses_list.append({
            'obj': expense,
            'unit_price': unit_price,
            'quantity': quantity,
            'subtotal': subtotal,
        })

    total_general = subtotal_general
    total_count = len(expenses_list)

    por_categoria = (
        expenses_qs.values('category')
        .annotate(total=Sum('amount'), cantidad=Count('id'))
        .order_by('-total')
    )

    category_field = Expense._meta.get_field('category')
    category_choices = category_field.choices if category_field.choices else []

    context = {
        'expenses_items': expenses_list,
        'expenses': expenses_qs,
        'subtotal_general': subtotal_general,
        'total_general': total_general,
        'total_amount': total_general,
        'total_count': total_count,
        'por_categoria': por_categoria,
        'available_routes': available_routes,
        'category_choices': category_choices,
        'filtro_category': category_filter,
        'filtro_route': route_filter,
        'filtro_q': q,
    }
    return render(request, 'fcns_logistics/expenses_total.html', context)


@login_required
def delete_expense_view(request, pk):
    expense = get_object_or_404(Expense, pk=pk)

    if not _usuario_puede_gestionar_gasto(request.user, expense):
        return _denegar_acceso(
            request,
            "No tienes permiso para eliminar un gasto que pertenece a otro usuario.",
        )

    if request.method == 'POST':
        monto = expense.amount
        categoria = (
            expense.get_category_display()
            if hasattr(expense, 'get_category_display')
            else expense.category
        )
        expense.delete()
        messages.warning(
            request,
            f"Gasto eliminado ({categoria} - ${monto}). Los totales se han actualizado.",
        )
        return redirect('fcns_logistics:expenses_total')

    return render(request, 'fcns_logistics/expense_confirm_delete.html', {'expense': expense})


@login_required
def route_detail_view(request, pk):
    route = get_object_or_404(Route, pk=pk)
    if not _es_superusuario(request.user) and route.driver_id != request.user.id:
        return _denegar_acceso(
            request,
            "No tienes permiso para ver esta ruta.",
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
            'es_superusuario': _es_superusuario(request.user),
        },
    )


@login_required
def create_route_view(request):
    if not _es_superusuario(request.user):
        return _denegar_acceso(
            request,
            "Solo el superusuario puede crear nuevas rutas.",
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
    if not _es_superusuario(request.user):
        return _denegar_acceso(
            request,
            "Solo el superusuario puede editar rutas.",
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
    if not _es_superusuario(request.user):
        return _denegar_acceso(
            request,
            "Solo el superusuario puede eliminar rutas.",
        )

    route = get_object_or_404(Route, pk=pk)
    if request.method == 'POST':
        nombre_ruta = f"{route.origin} → {route.destination}"
        route.delete()
        messages.warning(request, f"La ruta '{nombre_ruta}' fue eliminada.")
        return redirect('fcns_logistics:dashboard')

    return render(request, 'fcns_logistics/route_confirm_delete.html', {'route': route})