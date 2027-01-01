import json

from django.core.exceptions import ValidationError
from django.core.validators import validate_email
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from .models import Message


def landing_page(request):
    return render(request, 'landing/index.html')


@require_POST
def submit_message(request):
    try:
        data = json.loads(request.body or '{}')
    except (json.JSONDecodeError, TypeError):
        return JsonResponse({'success': False, 'message': 'Invalid request payload.'}, status=400)

    name = str(data.get('name', '')).strip()
    email = str(data.get('email', '')).strip()
    message = str(data.get('message', '')).strip()

    if not name or not email or not message:
        return JsonResponse({'success': False, 'message': 'Name, email and message are required.'}, status=400)

    try:
        validate_email(email)
    except ValidationError:
        return JsonResponse({'success': False, 'message': 'Please enter a valid email address.'}, status=400)

    Message.objects.create(name=name[:255], email=email[:254], message=message)
    return JsonResponse({'success': True, 'message': 'Message sent successfully!'})
