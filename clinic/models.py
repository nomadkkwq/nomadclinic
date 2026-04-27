from django.db import models
from django.contrib.auth.models import User


class Doctor(models.Model):
    SPECIALIZATION_CHOICES = [
        ('therapist', 'Терапевт'),
        ('cardiologist', 'Кардиолог'),
        ('neurologist', 'Невролог'),
        ('surgeon', 'Хирург'),
        ('pediatrician', 'Педиатр'),
        ('gynecologist', 'Гинеколог'),
        ('ophthalmologist', 'Офтальмолог'),
        ('dermatologist', 'Дерматолог'),
        ('endocrinologist', 'Эндокринолог'),
        ('orthopedist', 'Ортопед'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor_profile', null=True, blank=True)
    full_name = models.CharField('ФИО', max_length=200)
    specialization = models.CharField('Специализация', max_length=50, choices=SPECIALIZATION_CHOICES)
    phone = models.CharField('Телефон', max_length=20, blank=True)
    experience_years = models.PositiveIntegerField('Стаж (лет)', default=0)

    class Meta:
        verbose_name = 'Врач'
        verbose_name_plural = 'Врачи'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} ({self.get_specialization_display()})'


class Patient(models.Model):
    iin = models.CharField('ИИН', max_length=12, unique=True)
    full_name = models.CharField('ФИО', max_length=200)
    birth_date = models.DateField('Дата рождения')
    phone = models.CharField('Телефон', max_length=20, blank=True)
    address = models.TextField('Адрес', blank=True)
    created_at = models.DateTimeField('Дата регистрации', auto_now_add=True)

    class Meta:
        verbose_name = 'Пациент'
        verbose_name_plural = 'Пациенты'
        ordering = ['full_name']

    def __str__(self):
        return f'{self.full_name} (ИИН: {self.iin})'


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('scheduled', 'Запланирован'),
        ('completed', 'Завершён'),
        ('cancelled', 'Отменён'),
    ]

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments', verbose_name='Пациент')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments', verbose_name='Врач')
    appointment_date = models.DateTimeField('Дата и время приёма')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='scheduled')
    complaint = models.TextField('Жалоба', blank=True)
    diagnosis = models.TextField('Диагноз', blank=True)
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        verbose_name = 'Приём'
        verbose_name_plural = 'Приёмы'
        ordering = ['-appointment_date']

    def __str__(self):
        return f'{self.patient.full_name} → {self.doctor.full_name} [{self.appointment_date.strftime("%d.%m.%Y")}]'
