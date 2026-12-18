from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from . models import Report
import openpyxl
import csv
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from finance.models import Expense, Income, ExpenseCategory, IncomeCategory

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

# @login_required
def download_report(request, file_type, model_type):
    if not request.user.is_authenticated:
        return HttpResponse("Unauthorized", status=401)

    # Determine which model to export
    if model_type == "expense":
        queryset = Expense.objects.filter(user=request.user)
        headers = ["SN", "Amount", "Category", "Description", "Date", "Is Emergency"]
        data = [
            [index, obj.amount, obj.category.category_name if obj.category else "N/A", obj.description, obj.date.strftime('%Y-%m-%d'), obj.is_emergency]
            for index, obj in enumerate(queryset, start=1)
        ]
        filename = "user_expenses"
    elif model_type == "income":
        queryset = Income.objects.filter(user=request.user)
        headers = ["SN", "Amount", "Category", "Description", "Date"]
        data = [
            [index, obj.amount, obj.category.category_name if obj.category else "N/A", obj.description, obj.date.strftime('%Y-%m-%d')]
            for index, obj in enumerate(queryset, start=1)
        ]
        filename = "user_income"
    elif model_type == "category":
        queryset = ExpenseCategory.objects.all()  # Categories are global
        headers = ["SN", "Category Name"]
        data = [[index, obj.category_name] for index, obj in enumerate(queryset, start=1)]
        filename = "expense_categories"
    else:
        return HttpResponse("Invalid model type", status=400)

    # Generate file based on type
    if file_type == "excel":
        return generate_excel(headers, data, filename)
    elif file_type == "csv":
        return generate_csv(headers, data, filename)
    elif file_type == "pdf":
        return generate_pdf(headers, data, filename)
    else:
        return HttpResponse("Invalid file type", status=400)

# ---- Excel Generation ----
def generate_excel(headers, data, filename):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(headers)
    for row in data:
        ws.append(row)
    
    response = HttpResponse(content_type='application/vnd.openpyxl')
    response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
    wb.save(response)
    return response

# ---- CSV Generation ----
def generate_csv(headers, data, filename):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    writer = csv.writer(response)
    writer.writerow(headers)
    writer.writerows(data)
    return response

# ---- PDF Generation ----
def generate_pdf(headers, data, filename):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
    
    p = canvas.Canvas(response)
    y = 800  # Starting height for text
    x = 50   # Left margin

    # Write headers
    p.setFont("Helvetica-Bold", 12)
    p.drawString(x, y, " | ".join(headers))
    y -= 20

    # Write data
    p.setFont("Helvetica", 10)
    for row in data:
        p.drawString(x, y, " | ".join(map(str, row)))
        y -= 15  # Line spacing

    p.showPage()
    p.save()
    return response