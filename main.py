import argparse
import csv
import sys
from pathlib import Path
from typing import List, Dict, Any
from tabulate import tabulate

from reports.performance import PerformanceReport


class CSVReader:
    """Класс для чтения CSV файлов"""

    @staticmethod
    def read_files(file_paths: List[str]) -> List[Dict[str, Any]]:
        """Читает данные из нескольких CSV файлов"""
        all_data = []

        for file_path in file_paths:
            try:
                with open(file_path, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    for row in reader:
                        # Конвертируем числовые поля согласно формату
                        row['completed_tasks'] = int(row['completed_tasks'])
                        row['performance'] = float(row['performance'])
                        row['experience_years'] = int(row['experience_years'])
                        all_data.append(row)
            except FileNotFoundError:
                print(f"Ошибка: Файл {file_path} не найден", file=sys.stderr)
                sys.exit(1)
            except Exception as e:
                print(f"Ошибка при чтении файла {file_path}: {e}", file=sys.stderr)
                sys.exit(1)

        return all_data


class ReportGenerator:
    """Фабрика для создания отчетов"""

    @staticmethod
    def create_report(report_name: str, data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Создает отчет по имени"""
        report_handlers = {
            'performance': PerformanceReport.generate
        }

        if report_name not in report_handlers:
            available_reports = ', '.join(report_handlers.keys())
            raise ValueError(f"Неизвестный отчет: {report_name}. Доступные отчеты: {available_reports}")

        return report_handlers[report_name](data)


def setup_argparse() -> argparse.ArgumentParser:
    """Настройка парсера аргументов командной строки"""
    parser = argparse.ArgumentParser(
        description='Генератор отчетов из CSV файлов с данными сотрудников',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  python main.py --files employees.csv --report performance
  python main.py -f data1.csv data2.csv -r performance
        """
    )

    parser.add_argument(
        '--files', '-f',
        nargs='+',
        required=True,
        help='Пути к CSV файлам с данными сотрудников'
    )

    parser.add_argument(
        '--report', '-r',
        required=True,
        choices=['performance'],
        help='Тип отчета для генерации'
    )

    return parser


def main():
    """Основная функция"""
    parser = setup_argparse()
    args = parser.parse_args()

    # Проверка существования файлов
    for file_path in args.files:
        if not Path(file_path).exists():
            print(f"Ошибка: Файл {file_path} не существует", file=sys.stderr)
            sys.exit(1)

    try:
        # Чтение данных
        reader = CSVReader()
        data = reader.read_files(args.files)

        if not data:
            print("Ошибка: Нет данных для анализа", file=sys.stderr)
            sys.exit(1)

        # Генерация отчета
        report_data = ReportGenerator.create_report(args.report, data)

        # Вывод отчета
        if report_data:
            headers = report_data[0].keys()
            rows = [list(item.values()) for item in report_data]
            print(tabulate(rows, headers=headers, tablefmt='grid', floatfmt=".2f"))
        else:
            print("Нет данных для отображения")

    except Exception as e:
        print(f"Ошибка: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
