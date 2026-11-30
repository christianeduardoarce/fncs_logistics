from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Truck, Route, Expense

admin.site.register(User, UserAdmin)
admin.site.register(Truck)
admin.site.register(Route)
admin.site.register(Expense)