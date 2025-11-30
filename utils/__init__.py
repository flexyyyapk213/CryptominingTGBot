import json
from pathlib import Path
from json import load, loads
from aiosqlite.core import Connection
from typing import Any, Optional, Union
from functools import lru_cache
from types import MappingProxyType
from Data.Other import Component, Rangs, suffix_table
from typing import Union, Optional

@lru_cache(maxsize=None)
def _open_i18n_text(lang: str) -> MappingProxyType[str, Any]:
    p = Path(__file__).resolve()

    project_root = p.parents[1] / 'i18n' / lang / 'text.json'

    with open(project_root, encoding='utf-8') as f:
        return MappingProxyType(load(f))

def open_i18n_text(lang: str) -> MappingProxyType[str, Any]:
    """
    Открывает json файл из папки i18n и возвращает dict.

    lang (str): Язык(Строго указывать как в папке!)
    """

    return _open_i18n_text(lang)

async def get_component(conn: Connection, component: Union[Component, str], rang: Union[Rangs, str], page: int) -> list[Any]:
    """
    Получает компонент по критериям.
    Возвращает:
        type TEXT,
        name TEXT,
        characters TEXT,
        price FLOAT,
        rang TEXT
    И также:
        page не равно 0,
        page меньше, чем кол-во найденных по запросу
    """
    async with conn.execute('SELECT * FROM components WHERE type = ? AND rang = ? ORDER BY price ASC', (component, rang)) as c:
        components = await c.fetchall()

        if not components:
            return []
        
        return list(components[page]) + [page != 0, page < len(components)-1]

def get_beautiful_text_characters(characters: dict):
    text = ''

    for key, value in characters.items():
        match key:
            case "issues_cryptocurrencies":
                text += f'🪙Заработок крипты: {value:.6f}\n'
            case 'luck':
                text += f'🍀Удача: {value}%\n'
            case 'storage':
                text += f'💾Хранилище: {value}\n'
            case 'cool_down':
                text += f'⏱️КД на майнинг: {10 - value:.2f}сек.\n'
            case 'capacity':
                text += f'📼Вместимость: {value}\n'
    
    return text

async def get_inventory(conn: Connection, user_id: int) -> dict:
    """
    Получает инвентарь пользователя.
    """

    async with conn.execute('SELECT inventory FROM user_data WHERE user_id = ?', (user_id,)) as c:
        inventory = await c.fetchone()

        return loads(inventory[0])

async def calculate_condition(conn: Connection, other_coins: dict) -> float:
    """
    Считает сколько всего USDT в переводе на другие монеты.
    """

    price = 0.0

    coins = {}

    async with conn.execute('SELECT name, to_sale FROM cryptocurrencies') as c:
        _coins = await c.fetchall()

        for _coin in _coins:
            coins.update({_coin[0]: _coin[1]})

    for coin in other_coins:
        price += other_coins[coin] * coins[coin]
    
    return price

async def get_all_coins(conn: Connection, page: int, count: int=16) -> tuple:
    """
    Возвращает все монеты, в котором будет стоимость продажи и покупки
    """
    async with conn.execute('SELECT name, to_sale, to_buy FROM cryptocurrencies') as c:
        _coins = await c.fetchall()

        coins = {}

        for i, coin in enumerate(_coins[page*count:(page+1)*count]):
            coins.update({coin[0]: {"to_sale": coin[1], "to_buy": coin[2]}})
        
        return coins, len(_coins) > (page+1)*count

async def sale_cryptocoin(conn: Connection, user_id: int, coin: str, count: int) -> None:
    async with conn.execute('SELECT to_sale FROM cryptocurrencies WHERE name = ?', (coin,)) as c:
        _to_sale = (await c.fetchone())[0]

    async with conn.execute('SELECT other_coins FROM user_data WHERE user_id = ?', (user_id,)) as c:
        other_coins = json.loads((await c.fetchone())[0])
    
    if coin not in other_coins:
        # Нету монеты вообще
        return None
    
    if other_coins[coin] < count:
        # Недостаточно монет
        return None

    sum_usdt = count * _to_sale
    other_coins[coin] -= count
    
    await conn.execute('UPDATE user_data SET other_coins = ? WHERE user_id = ?', (json.dumps(other_coins, ensure_ascii=False), user_id))
    await conn.execute('UPDATE user_data SET usdt = usdt - ? WHERE user_id = ?', (sum_usdt, user_id))
    await conn.commit()

def humanize_digits(digits: int, mode: str='space') -> str:
    if mode == 'space':
        return f"{digits:,}".replace(',', ' ')
    elif mode == 'suffix':
        count_digit = len(str(int(digits)))
        
        if count_digit < 4:
            return str(digits)
        
        global suffix_table

        minus_number_alignment = count_digit - (count_digit % 3)
        plus_number_alignment = count_digit + (count_digit % 3)

        constant_number_alignment = suffix_table[plus_number_alignment] if suffix_table.get(plus_number_alignment, False) else suffix_table[minus_number_alignment]

        return f"{round(digits / constant_number_alignment['divide'], 2)} {constant_number_alignment['prefix']}"

async def sort_component(components: dict, _type: str, rang: str) -> Optional[dict]:
    best_component: Optional[dict] = None

    try:
        for component in components:
            characters: dict = components[component]

            if characters['rang'] != rang or characters['type'] != _type:
                continue

            match _type:
                case Component.CPU:
                    ...
                case Component.GPU:
                    ...
                case Component.RAM:
                    ...
                case Component.SSD:
                    ...
                case Component.MAT_BOARD:
                    ...
            
            # FIXME: Убрать, т.к это временно, потому что характеристиков ещё нет
            if best_component is None:
                best_component = {"name": component, **characters}
            else:
                if characters['price'] > best_component['price']:
                    best_component = {"name": component, **characters}
        
        return best_component
    except:
        return None

def clump(value: Union[int, float], min_value: Union[int, float], max_value: Union[int, float]) -> Union[int, float]:
    return max(min_value, min(value, max_value))

async def calculate_crypto_at_time(gpus: dict, capacity: int, db: Connection):
    crypto_at_time = 0.000000

    gpu_data = {}
    count_gpu = 0
    
    for gpu_name, values in gpus.items():
        count_multiply = min(values['count'], capacity - count_gpu)

        values['count'] = count_multiply

        count_gpu += count_multiply

        gpu_data.update({gpu_name: values})

        if count_gpu == capacity:
            break
    
    if gpu_data:
        placeholders = ','.join('?' * len(gpu_data))
        query = f'SELECT name, characters FROM components WHERE name IN ({placeholders})'
        rows = await db.execute(query, *list(gpu_data.keys()), fetchall=True)
        print(rows)
        
        crypto_rates = {row[0]: json.loads(row[1])['issues_cryptocurrencies'] for row in rows}
        
        for gpu_name in gpu_data:
            crypto_at_time += crypto_rates.get(gpu_name, 0) * gpu_data[gpu_name]['count']
    
    return crypto_at_time