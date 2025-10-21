from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation, CalculatorState


class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = '__all__'


class CalculatorStateSerializer(serializers.ModelSerializer):
    class Meta:
        model = CalculatorState
        fields = '__all__'


class PerformCalculationSerializer(serializers.Serializer):
    num1 = serializers.FloatField(required=True)
    num2 = serializers.FloatField(required=True)
    operation = serializers.ChoiceField(choices=['add', 'subtract', 'multiply', 'divide'], required=True)