from django import forms
from .models import Appointment, Patient, Doctor


class AppointmentForm(forms.ModelForm):
    appointment_date = forms.DateTimeField(
        label='Дата и время',
        widget=forms.DateTimeInput(
            attrs={'type': 'datetime-local', 'class': 'form-control'},
            format='%Y-%m-%dT%H:%M'
        ),
        input_formats=['%Y-%m-%dT%H:%M'],
    )

    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'appointment_date', 'status', 'complaint', 'diagnosis']
        widgets = {
            'patient': forms.Select(attrs={'class': 'form-select'}),
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'complaint': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'diagnosis': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        labels = {
            'patient': 'Пациент',
            'doctor': 'Врач',
            'status': 'Статус',
            'complaint': 'Жалоба',
            'diagnosis': 'Диагноз',
        }
