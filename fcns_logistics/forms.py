from django import forms
from .models import Expense, Route

class ExpenseForm(forms.ModelForm):
    class Meta:
        model = Expense
        fields = ['route', 'category', 'amount', 'description']

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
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