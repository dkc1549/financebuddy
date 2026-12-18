from django.shortcuts import render, redirect

# Create your views here.
def integration_list(request):
    return render(request, 'integrations/integration_list.html')

def connect_integration(request):
    return render(request, 'integrations/connect_integration.html')

def disconnect_integration(request, integration_id):
    return redirect('integrations:integration_list')