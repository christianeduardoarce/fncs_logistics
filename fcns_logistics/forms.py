from django import forms
from .models import Expense, Route, User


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
<<<<<<< HEAD
        labels = {
            'route': 'Ruta',
            'category': 'Categoría',
            'amount': 'Monto ($)',
            'description': 'Descripción',
        }
=======
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
<<<<<<< HEAD
        if user is not None and getattr(user, 'role', None) == 'DRIVER':
            self.fields['route'].queryset = Route.objects.filter(driver=user)
        else:
            self.fields['route'].queryset = Route.objects.all()
=======
        if user and getattr(user, 'role', None) == 'DRIVER':
            self.fields['route'].queryset = Route.objects.filter(driver=user)


class RouteForm(forms.ModelForm):
    class Meta:
        model = Route
        fields = ['origin', 'destination', 'truck', 'driver', 'status', 'departure_date']
        widgets = {
            'departure_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if 'driver' in self.fields:
            self.fields['driver'].queryset = self.fields['driver'].queryset.filter(role='DRIVER')
>>>>>>> 713ae3e0b23fce761de62213715f60ea660e2575
