from typing import List, Dict, Any
from collections import defaultdict

from reports.base import BaseReport


class PerformanceReport(BaseReport):
    """Отчет по эффективности сотрудников по позициям"""

    @staticmethod
    def generate(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Генерирует отчет по средней эффективности по позициям. Сортирует по убыванию эффективности"""
        position_stats = defaultdict(list)

        # Группируем performance по позициям
        for row in data:
            position = row['position']
            performance = row['performance']
            position_stats[position].append(performance)

        # Вычисляем среднюю эффективность и сортируем
        report_data = []
        for position, performances in position_stats.items():
            avg_performance = sum(performances) / len(performances)
            report_data.append({
                'position': position,
                'avg_performance': avg_performance,
                'employee_count': len(performances)
            })

        # Сортируем по убыванию эффективности
        report_data.sort(key=lambda x: x['avg_performance'], reverse=True)

        return report_data
