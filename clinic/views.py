from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta

from .models import Patient, Doctor, Appointment
from .forms import AppointmentForm


@login_required
def dashboard(request):
    today = timezone.now().date()
    month_start = today.replace(day=1)

    total_patients = Patient.objects.count()
    total_doctors = Doctor.objects.count()
    total_appointments = Appointment.objects.count()
    today_appointments = Appointment.objects.filter(appointment_date__date=today).count()

    # Последние 10 приёмов
    recent_appointments = Appointment.objects.select_related('patient', 'doctor').order_by('-created_at')[:10]

    context = {
        'total_patients': total_patients,
        'total_doctors': total_doctors,
        'total_appointments': total_appointments,
        'today_appointments': today_appointments,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'clinic/dashboard.html', context)


@login_required
def appointments_list(request):
    qs = Appointment.objects.select_related('patient', 'doctor').order_by('-appointment_date')

    # Поиск по ИИН
    search_iin = request.GET.get('iin', '').strip()
    if search_iin:
        qs = qs.filter(patient__iin__icontains=search_iin)

    # Фильтр по статусу
    status_filter = request.GET.get('status', '')
    if status_filter:
        qs = qs.filter(status=status_filter)

    # Фильтр по врачу
    doctor_filter = request.GET.get('doctor', '')
    if doctor_filter:
        qs = qs.filter(doctor_id=doctor_filter)

    paginator = Paginator(qs, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    doctors = Doctor.objects.all()

    context = {
        'page_obj': page_obj,
        'search_iin': search_iin,
        'status_filter': status_filter,
        'doctor_filter': doctor_filter,
        'doctors': doctors,
        'status_choices': Appointment.STATUS_CHOICES,
    }
    return render(request, 'clinic/appointments_list.html', context)


@login_required
def appointment_add(request):
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём успешно добавлен!')
            return redirect('appointments_list')
    else:
        form = AppointmentForm()
    return render(request, 'clinic/appointment_form.html', {'form': form, 'title': 'Добавить приём'})


@login_required
def appointment_edit(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        form = AppointmentForm(request.POST, instance=appointment)
        if form.is_valid():
            form.save()
            messages.success(request, 'Приём обновлён!')
            return redirect('appointments_list')
    else:
        form = AppointmentForm(instance=appointment)
    return render(request, 'clinic/appointment_form.html', {'form': form, 'title': 'Редактировать приём'})


@login_required
def appointment_delete(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    if request.method == 'POST':
        appointment.delete()
        messages.success(request, 'Приём удалён.')
        return redirect('appointments_list')
    return render(request, 'clinic/appointment_confirm_delete.html', {'appointment': appointment})


@login_required
def patients_list(request):
    qs = Patient.objects.all().order_by('full_name')
    search = request.GET.get('q', '').strip()
    if search:
        qs = qs.filter(Q(full_name__icontains=search) | Q(iin__icontains=search))
    paginator = Paginator(qs, 20)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'clinic/patients_list.html', {'page_obj': page_obj, 'search': search})


@login_required
def doctors_list(request):
    doctors = Doctor.objects.annotate(appointment_count=Count('appointments')).order_by('full_name')
    return render(request, 'clinic/doctors_list.html', {'doctors': doctors})


# === API endpoints для Chart.js ===

@login_required
def api_appointments_by_month(request):
    today = timezone.now().date()
    months_data = []
    labels = []

    for i in range(11, -1, -1):
        month_date = today.replace(day=1) - timedelta(days=i * 30)
        month_date = month_date.replace(day=1)
        count = Appointment.objects.filter(
            appointment_date__year=month_date.year,
            appointment_date__month=month_date.month
        ).count()
        month_names = ['Янв', 'Фев', 'Мар', 'Апр', 'Май', 'Июн',
                       'Июл', 'Авг', 'Сен', 'Окт', 'Ноя', 'Дек']
        labels.append(f"{month_names[month_date.month - 1]} {month_date.year}")
        months_data.append(count)

    return JsonResponse({'labels': labels, 'data': months_data})


@login_required
def api_appointments_by_status(request):
    data = Appointment.objects.values('status').annotate(count=Count('id'))
    status_labels = {'scheduled': 'Запланирован', 'completed': 'Завершён', 'cancelled': 'Отменён'}
    labels = [status_labels.get(item['status'], item['status']) for item in data]
    counts = [item['count'] for item in data]
    return JsonResponse({'labels': labels, 'data': counts})


@login_required
def api_search_patients(request):
    iin = request.GET.get('iin', '').strip()
    if len(iin) < 3:
        return JsonResponse({'results': []})
    patients = Patient.objects.filter(iin__icontains=iin)[:10]
    results = [{'id': p.id, 'iin': p.iin, 'full_name': p.full_name} for p in patients]
    return JsonResponse({'results': results})
