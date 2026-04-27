"""
Management Command: import_data
Использование: python manage.py import_data
               python manage.py import_data --file path/to/data.json
               python manage.py import_data --clear  # очистить БД перед импортом
"""

import json
import os
from datetime import datetime

from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.models import User
from django.utils import timezone

from clinic.models import Doctor, Patient, Appointment


class Command(BaseCommand):
    help = 'Импортирует данные (врачи, пациенты, приёмы) из JSON-файла'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='data.json',
            help='Путь к JSON-файлу (по умолчанию: data.json в корне проекта)',
        )
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Очистить существующие данные перед импортом',
        )

    def handle(self, *args, **options):
        file_path = options['file']

        # Если путь не абсолютный, ищем относительно manage.py
        if not os.path.isabs(file_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
                os.path.abspath(__file__)
            ))))
            file_path = os.path.join(base_dir, file_path)

        if not os.path.exists(file_path):
            raise CommandError(f'Файл не найден: {file_path}')

        self.stdout.write(f'📂 Читаем файл: {file_path}')

        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Очистка данных если нужно
        if options['clear']:
            self.stdout.write(self.style.WARNING('🗑️  Очищаем существующие данные...'))
            Appointment.objects.all().delete()
            Patient.objects.all().delete()
            Doctor.objects.all().delete()
            self.stdout.write('   ✓ Данные очищены')

        # === Импорт врачей ===
        self.stdout.write('\n👨‍⚕️  Импортируем врачей...')
        doctors_list = []
        created_count = 0

        for doc_data in data.get('doctors', []):
            doctor, created = Doctor.objects.get_or_create(
                full_name=doc_data['full_name'],
                defaults={
                    'specialization': doc_data.get('specialization', 'therapist'),
                    'phone': doc_data.get('phone', ''),
                    'experience_years': doc_data.get('experience_years', 0),
                }
            )
            doctors_list.append(doctor)
            if created:
                created_count += 1

        self.stdout.write(self.style.SUCCESS(
            f'   ✓ Врачей создано: {created_count}, всего в БД: {Doctor.objects.count()}'
        ))

        # === Импорт пациентов ===
        self.stdout.write('\n🧑‍🤝‍🧑 Импортируем пациентов...')
        patients_list = []
        created_count = 0
        skipped_count = 0

        for pat_data in data.get('patients', []):
            try:
                patient, created = Patient.objects.get_or_create(
                    iin=pat_data['iin'],
                    defaults={
                        'full_name': pat_data['full_name'],
                        'birth_date': pat_data['birth_date'],
                        'phone': pat_data.get('phone', ''),
                        'address': pat_data.get('address', ''),
                    }
                )
                patients_list.append(patient)
                if created:
                    created_count += 1
                else:
                    skipped_count += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'   ⚠️  Пропуск пациента {pat_data.get("iin")}: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'   ✓ Пациентов создано: {created_count}, пропущено (дубли ИИН): {skipped_count}'
        ))

        # === Импорт приёмов ===
        self.stdout.write('\n📅 Импортируем приёмы...')
        created_count = 0
        error_count = 0

        appointments_data = data.get('appointments', [])
        total = len(appointments_data)

        for i, appt_data in enumerate(appointments_data):
            try:
                # Получаем врача и пациента по индексу
                doctor_idx = appt_data.get('doctor_index', 0)
                patient_idx = appt_data.get('patient_index', 0)

                if doctor_idx >= len(doctors_list) or patient_idx >= len(patients_list):
                    error_count += 1
                    continue

                doctor = doctors_list[doctor_idx]
                patient = patients_list[patient_idx]

                # Парсим дату
                appt_date_str = appt_data['appointment_date']
                appt_date = datetime.fromisoformat(appt_date_str)

                # Делаем дату timezone-aware
                if timezone.is_naive(appt_date):
                    appt_date = timezone.make_aware(appt_date)

                Appointment.objects.create(
                    patient=patient,
                    doctor=doctor,
                    appointment_date=appt_date,
                    status=appt_data.get('status', 'scheduled'),
                    complaint=appt_data.get('complaint', ''),
                    diagnosis=appt_data.get('diagnosis', ''),
                )
                created_count += 1

                # Прогресс каждые 100 записей
                if (i + 1) % 100 == 0:
                    self.stdout.write(f'   ... обработано {i + 1}/{total}')

            except Exception as e:
                error_count += 1
                if error_count <= 3:
                    self.stdout.write(self.style.WARNING(f'   ⚠️  Ошибка при записи {i}: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'   ✓ Приёмов создано: {created_count}, ошибок: {error_count}'
        ))

        # === Создать суперпользователя если нет ===
        if not User.objects.filter(username='admin').exists():
            self.stdout.write('\n👤 Создаём суперпользователя...')
            User.objects.create_superuser('admin', 'admin@nomad_clinic.kz', 'admin123')
            self.stdout.write(self.style.SUCCESS('   ✓ Логин: admin | Пароль: admin123'))

        self.stdout.write('\n' + '='*50)
        self.stdout.write(self.style.SUCCESS('🎉 Импорт завершён успешно!'))
        self.stdout.write(f'   Врачей: {Doctor.objects.count()}')
        self.stdout.write(f'   Пациентов: {Patient.objects.count()}')
        self.stdout.write(f'   Приёмов: {Appointment.objects.count()}')
        self.stdout.write('='*50)
