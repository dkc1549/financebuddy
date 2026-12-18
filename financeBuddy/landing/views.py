from django.shortcuts import render, HttpResponse
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Message
import json

# Create your views here.
def landing_page(request):
    return render(request, 'landing/index.html')

@csrf_exempt
def submit_message(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        name = data.get('name')
        email = data.get('email')
        message = data.get('message')

        # Save the message to the database
        new_message = Message.objects.create(name=name, email=email, message=message)
        return JsonResponse({'success': True, 'message': 'Message sent successfully!'})

    return JsonResponse({'success': False, 'message': 'Invalid request'})