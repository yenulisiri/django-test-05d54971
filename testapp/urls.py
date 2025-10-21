from django.urls import path
from . import views

urlpatterns = [
    path('calculate/', views.CalculationAPIView.as_view(), name='calculate'),
    path('state/', views.CalculatorStateAPIView.as_view(), name='calculator_state'),
]