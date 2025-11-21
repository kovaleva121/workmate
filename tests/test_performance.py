import pytest
from reports.performance import PerformanceReport


class TestPerformanceReport:
    """Тесты для отчета по эффективности с новым форматом данных"""

    def test_generate_report_with_sample_data(self):
        """Тест с данными из примера"""
        test_data = [
            {'name': 'David Chen', 'position': 'Mobile Developer', 'completed_tasks': 36,
             'performance': 4.6, 'skills': 'Swift, Kotlin', 'team': 'Mobile Team', 'experience_years': 3},
            {'name': 'Elena Popova', 'position': 'Backend Developer', 'completed_tasks': 43,
             'performance': 4.8, 'skills': 'Java, Spring', 'team': 'API Team', 'experience_years': 4},
            {'name': 'Chris Wilson', 'position': 'DevOps Engineer', 'completed_tasks': 39,
             'performance': 4.7, 'skills': 'Docker, AWS', 'team': 'Infrastructure Team', 'experience_years': 5},
            {'name': 'Olga Kuznetsova', 'position': 'Frontend Developer', 'completed_tasks': 42,
             'performance': 4.6, 'skills': 'Vue.js, JavaScript', 'team': 'Web Team', 'experience_years': 3},
            {'name': 'Robert Kim', 'position': 'Data Engineer', 'completed_tasks': 34,
             'performance': 4.7, 'skills': 'Python, Spark', 'team': 'Data Team', 'experience_years': 4},
            {'name': 'Tom Anderson', 'position': 'Backend Developer', 'completed_tasks': 49,
             'performance': 4.9, 'skills': 'Go, PostgreSQL', 'team': 'API Team', 'experience_years': 7},
            {'name': 'Lisa Wang', 'position': 'Mobile Developer', 'completed_tasks': 33,
             'performance': 4.6, 'skills': 'Flutter, Dart', 'team': 'Mobile Team', 'experience_years': 2},
        ]

        result = PerformanceReport.generate(test_data)

        # Проверяем количество уникальных должностей
        assert len(result) == 5

        # Проверяем сортировку по убыванию эффективности
        performances = [item['avg_performance'] for item in result]
        assert performances == sorted(performances, reverse=True)

        # Проверяем конкретные значения
        backend_dev = next(item for item in result if item['position'] == 'Backend Developer')
        assert backend_dev['avg_performance'] == pytest.approx(4.85)  # (4.8 + 4.9) / 2
        assert backend_dev['employee_count'] == 2

        mobile_dev = next(item for item in result if item['position'] == 'Mobile Developer')
        assert mobile_dev['avg_performance'] == pytest.approx(4.6)  # (4.6 + 4.6) / 2
        assert mobile_dev['employee_count'] == 2

    def test_generate_report_single_employee_per_position(self):
        """Тест с одним сотрудником на должность"""
        test_data = [
            {'name': 'Dev1', 'position': 'Backend', 'completed_tasks': 10,
             'performance': 4.5, 'skills': 'Python', 'team': 'Team A', 'experience_years': 2},
            {'name': 'Dev2', 'position': 'Frontend', 'completed_tasks': 15,
             'performance': 4.7, 'skills': 'JavaScript', 'team': 'Team B', 'experience_years': 3},
        ]

        result = PerformanceReport.generate(test_data)

        assert len(result) == 2
        assert result[0]['position'] == 'Frontend'
        assert result[0]['avg_performance'] == pytest.approx(4.7)
        assert result[0]['employee_count'] == 1

        assert result[1]['position'] == 'Backend'
        assert result[1]['avg_performance'] == pytest.approx(4.5)
        assert result[1]['employee_count'] == 1

    def test_generate_report_empty_data(self):
        """Тест с пустыми данными"""
        result = PerformanceReport.generate([])
        assert result == []
