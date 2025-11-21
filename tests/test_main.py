import pytest
import tempfile
import os
from unittest.mock import patch
from main import main, CSVReader, ReportGenerator, setup_argparse


class TestMain:
    """Тесты для основного модуля"""

    def test_csv_reader_file_not_found(self):
        """Тест обработки отсутствующего файла"""
        with pytest.raises(SystemExit):
            CSVReader.read_files(['nonexistent.csv'])

    def test_csv_reader_invalid_file(self):
        """Тест обработки некорректного CSV файла"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.csv', delete=False) as f:
            f.write("invalid,csv,content\nline1,line2")
            temp_file = f.name

        try:
            with pytest.raises(SystemExit):
                CSVReader.read_files([temp_file])
        finally:
            os.unlink(temp_file)

    def test_report_generator_unknown_report(self):
        """Тест создания неизвестного отчета"""
        with pytest.raises(ValueError, match="Неизвестный отчет"):
            ReportGenerator.create_report('unknown', [])

    def test_arg_parser(self):
        """Тест парсера аргументов"""
        parser = setup_argparse()

        # Тест корректных аргументов
        args = parser.parse_args(['--files', 'file1.csv', 'file2.csv', '--report', 'performance'])
        assert args.files == ['file1.csv', 'file2.csv']
        assert args.report == 'performance'

        # Тест отсутствия обязательных аргументов
        with pytest.raises(SystemExit):
            parser.parse_args(['--files', 'file1.csv'])

    @patch('main.CSVReader.read_files')
    @patch('main.ReportGenerator.create_report')
    def test_main_success(self, mock_create_report, mock_read_files):
        """Тест успешного выполнения main"""
        mock_read_files.return_value = [
            {'position': 'Developer', 'performance': 4.5}
        ]
        mock_create_report.return_value = [
            {'position': 'Developer', 'avg_performance': 4.5, 'employee_count': 1}
        ]

        test_args = ['main.py', '--files', 'test.csv', '--report', 'performance']
        with patch('sys.argv', test_args):
            try:
                main()
            except SystemExit:
                pass

    @patch('main.Path.exists')
    def test_main_file_not_exists(self, mock_exists):
        """Тест main с несуществующим файлом"""
        mock_exists.return_value = False

        test_args = ['main.py', '--files', 'test.csv', '--report', 'performance']
        with patch('sys.argv', test_args):
            with pytest.raises(SystemExit):
                main()
