from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation, CalculatorState
import json

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculate')
        self.calculator_state_url = reverse('calculator_state')
        self.client.force_authenticate(user=self.user)

    def test_calculator_state_get(self):
        """Test retrieving the current calculator state."""
        response = self.client.get(self.calculator_state_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)

        state = CalculatorState.objects.get(pk=1)
        state.current_result = 25.5
        state.save()

        response = self.client.get(self.calculator_state_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 25.5)

    def test_calculator_state_post(self):
        """Test resetting the calculator state to 0.0."""
        state = CalculatorState.objects.get(pk=1)
        state.current_result = 25.5
        state.save()

        response = self.client.post(self.calculator_state_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['current_result'], 0.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_post_addition_positive(self):
        """TC001: Addition API returns correct sum and persists result"""
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 15.7)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, 15.7)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 15.7)

    def test_calculation_post_addition_negative(self):
        """TC002: Addition API handles negative numbers correctly and persists"""
        data = {'num1': -10.5, 'num2': -5.2, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -15.7)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, -10.5)
        self.assertEqual(calculation.num2, -5.2)
        self.assertEqual(calculation.operation, 'add')
        self.assertEqual(calculation.result, -15.7)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, -15.7)

    def test_calculation_post_invalid_input(self):
        """TC003: Addition API rejects invalid input data type"""
        data = {'num1': 'abc', 'num2': 5.2, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_post_subtraction_positive(self):
        """TC001: Calculate and Persist Valid Subtraction"""
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, 10.5)
        self.assertEqual(calculation.num2, 5.2)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertEqual(calculation.result, 5.3)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 5.3)

    def test_calculation_post_subtraction_negative_numbers(self):
        """TC002: Subtraction with Negative Numbers"""
        data = {'num1': -5.0, 'num2': 2.5, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -7.5)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, -5.0)
        self.assertEqual(calculation.num2, 2.5)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertEqual(calculation.result, -7.5)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, -7.5)

    def test_calculation_post_subtraction_invalid_input(self):
        """TC003: Reject Invalid Input - Non-Numeric Operands"""
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_post_subtraction_division_by_zero(self):
        """TC004: Reject Division by Zero (during subtraction) - N/A in subtraction, so just test regular subtraction"""
        data = {'num1': 10.0, 'num2': 10.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 0.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 10.0)
        self.assertEqual(calculation.operation, 'subtract')
        self.assertEqual(calculation.result, 0.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_post_multiplication_successful(self):
        """TC001: Successful Multiplication and Persistence"""
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, 2.5)
        self.assertEqual(calculation.num2, 4.0)
        self.assertEqual(calculation.operation, 'multiply')
        self.assertEqual(calculation.result, 10.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 10.0)

    def test_calculation_post_multiplication_negative(self):
        """TC002: Multiplication with Negative Numbers"""
        data = {'num1': -2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -10.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, -2.5)
        self.assertEqual(calculation.num2, 4.0)
        self.assertEqual(calculation.operation, 'multiply')
        self.assertEqual(calculation.result, -10.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, -10.0)

    def test_calculation_post_multiplication_invalid_input(self):
        """TC003: Reject Multiplication with Invalid Input"""
        data = {'num1': 'abc', 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)
    
    def test_calculation_post_division_successful(self):
        """TC001: Perform and Persist Valid Division"""
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, 10.0)
        self.assertEqual(calculation.num2, 2.0)
        self.assertEqual(calculation.operation, 'divide')
        self.assertEqual(calculation.result, 5.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 5.0)

    def test_calculation_post_division_negative(self):
        """TC002: Handle Division with Negative Numbers"""
        data = {'num1': -10.0, 'num2': -2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

        calculation = Calculation.objects.latest('timestamp')
        self.assertEqual(calculation.num1, -10.0)
        self.assertEqual(calculation.num2, -2.0)
        self.assertEqual(calculation.operation, 'divide')
        self.assertEqual(calculation.result, 5.0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 5.0)

    def test_calculation_post_division_by_zero(self):
        """TC003: Reject Division by Zero"""
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('error', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_post_division_invalid_data_type(self):
        """TC004: Reject Invalid Data Types"""
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num1', response.data)

        self.assertEqual(Calculation.objects.count(), 0)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 0.0)

    def test_calculation_get_list_all(self):
        """Test get for listing all calculations (history)"""
        Calculation.objects.create(num1=10.0, num2=2.0, operation='add', result=12.0)
        Calculation.objects.create(num1=5.0, num2=3.0, operation='subtract', result=2.0)

        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2) # Check 2 calculations are listed

        self.assertEqual(response.data[0]['num1'], 10.0)
        self.assertEqual(response.data[0]['num2'], 2.0)
        self.assertEqual(response.data[0]['operation'], 'add')
        self.assertEqual(response.data[0]['result'], 12.0)

    def test_unauthenticated_access(self):
        """TC004: Addition API rejects request when authentication token is invalid"""
        unauthenticated_client = APIClient()
        
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'add'}
        response = unauthenticated_client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

        self.assertEqual(Calculation.objects.count(), 2)

        state = CalculatorState.objects.get(pk=1)
        self.assertEqual(state.current_result, 2.0)