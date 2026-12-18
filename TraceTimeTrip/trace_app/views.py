from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .serializers import TripRequestSerializer
from .orchestrator import orchestrate

# Note: We use @csrf_exempt here only so we can test POST, PUT, and DELETE easily with tools like Postman or curl without security token errors.
@csrf_exempt
@api_view(["POST"])
def plan_trip(request):
    serializer = TripRequestSerializer(data=request.data)
    if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    return JsonResponse({"data" : orchestrate(request.data)})