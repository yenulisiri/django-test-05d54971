from django.test import TestCase
from rest_framework.exceptions import ValidationError
from django.contrib.auth.models import User
from testapp.models import Calculation, CalculatorState
from testapp.serializers import CalculationSerializer, CalculatorStateSerializer, PerformCalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )

    def test_calculation_serializer_valid_data(self):
        """Test CalculationSerializer with valid data."""
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'add',
            'result': 15.7
        }
        serializer = CalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['num1'], 10.5)
        self.assertEqual(serializer.validated_data['num2'], 5.2)
        self.assertEqual(serializer.validated_data['operation'], 'add')
        self.assertEqual(serializer.validated_data['result'], 15.7)

    def test_calculation_serializer_invalid_data(self):
        """Test CalculationSerializer with invalid data."""
        data = {
            'num1': 'abc',
            'num2': 5.2,
            'operation': 'add',
            'result': 15.7
        }
        serializer = CalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_calculatorstate_serializer_valid_data(self):
        """Test CalculatorStateSerializer with valid data."""
        data = {'current_result': 20.0}
        serializer = CalculatorStateSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['current_result'], 20.0)

    def test_calculatorstate_serializer_invalid_data(self):
        """Test CalculatorStateSerializer with invalid data."""
        data = {'current_result': 'abc'}
        serializer = CalculatorStateSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('current_result', serializer.errors)

    def test_performcalculation_serializer_valid_data(self):
        """Test PerformCalculationSerializer with valid data."""
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'add'
        }
        serializer = PerformCalculationSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        self.assertEqual(serializer.validated_data['num1'], 10.5)
        self.assertEqual(serializer.validated_data['num2'], 5.2)
        self.assertEqual(serializer.validated_data['operation'], 'add')

    def test_performcalculation_serializer_invalid_data(self):
        """Test PerformCalculationSerializer with invalid data."""
        data = {
            'num1': 'abc',
            'num2': 5.2,
            'operation': 'add'
        }
        serializer = PerformCalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('num1', serializer.errors)

    def test_performcalculation_serializer_invalid_operation(self):
        """Test PerformCalculationSerializer with invalid operation."""
        data = {
            'num1': 10.5,
            'num2': 5.2,
            'operation': 'invalid'
        }
        serializer = PerformCalculationSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('operation', serializer.errors)