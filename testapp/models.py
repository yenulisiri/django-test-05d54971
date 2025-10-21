from django.db import models
from django.contrib.auth.models import User


class Calculation(models.Model):
    num1 = models.FloatField()
    num2 = models.FloatField()
    operation = models.CharField(max_length=20)  # 'add', 'subtract', 'multiply', 'divide'
    result = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.num1} {self.operation} {self.num2} = {self.result}"


class CalculatorState(models.Model):
    current_result = models.FloatField(default=0.0)

    def __str__(self):
        return f"Current Result: {self.current_result}"