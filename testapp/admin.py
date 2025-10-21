from django.contrib import admin
from .models import Calculation, CalculatorState

admin.site.register(Calculation)
admin.site.register(CalculatorState)