from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from . models import Report

# Create your views here.
@login_required
def report_list(request):
    reports = Report.objects.filter(user=request.user)
    return render(request, 'reports/report_list.html', {'reports': reports})

@login_required
def generate_report(request):
    if request.method == 'POST':
        # Implement report generation logic here
        return redirect('reports:download_report')
    return render(request, 'reports/generate_report.html')

@login_required
def download_report(request, report_id):
    report = Report.objects.get(id=report_id, user=request.user)
    # Add logic to serve the file here
    return render(request, 'reports/download_report.html', {'report': report})
    # report = get_object_or_404(Report, pk=pk, user=request.user)
    # return FileResponse(report.file_path.open('rb'), as_attachment=True, filename=report.file_path.name)
