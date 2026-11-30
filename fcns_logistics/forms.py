from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Expense, Route, User


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label='Correo electrónico')

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']
        labels = {
            'username': 'Usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Correo electrónico',
            'password1': 'Contraseña',
            'password2': 'Confirmar contraseña',
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        if hasattr(user, 'role'):
            user.role = 'DRIVER'
        user.is_staff = False
        user.is_superuser = False
        if commit:
            user.save()
        return user


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['origin', 'destination', 'truck', 'driver', 'status', 'departure_date']
        labels = {
            'origin': 'Origen',
            'destination': 'Destino',
            'truck': 'Camión',
            'driver': 'Conductor',
            'status': 'Estado',
            'departure_date': 'Fecha de Salida',
        }
        widgets = {
            'departure_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['driver'].queryset = User.objects.filter(role='DRIVER')


class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['route', 'category', 'amount', 'description']
        labels = {
            'route': 'Ruta',
            'category': 'Categoría',
            'amount': 'Monto ($)',
            'description': 'Descripción',
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user is not None and not user.is_superuser:
            self.fields['route'].queryset = Route.objects.filter(driver=user)
        else:
            self.fields['route'].queryset = Route.objects.all()