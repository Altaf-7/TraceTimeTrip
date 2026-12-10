import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .orchestrator import orchestrate

# Note: We use @csrf_exempt here only so you can test POST, PUT, and DELETE easily 
# with tools like Postman or curl without security token errors.

# Create your views here.
@csrf_exempt
def index(request):
    if(request.method=='POST'):
        body = json.loads(request.body) if request.body else {}
        return JsonResponse(orchestrate(body),safe=False)

    return JsonResponse({"error": "Only POST requests are allowed"}, status=405)