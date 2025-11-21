from abc import ABC, abstractmethod
from typing import List, Dict, Any


class BaseReport(ABC):
    """Абстрактный базовый класс для всех отчетов"""

    @staticmethod
    @abstractmethod
    def generate(data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Генерирует отчет на основе данных"""
        pass
