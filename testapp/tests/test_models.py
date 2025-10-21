from django.test import TestCase
from django.core.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation, CalculatorState

class ModelTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_model_creation(self):
        """Test creating a Calculation model instance."""
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=5.2,
            operation='add',
            result=15.7
        )
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.7)
        self.assertIsNotNone(calculation.timestamp)

    def test_calculatorstate_model_creation(self):
        """Test creating a CalculatorState model instance."""
        state = CalculatorState.objects.create(current_result=20.0)
        self.assertEqual(state.current_result, 20.0)

    def test_calculation_str_representation(self):
        """Test the __str__ method of the Calculation model."""
        calculation = Calculation.objects.create(
            num1=10.5,
            num2=5.2,
            operation='add',
            result=15.7
        )
        self.assertEqual(str(calculation), "10.5 add 5.2 = 15.7")

    def test_calculatorstate_str_representation(self):
        """Test the __str__ method of the CalculatorState model."""
        state = CalculatorState.objects.create(current_result=20.0)
        self.assertEqual(str(state), "Current Result: 20.0")