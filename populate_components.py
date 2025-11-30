"""
Скрипт для заполнения базы данных нормальными комплектующими
Запускать после run.py, когда будет создан и сформирован файл db.db
"""
import asyncio
import json
import aiosqlite
from Data.Other import Component, Rangs

# Конфигурация компонентов по классам
COMPONENTS_DATA = {
    Component.GPU: {
        Rangs.CLASS_G: [
            {"name": "NVIDIA GT 710", "issues_cryptocurrencies": 0.000010, "price": 650.0},
            {"name": "AMD Radeon R5 240", "issues_cryptocurrencies": 0.000013, "price": 680.0},
            {"name": "NVIDIA GT 730", "issues_cryptocurrencies": 0.000015, "price": 750.0},
            {"name": "AMD Radeon R7 250", "issues_cryptocurrencies": 0.000017, "price": 850.0},
            {"name": "NVIDIA GT 1030", "issues_cryptocurrencies": 0.00002, "price": 950.0},
            {"name": "AMD Radeon RX 550", "issues_cryptocurrencies": 0.000025, "price": 1200.0},
        ],
        Rangs.CLASS_F: [
            {"name": "NVIDIA GTX 750", "issues_cryptocurrencies": 0.00004, "price": 2000.0},
            {"name": "AMD Radeon R7 360", "issues_cryptocurrencies": 0.000045, "price": 2200.0},
            {"name": "NVIDIA GTX 750 Ti", "issues_cryptocurrencies": 0.00005, "price": 2500.0},
            {"name": "NVIDIA GTX 950", "issues_cryptocurrencies": 0.00006, "price": 3000.0},
            {"name": "AMD Radeon RX 460", "issues_cryptocurrencies": 0.000065, "price": 3200.0},
            {"name": "NVIDIA GTX 1050", "issues_cryptocurrencies": 0.00007, "price": 3500.0},
        ],
        Rangs.CLASS_E: [
            {"name": "NVIDIA GTX 960", "issues_cryptocurrencies": 0.00012, "price": 4500.0},
            {"name": "AMD Radeon RX 470", "issues_cryptocurrencies": 0.00015, "price": 5200.0},
            {"name": "AMD Radeon RX 480", "issues_cryptocurrencies": 0.00018, "price": 5800.0},
            {"name": "NVIDIA GTX 1050 Ti", "issues_cryptocurrencies": 0.00020, "price": 6500.0},
            {"name": "AMD Radeon RX 570", "issues_cryptocurrencies": 0.00022, "price": 7200.0},
            {"name": "NVIDIA GTX 1060 3GB", "issues_cryptocurrencies": 0.00025, "price": 8000.0},
            {"name": "NVIDIA GTX 1060 6GB", "issues_cryptocurrencies": 0.00030, "price": 9500.0},
        ],
        Rangs.CLASS_D: [
            {"name": "NVIDIA GTX 970", "issues_cryptocurrencies": 0.00045, "price": 12000.0},
            {"name": "AMD Radeon RX 580 4GB", "issues_cryptocurrencies": 0.00050, "price": 13500.0},
            {"name": "AMD Radeon RX 580 8GB", "issues_cryptocurrencies": 0.00055, "price": 15000.0},
            {"name": "NVIDIA GTX 1070", "issues_cryptocurrencies": 0.00060, "price": 16500.0},
            {"name": "NVIDIA GTX 1660", "issues_cryptocurrencies": 0.00065, "price": 18000.0},
            {"name": "AMD Radeon RX 590", "issues_cryptocurrencies": 0.00070, "price": 19500.0},
            {"name": "NVIDIA GTX 1660 Ti", "issues_cryptocurrencies": 0.00075, "price": 21000.0},
            {"name": "NVIDIA RTX 2060", "issues_cryptocurrencies": 0.00080, "price": 23000.0},
        ],
        Rangs.CLASS_C: [
            {"name": "NVIDIA GTX 1080", "issues_cryptocurrencies": 0.00120, "price": 35000.0},
            {"name": "AMD Radeon RX 5600 XT", "issues_cryptocurrencies": 0.00140, "price": 42000.0},
            {"name": "NVIDIA RTX 3060", "issues_cryptocurrencies": 0.00150, "price": 48000.0},
            {"name": "AMD Radeon RX 6600", "issues_cryptocurrencies": 0.00170, "price": 52000.0},
            {"name": "AMD Radeon RX 6600 XT", "issues_cryptocurrencies": 0.00180, "price": 55000.0},
            {"name": "NVIDIA RTX 3060 Ti", "issues_cryptocurrencies": 0.00220, "price": 68000.0},
        ],
        Rangs.CLASS_B: [
            {"name": "NVIDIA GTX 1080 Ti", "issues_cryptocurrencies": 0.00350, "price": 95000.0},
            {"name": "AMD Radeon RX 6700 XT", "issues_cryptocurrencies": 0.00380, "price": 105000.0},
            {"name": "NVIDIA RTX 3070", "issues_cryptocurrencies": 0.00400, "price": 115000.0},
            {"name": "AMD Radeon RX 6800", "issues_cryptocurrencies": 0.00450, "price": 135000.0},
            {"name": "NVIDIA RTX 3070 Ti", "issues_cryptocurrencies": 0.00500, "price": 150000.0},
            {"name": "NVIDIA RTX 3080 10GB", "issues_cryptocurrencies": 0.00600, "price": 180000.0},
        ],
        Rangs.CLASS_A: [
            {"name": "AMD Radeon RX 6900 XT", "issues_cryptocurrencies": 0.01200, "price": 380000.0},
            {"name": "NVIDIA RTX 3080 12GB", "issues_cryptocurrencies": 0.01300, "price": 420000.0},
            {"name": "NVIDIA RTX 3090", "issues_cryptocurrencies": 0.01500, "price": 550000.0},
            {"name": "NVIDIA RTX 4080", "issues_cryptocurrencies": 0.03000, "price": 1200000.0},
            {"name": "AMD Radeon RX 7900 XTX", "issues_cryptocurrencies": 0.04000, "price": 1800000.0},
        ],
        Rangs.CLASS_S: [
            {"name": "NVIDIA RTX 4090", "issues_cryptocurrencies": 0.05000, "price": 2500000.0},
            {"name": "AMD Radeon RX 7900 XTX Liquid", "issues_cryptocurrencies": 0.06000, "price": 3200000.0},
            {"name": "NVIDIA RTX 6000 Ada", "issues_cryptocurrencies": 0.08000, "price": 5500000.0},
        ],
    },
    Component.CPU: {
        Rangs.CLASS_G: [
            {"name": "Intel Celeron G4900", "luck": 15, "price": 450.49},
            {"name": "AMD Athlon 200GE", "luck": 15, "price": 480.0},
            {"name": "AMD Athlon 200GE", "luck": 15, "price": 480.0},
            {"name": "Intel Pentium G4400", "luck": 16, "price": 550.0},
            {"name": "AMD Athlon 3000G", "luck": 16, "price": 620.0},
            {"name": "Intel Celeron G4920", "luck": 17, "price": 680.0},
        ],
        Rangs.CLASS_F: [
            {"name": "Intel Pentium G6400", "luck": 18, "price": 1200.0},
            {"name": "AMD Ryzen 3 2200G", "luck": 19, "price": 1350.0},
            {"name": "Intel Pentium G6500", "luck": 20, "price": 1500.0},
            {"name": "AMD Ryzen 3 3200G", "luck": 21, "price": 1800.0},
            {"name": "Intel Core i3-9100", "luck": 22, "price": 2200.0},
        ],
        Rangs.CLASS_E: [
            {"name": "Intel Core i3-10100", "luck": 25, "price": 4500.0},
            {"name": "AMD Ryzen 5 2600", "luck": 27, "price": 5200.0},
            {"name": "Intel Core i3-12100", "luck": 28, "price": 5500.0},
            {"name": "AMD Ryzen 5 3600", "luck": 30, "price": 6500.0},
            {"name": "AMD Ryzen 5 4500", "luck": 32, "price": 7200.0},
            {"name": "Intel Core i5-10400", "luck": 33, "price": 8000.0},
        ],
        Rangs.CLASS_D: [
            {"name": "Intel Core i5-10400", "luck": 45, "price": 12000.0},
            {"name": "Intel Core i5-11400", "luck": 48, "price": 14500.0},
            {"name": "AMD Ryzen 5 5600", "luck": 50, "price": 16500.0},
            {"name": "AMD Ryzen 5 5600X", "luck": 52, "price": 18500.0},
            {"name": "Intel Core i5-12400", "luck": 55, "price": 22000.0},
            {"name": "AMD Ryzen 7 3700X", "luck": 57, "price": 25000.0},
        ],
        Rangs.CLASS_C: [
            {"name": "AMD Ryzen 7 5700X", "luck": 65, "price": 48000.0},
            {"name": "Intel Core i7-11700", "luck": 68, "price": 55000.0},
            {"name": "Intel Core i7-12700", "luck": 70, "price": 62000.0},
            {"name": "AMD Ryzen 7 5800X", "luck": 72, "price": 68000.0},
            {"name": "Intel Core i7-12700K", "luck": 74, "price": 75000.0},
            {"name": "AMD Ryzen 9 3900X", "luck": 75, "price": 85000.0},
        ],
        Rangs.CLASS_B: [
            {"name": "AMD Ryzen 9 5900X", "luck": 80, "price": 135000.0},
            {"name": "Intel Core i7-13700K", "luck": 82, "price": 155000.0},
            {"name": "Intel Core i9-12900K", "luck": 83, "price": 165000.0},
            {"name": "AMD Ryzen 9 5950X", "luck": 85, "price": 175000.0},
            {"name": "AMD Ryzen 9 7900", "luck": 87, "price": 190000.0},
        ],
        Rangs.CLASS_A: [
            {"name": "AMD Ryzen 9 7900X", "luck": 90, "price": 380000.0},
            {"name": "Intel Core i9-13900K", "luck": 92, "price": 420000.0},
            {"name": "Intel Core i9-13900KS", "luck": 93, "price": 480000.0},
            {"name": "AMD Threadripper 3970X", "luck": 95, "price": 650000.0},
            {"name": "AMD Ryzen 9 7950X", "luck": 96, "price": 750000.0},
        ],
        Rangs.CLASS_S: [
            {"name": "AMD Threadripper PRO 5995WX", "luck": 98, "price": 1500000.0},
            {"name": "Intel Xeon Platinum 8380", "luck": 99, "price": 2200000.0},
            {"name": "AMD Ryzen Threadripper 3990X", "luck": 99, "price": 2800000.0},
        ],
    },
    Component.SSD: {
        Rangs.CLASS_G: [
            {"name": "Kingston 120GB", "cool_down": 0.5, "price": 500.0},
            {"name": "SanDisk 120GB", "cool_down": 0.55, "price": 510.0},
            {"name": "Patriot 128GB", "cool_down": 0.6, "price": 520.0},
            {"name": "Kingston 240GB", "cool_down": 0.7, "price": 540.0},
        ],
        Rangs.CLASS_F: [
            {"name": "Kingston 240GB", "cool_down": 1.0, "price": 650.0},
            {"name": "Patriot Burst 240GB", "cool_down": 1.05, "price": 660.0},
            {"name": "WD Green 240GB", "cool_down": 1.1, "price": 680.0},
            {"name": "Crucial BX500 240GB", "cool_down": 1.15, "price": 720.0},
            {"name": "SanDisk 256GB", "cool_down": 1.2, "price": 700.0},
        ],
        Rangs.CLASS_E: [
            {"name": "Kingston 480GB", "cool_down": 1.7, "price": 820.0},
            {"name": "Samsung 500GB", "cool_down": 1.8, "price": 850.0},
            {"name": "SanDisk Ultra 500GB", "cool_down": 1.85, "price": 870.0},
            {"name": "Crucial MX500 500GB", "cool_down": 1.9, "price": 900.0},
            {"name": "ADATA SU650 512GB", "cool_down": 1.95, "price": 910.0},
            {"name": "WD Blue 512GB", "cool_down": 2.0, "price": 930.0},
        ],
        Rangs.CLASS_D: [
            {"name": "Samsung 970 EVO 1TB", "cool_down": 2.5, "price": 1200.0},
            {"name": "WD Blue SN550 1TB", "cool_down": 2.6, "price": 1280.0},
            {"name": "Kingston A2000 1TB", "cool_down": 2.7, "price": 1320.0},
            {"name": "Crucial MX500 1TB", "cool_down": 2.8, "price": 1350.0},
            {"name": "ADATA XPG SX8200 1TB", "cool_down": 2.9, "price": 1400.0},
            {"name": "Samsung 980 1TB", "cool_down": 3.0, "price": 1450.0},
        ],
        Rangs.CLASS_C: [
            {"name": "Samsung 980 PRO 1TB", "cool_down": 3.5, "price": 1950.0},
            {"name": "Crucial P5 1TB", "cool_down": 3.6, "price": 2000.0},
            {"name": "Corsair MP600 1TB", "cool_down": 3.9, "price": 2200.0},
            {"name": "Samsung 980 PRO 2TB", "cool_down": 4.0, "price": 2300.0},
            {"name": "G.Skill Trident Z 64GB", "cool_down": None, "price": None},
            {"name": "WD Black SN850 1TB", "cool_down": 3.8, "price": 2100.0},
            {"name": "WD Black SN850 2TB", "cool_down": 4.2, "price": 2450.0},
        ],
        Rangs.CLASS_B: [
            {"name": "Samsung 990 PRO 2TB", "cool_down": 4.5, "price": 2800.0},
            {"name": "Samsung 980 PRO 2TB", "cool_down": 4.6, "price": 3000.0},
            {"name": "Corsair MP600 2TB", "cool_down": 4.8, "price": 3200.0},
            {"name": "Seagate FireCuda 530 2TB", "cool_down": 4.9, "price": 3400.0},
            {"name": "WD Black SN850X 2TB", "cool_down": 5.0, "price": 3500.0},
            {"name": "Kingston KC3000 2TB", "cool_down": 5.1, "price": 3600.0},
        ],
        Rangs.CLASS_A: [
            {"name": "Samsung 990 PRO 4TB", "cool_down": 5.5, "price": 7800.0},
            {"name": "WD Black SN850X 4TB", "cool_down": 6.0, "price": 9000.0},
            {"name": "Corsair MP600 Pro 4TB", "cool_down": 6.5, "price": 10000.0},
            {"name": "Samsung 990 PRO 4TB", "cool_down": 7.0, "price": 11000.0},
            {"name": "Seagate FireCuda 530 4TB", "cool_down": 7.5, "price": 12000.0},
            {"name": "Kingston FURY Renegade 4TB", "cool_down": 8.0, "price": 13000.0},
        ],
        Rangs.CLASS_S: [
            {"name": "Samsung 990 PRO 8TB", "cool_down": 9.0, "price": 32000.0},
            {"name": "Kingston FURY Renegade 8TB", "cool_down": 9.5, "price": 58000.0},
            {"name": "WD Black SN850X 8TB", "cool_down": 9.9, "price": 65000.0},
        ],
    },
    Component.MAT_BOARD: {
        Rangs.CLASS_G: [
            {"name": "ASRock H310", "capacity": 4, "price": 1200.0},
            {"name": "ASUS Prime H310", "capacity": 4, "price": 1280.0},
            {"name": "Gigabyte B450M", "capacity": 4, "price": 1350.0},
            {"name": "MSI H310M", "capacity": 5, "price": 1500.0},
        ],
        Rangs.CLASS_F: [
            {"name": "MSI B450", "capacity": 8, "price": 2500.0},
            {"name": "ASUS Prime B450", "capacity": 8, "price": 2800.0},
            {"name": "ASRock B450 Pro4", "capacity": 9, "price": 3000.0},
            {"name": "Gigabyte B450 Aorus", "capacity": 10, "price": 3200.0},
        ],
        Rangs.CLASS_E: [
            {"name": "Gigabyte B550", "capacity": 12, "price": 5500.0},
            {"name": "ASRock B550 Steel Legend", "capacity": 13, "price": 6000.0},
            {"name": "MSI B550M", "capacity": 12, "price": 6200.0},
            {"name": "ASUS TUF B550", "capacity": 15, "price": 6800.0},
        ],
        Rangs.CLASS_D: [
            {"name": "ASUS ROG B550-F", "capacity": 16, "price": 12000.0},
            {"name": "MSI X570", "capacity": 16, "price": 13500.0},
            {"name": "ASRock X570 Phantom", "capacity": 18, "price": 14000.0},
            {"name": "Gigabyte X570 Aorus Elite", "capacity": 20, "price": 15000.0},
        ],
        Rangs.CLASS_C: [
            {"name": "ASUS TUF X570", "capacity": 24, "price": 48000.0},
            {"name": "ASUS Prime X570-P", "capacity": 26, "price": 55000.0},
            {"name": "Gigabyte X570 Aorus", "capacity": 24, "price": 58000.0},
            {"name": "MSI MEG X570 Unify", "capacity": 28, "price": 65000.0},
        ],
        Rangs.CLASS_B: [
            {"name": "ASUS ROG Crosshair VIII", "capacity": 32, "price": 135000.0},
            {"name": "MSI MEG X570", "capacity": 32, "price": 155000.0},
            {"name": "ASRock X570 Taichi", "capacity": 36, "price": 165000.0},
            {"name": "Gigabyte X570 Aorus Xtreme", "capacity": 40, "price": 175000.0},
        ],
        Rangs.CLASS_A: [
            {"name": "ASUS Pro WS X570", "capacity": 48, "price": 380000.0},
            {"name": "ASRock X570 Taichi", "capacity": 48, "price": 420000.0},
            {"name": "Gigabyte X570 Aorus Master", "capacity": 50, "price": 430000.0},
            {"name": "MSI Creator X570", "capacity": 52, "price": 450000.0},
        ],
        Rangs.CLASS_S: [
            {"name": "ASUS Pro WS TRX50", "capacity": 64, "price": 1500000.0},
            {"name": "Gigabyte TRX50 AORUS", "capacity": 80, "price": 2800000.0},
            {"name": "ASRock TRX50 Creator", "capacity": 100, "price": 3800000.0},
        ],
    },
    Component.RAM: {
        Rangs.CLASS_G: [
            {"name": "G.Skill 4GB DDR4", "storage": 48.0, "price": 460.0},
            {"name": "Corsair 4GB DDR4", "storage": 52.0, "price": 480.0},
            {"name": "Kingston 4GB DDR4", "storage": 50.0, "price": 450.0},
            {"name": "Crucial 4GB DDR4", "storage": 55.0, "price": 520.0},
        ],
        Rangs.CLASS_F: [
            {"name": "Kingston 8GB DDR4", "storage": 120.0, "price": 1200.0},
            {"name": "Crucial 8GB DDR4", "storage": 115.0, "price": 1240.0},
            {"name": "G.Skill 8GB DDR4", "storage": 125.0, "price": 1300.0},
            {"name": "Patriot 8GB DDR4", "storage": 128.0, "price": 1360.0},
            {"name": "Corsair 8GB DDR4", "storage": 130.0, "price": 1400.0},
        ],
        Rangs.CLASS_E: [
            {"name": "Corsair 16GB DDR4", "storage": 250.0, "price": 3000.0},
            {"name": "Kingston 16GB DDR4", "storage": 260.0, "price": 3300.0},
            {"name": "Crucial 16GB DDR4", "storage": 270.0, "price": 3500.0},
            {"name": "G.Skill 16GB DDR4", "storage": 280.0, "price": 3600.0},
            {"name": "G.Skill Ripjaws 16GB", "storage": 275.0, "price": 3700.0},
            {"name": "Corsair Vengeance 16GB", "storage": 290.0, "price": 3800.0},
        ],
        Rangs.CLASS_D: [
            {"name": "Corsair 32GB DDR4", "storage": 500.0, "price": 7600.0},
            {"name": "Kingston 32GB DDR4", "storage": 520.0, "price": 8000.0},
            {"name": "Crucial 32GB DDR4", "storage": 530.0, "price": 8200.0},
            {"name": "G.Skill 32GB DDR4", "storage": 550.0, "price": 8400.0},
            {"name": "G.Skill Trident 32GB", "storage": 560.0, "price": 8600.0},
            {"name": "Corsair Vengeance 32GB", "storage": 570.0, "price": 8800.0},
        ],
        Rangs.CLASS_C: [
            {"name": "Corsair 64GB DDR4", "storage": 1000.0, "price": 19000.0},
            {"name": "Kingston 64GB DDR4", "storage": 1100.0, "price": 20000.0},
            {"name": "G.Skill 64GB DDR5", "storage": 1200.0, "price": 22000.0},
            {"name": "G.Skill Trident Z 64GB", "storage": 1250.0, "price": 23000.0},
            {"name": "Corsair Dominator 64GB", "storage": 1300.0, "price": 24000.0},
        ],
        Rangs.CLASS_B: [
            {"name": "Corsair 128GB DDR5", "storage": 2500.0, "price": 56000.0},
            {"name": "Kingston 128GB DDR5", "storage": 2600.0, "price": 60000.0},
            {"name": "G.Skill 128GB DDR5", "storage": 2800.0, "price": 64000.0},
            {"name": "Corsair Dominator 128GB", "storage": 3000.0, "price": 70000.0},
        ],
        Rangs.CLASS_A: [
            {"name": "Corsair 256GB DDR5", "storage": 5000.0, "price": 156000.0},
            {"name": "Kingston 256GB DDR5", "storage": 5500.0, "price": 170000.0},
            {"name": "G.Skill 256GB DDR5", "storage": 6000.0, "price": 180000.0},
            {"name": "Corsair Dominator 256GB", "storage": 6500.0, "price": 200000.0},
        ],
        Rangs.CLASS_S: [
            {"name": "Corsair 512GB DDR5", "storage": 10000.0, "price": 640000.0},
            {"name": "Kingston 512GB DDR5", "storage": 12000.0, "price": 900000.0},
            {"name": "G.Skill 512GB DDR5", "storage": 15000.0, "price": 1160000.0},
        ],
    },
}

import random

def generate_crypto_currencies():
    cryptos = [
        # Symbol      to_buy_price
        ("BTC", 112743.24),
        ("ETH", 5985.36),
        ("BNB", 623.84),
        ("XRP", 41.23),
        ("ADA", 32.56),
        ("SOL", 1683.29),
        ("DOGE", 13.98),
        ("TRX", 8.39),
        ("DOT", 54.45),
        ("LTC", 334.20),
        ("MATIC", 44.68),
        ("SHIB", 0.002557),
        ("AVAX", 277.19),
        ("WBTC", 112328.10),
        ("UNI", 78.12),
        ("LINK", 92.33),
        ("ATOM", 68.56),
        ("ETC", 267.74),
        ("DAI", 90.65),
    ]
    result = {}
    for symbol, to_buy in cryptos:
        percent = random.uniform(0.01, 0.05)
        to_sale = to_buy * (1.0 - percent)
        if to_buy < 1:
            to_sale = round(to_sale, 6)
            to_buy_rounded = round(to_buy, 6)
        else:
            to_sale = round(to_sale, 2)
            to_buy_rounded = round(to_buy, 2)
        result[symbol] = {
            "to_buy": to_buy_rounded,
            "to_sale": to_sale
        }
    return result

CRYPTO_CURRENCIES = generate_crypto_currencies()

async def populate_database():
    """Заполняет базу данных компонентами"""
    conn = await aiosqlite.connect('db.db')
    
    await conn.execute('DELETE FROM components')
    await conn.execute('DELETE FROM cryptocurrencies')
    await conn.commit()
    
    total_inserted = 0
    
    for component_type in COMPONENTS_DATA:
        for rang in COMPONENTS_DATA[component_type]:
            for component in COMPONENTS_DATA[component_type][rang]:
                # Формируем характеристики
                characters = {}
                
                # Добавляем характеристики в зависимости от типа компонента
                if component_type == Component.GPU:
                    characters = {
                        "issues_cryptocurrencies": component["issues_cryptocurrencies"]
                    }
                elif component_type == Component.CPU:
                    characters = {
                        "luck": component["luck"]
                    }
                elif component_type == Component.SSD:
                    characters = {
                        "cool_down": component["cool_down"]
                    }
                elif component_type == Component.MAT_BOARD:
                    characters = {
                        "capacity": component["capacity"]
                    }
                elif component_type == Component.RAM:
                    characters = {
                        "storage": component["storage"]
                    }
                
                # Проверяем, существует ли уже такой компонент
                async with conn.execute(
                    'SELECT name FROM components WHERE name = ? AND type = ?',
                    (component["name"], component_type)
                ) as c:
                    exists = await c.fetchone()
                
                if not exists:
                    await conn.execute(
                        'INSERT INTO components (type, name, characters, price, rang) VALUES (?, ?, ?, ?, ?)',
                        (
                            component_type,
                            component["name"],
                            json.dumps(characters, ensure_ascii=False),
                            component["price"],
                            rang
                        )
                    )
                    total_inserted += 1
                    print(f"✓ Добавлен: {component_type} - {component['name']} [{rang}]")
                else:
                    print(f"⊘ Пропущен (уже есть): {component_type} - {component['name']}")
    
    for coin in CRYPTO_CURRENCIES:
        await conn.execute('INSERT INTO cryptocurrencies(name, to_sale, to_buy) VALUES(?, ?, ?)', (coin, CRYPTO_CURRENCIES[coin]['to_sale'], CRYPTO_CURRENCIES[coin]['to_buy']))
    
    await conn.commit()
    await conn.close()
    
    print(f"\n✅ Готово! Добавлено компонентов: {total_inserted}")

if __name__ == "__main__":
    print("🚀 Начинаем заполнение базы данных компонентами...\n")
    asyncio.run(populate_database())