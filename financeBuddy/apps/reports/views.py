import csv
from urllib.parse import urlencode

import openpyxl
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.dateparse import parse_date
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

from apps.finance.models import Expense, ExpenseCategory, Income

from .models import Report

VALID_FILE_TYPES = ('excel', 'csv', 'pdf')
VALID_MODEL_TYPES = ('expense', 'income', 'category')


@login_required
def report_list(request):
    reports = Report.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'reports/report_list.html', {
        'reports': reports,
        'breadcrumbs': [{'name': 'Reports', 'url': request.path}],
    })


@login_required
def generate_report(request):
    if request.method == 'POST':
        file_type = request.POST.get('format', 'pdf')
        model_type = request.POST.get('report_type', 'expense')
        start_date = parse_date(request.POST.get('start_date') or '')
        end_date = parse_date(request.POST.get('end_date') or '')

        if file_type not in VALID_FILE_TYPES or model_type not in VALID_MODEL_TYPES:
            messages.error(request, 'Please choose a valid report type and format.')
            return redirect('reports:generate_report')
        if start_date and end_date and start_date > end_date:
            messages.error(request, 'Start date must be before or equal to end date.')
            return redirect('reports:generate_report')

        params = {}
        if start_date:
            params['start_date'] = start_date.isoformat()
        if end_date:
            params['end_date'] = end_date.isoformat()

        url = reverse('reports:download_report', args=[file_type, model_type])
        if params:
            url = f'{url}?{urlencode(params)}'
        return redirect(url)

    return render(request, 'reports/generate_report.html', {
        'breadcrumbs': [{'name': 'Reports', 'url': reverse('reports:index')}],
    })


@login_required
def download_report(request, file_type, model_type):
    if file_type not in VALID_FILE_TYPES:
        return HttpResponse('Invalid file type', status=400)
    if model_type not in VALID_MODEL_TYPES:
        return HttpResponse('Invalid model type', status=400)

    start_date = parse_date(request.GET.get('start_date') or '')
    end_date = parse_date(request.GET.get('end_date') or '')

    if model_type == 'expense':
        queryset = Expense.objects.filter(user=request.user).select_related('category').order_by('-date')
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        headers = ['SN', 'Amount', 'Category', 'Description', 'Date', 'Is Emergency']
        data = [
            [index, obj.amount, obj.category.category_name if obj.category else 'N/A',
             obj.description or '', obj.date.strftime('%Y-%m-%d'), obj.is_emergency]
            for index, obj in enumerate(queryset, start=1)
        ]
        filename = 'user_expenses'
    elif model_type == 'income':
        queryset = Income.objects.filter(user=request.user).select_related('category').order_by('-date')
        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        headers = ['SN', 'Amount', 'Category', 'Description', 'Date']
        data = [
            [index, obj.amount, obj.category.category_name if obj.category else 'N/A',
             obj.description or '', obj.date.strftime('%Y-%m-%d')]
            for index, obj in enumerate(queryset, start=1)
        ]
        filename = 'user_income'
    else:
        queryset = ExpenseCategory.objects.all().order_by('category_name')
        headers = ['SN', 'Category Name']
        data = [[index, obj.category_name] for index, obj in enumerate(queryset, start=1)]
        filename = 'expense_categories'

    if file_type == 'excel':
        return generate_excel(headers, data, filename)
    if file_type == 'csv':
        return generate_csv(headers, data, filename)
    return generate_pdf(headers, data, filename)


def generate_excel(headers, data, filename):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = filename[:31]
    ws.append(headers)
    for row in data:
        ws.append(row)

    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
    wb.save(response)
    return response


def generate_csv(headers, data, filename):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
    writer = csv.writer(response)
    writer.writerow(headers)
    writer.writerows(data)
    return response


def generate_pdf(headers, data, filename):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'

    pdf = canvas.Canvas(response, pagesize=A4)
    width, height = A4
    x = 40
    y = height - 50

    pdf.setFont('Helvetica-Bold', 11)
    pdf.drawString(x, y, ' | '.join(str(h) for h in headers)[:110])
    y -= 20
    pdf.setFont('Helvetica', 9)

    for row in data:
        if y < 40:
            pdf.showPage()
            pdf.setFont('Helvetica', 9)
            y = height - 50
        line = ' | '.join(str(value) for value in row)
        pdf.drawString(x, y, line[:115])
        y -= 15

    if not data:
        pdf.drawString(x, y, 'No records found.')

    pdf.showPage()
    pdf.save()
    return response
