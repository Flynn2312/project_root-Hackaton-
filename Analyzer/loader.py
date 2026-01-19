import pandas as pd
from datetime import datetime

def fetch_dataset(size=10) -> pd.DataFrame:
    data = [
        {"item": "Ноутбук", "price": 250000, "supplier": "ТОО TechLine", "customer": "Школа №1", "num_participants": 2, "date": "2024-05-01"},
        {"item": "Принтер", "price": 120000, "supplier": "ТОО PrintServis", "customer": "Школа №1", "num_participants": 1, "date": "2024-05-01"},
        {"item": "Мышь", "price": 35000, "supplier": "ТОО TechLine", "customer": "Школа №1", "num_participants": 1, "date": "2024-05-01"},
        {"item": "Клавиатура", "price": 40000, "supplier": "ТОО TechLine", "customer": "Школа №1", "num_participants": 1, "date": "2024-05-01"},
        {"item": "МФУ", "price": 300000, "supplier": "ТОО ScanTech", "customer": "Колледж связи", "num_participants": 1, "date": "2024-05-03"},
        {"item": "Колонки", "price": 100000, "supplier": "ТОО SkySound", "customer": "Колледж связи", "num_participants": 1, "date": "2024-05-03"},
        {"item": "Коврик для мыши", "price": 7000, "supplier": "ТОО StaticMouse", "customer": "Колледж связи", "num_participants": 1, "date": "2024-05-03"},
    ]
    df = pd.DataFrame(data)
    df["date"] = pd.to_datetime(df["date"])
    return df