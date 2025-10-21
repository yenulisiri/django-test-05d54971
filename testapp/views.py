from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation, CalculatorState
from .serializers import CalculationSerializer, CalculatorStateSerializer, PerformCalculationSerializer


class CalculatorStateAPIView(APIView):
    def get(self, request):
        """
        Retrieve the current calculator state.
        """
        state, created = CalculatorState.objects.get_or_create(pk=1)  # Ensure only one state exists
        serializer = CalculatorStateSerializer(state)
        return Response(serializer.data)

    def post(self, request):
        """
        Reset the calculator state to 0.0.
        """
        state, created = CalculatorState.objects.get_or_create(pk=1)
        state.current_result = 0.0
        state.save()
        serializer = CalculatorStateSerializer(state)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CalculationAPIView(APIView):
    def post(self, request):
        """
        Perform a calculation.
        """
        serializer = PerformCalculationSerializer(data=request.data)
        if serializer.is_valid():
            num1 = serializer.validated_data['num1']
            num2 = serializer.validated_data['num2']
            operation = serializer.validated_data['operation']

            try:
                if operation == 'add':
                    result = num1 + num2
                elif operation == 'subtract':
                    result = num1 - num2
                elif operation == 'multiply':
                    result = num1 * num2
                elif operation == 'divide':
                    if num2 == 0:
                        raise ValueError("Cannot divide by zero.")
                    result = num1 / num2
                else:
                    return Response({"error": "Invalid operation."}, status=status.HTTP_400_BAD_REQUEST)

                calculation = Calculation.objects.create(
                    num1=num1,
                    num2=num2,
                    operation=operation,
                    result=result
                )

                state, created = CalculatorState.objects.get_or_create(pk=1)
                state.current_result = result
                state.save()

                calculation_serializer = CalculationSerializer(calculation)
                return Response(calculation_serializer.data, status=status.HTTP_201_CREATED)

            except ValueError as e:
                return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        List all calculations (for history/debugging purposes).
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)