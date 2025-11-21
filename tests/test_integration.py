import pytest
import tempfile
import csv
import os
from main import CSVReader, ReportGenerator


class TestIntegration:
    """Интеграционные тесты с новым форматом данных"""

    def test_full_pipeline_with_actual_format(self):
        """Тест полного пайплайна с реальным форматом данных"""
        # Создаем временный CSV файл с данными из примера
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(
                ['name', 'position', 'completed_tasks', 'performance', 'skills', 'team', 'experience_years'])
            writer.writerow(['David Chen', 'Mobile Developer', '36', '4.6', 'Swift, Kotlin', 'Mobile Team', '3'])
            writer.writerow(['Elena Popova', 'Backend Developer', '43', '4.8', 'Java, Spring', 'API Team', '4'])
            writer.writerow(['Chris Wilson', 'DevOps Engineer', '39', '4.7', 'Docker, AWS', 'Infrastructure Team', '5'])
            temp_file = f.name

        try:
            # Читаем данные
            reader = CSVReader()
            data = reader.read_files([temp_file])

            assert len(data) == 3
            # Проверяем корректность конвертации типов
            assert isinstance(data[0]['completed_tasks'], int)
            assert isinstance(data[0]['performance'], float)
            assert isinstance(data[0]['experience_years'], int)

            # Проверяем сохранение строковых полей
            assert data[0]['name'] == 'David Chen'
            assert data[0]['position'] == 'Mobile Developer'
            assert data[0]['skills'] == 'Swift, Kotlin'

            # Генерируем отчет
            report_data = ReportGenerator.create_report('performance', data)

            assert len(report_data) == 3
            # Проверяем сортировку
            performances = [item['avg_performance'] for item in report_data]
            assert performances == sorted(performances, reverse=True)

        finally:
            os.unlink(temp_file)

    def test_multiple_files_aggregation(self):
        """Тест агрегации данных из нескольких файлов"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f1, \
                tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False, encoding='utf-8') as f2:

            # Первый файл
            writer = csv.writer(f1)
            writer.writerow(
                ['name', 'position', 'completed_tasks', 'performance', 'skills', 'team', 'experience_years'])
            writer.writerow(['Alex', 'Backend Developer', '45', '4.8', 'Python', 'API Team', '5'])
            file1 = f1.name

            # Второй файл
            writer = csv.writer(f2)
            writer.writerow(
                ['name', 'position', 'completed_tasks', 'performance', 'skills', 'team', 'experience_years'])
            writer.writerow(['Maria', 'Backend Developer', '38', '4.7', 'Java', 'API Team', '4'])
            file2 = f2.name

        try:
            reader = CSVReader()
            data = reader.read_files([file1, file2])

            assert len(data) == 2
            # Оба сотрудника одной должности
            assert all(emp['position'] == 'Backend Developer' for emp in data)

            # Генерируем отчет - должна быть одна запись с усредненной эффективностью
            report_data = ReportGenerator.create_report('performance', data)

            assert len(report_data) == 1
            assert report_data[0]['position'] == 'Backend Developer'
            assert report_data[0]['avg_performance'] == pytest.approx(4.75)  # (4.8 + 4.7) / 2
            assert report_data[0]['employee_count'] == 2

        finally:
            os.unlink(file1)
            os.unlink(file2)
