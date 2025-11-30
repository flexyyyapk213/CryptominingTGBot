import aiosqlite
import asyncio
from dataclasses import dataclass
from aiogram import types
from typing import Union
from datetime import datetime
import json

@dataclass
class UserData:
    first_name: str
    user_name: str
    user_id: int
    usdt: float
    other_coins: dict
    room: str
    lang: str
    is_new: bool

class DataBase:
    def __init__(self, db_name: str='db.db') -> None:
        self.db_name = db_name

        loop = asyncio.get_event_loop()
        loop.run_until_complete(self.init())
    async def init(self):
        self.conn = await aiosqlite.connect(self.db_name)
        c = await self.conn.cursor()

        await c.execute("""CREATE TABLE IF NOT EXISTS user_data(
                        first_name TEXT,
                        user_name TEXT DEFAULT 'Пусто',
                        user_id INTEGER PRIMARY KEY,
                        room TEXT DEFAULT 'None',
                        registration_date TEXT,
                        usdt FLOAT DEFAULT 0.0,
                        other_coins TEXT DEFAULT '{}',
                        lang TEXT,
                        inventory TEXT DEFAULT '{\"GPU\": {}, \"CPU\": {}, \"RAM\": {}, \"SSD\": {}, \"MAT_BOARD\": {}, \"other\": {}}',
                        equipped_items TEXT DEFAULT '{\"GPU\": null, \"CPU\": null, \"RAM\": null, \"SSD\": null, \"MAT_BOARD\": null}',
                        factor REAL DEFAULT 1.0,
                        storage TEXT DEFAULT '{}'
                        )""")
        
        await c.execute("""CREATE TABLE IF NOT EXISTS components(
                        type TEXT,
                        name TEXT,
                        characters TEXT,
                        price FLOAT,
                        rang TEXT
                        )""")
        
        await c.execute("""CREATE TABLE IF NOT EXISTS cryptocurrencies(
                        name TEXT,
                        to_sale FLOAT,
                        to_buy FLOAT
                        )""")
        
        await self.conn.commit()
        await c.close()
    
    async def check_user(self, message: Union[types.Message, types.CallbackQuery]) -> UserData:
        sql = """
                                INSERT INTO user_data(user_id, first_name, user_name, registration_date, lang)
                                VALUES(?, ?, COALESCE(?, 'Пусто'), ?, ?)
                                ON CONFLICT(user_id) DO UPDATE SET
                                first_name = excluded.first_name,
                                user_name = COALESCE(excluded.user_name, 'Пусто')
                                RETURNING (registration_date = ?) AS is_new,
                                first_name, user_name, user_id, usdt, other_coins, room, lang
        """

        ts = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        async with self.conn.execute(sql, (message.from_user.id, message.from_user.first_name, message.from_user.username, ts, "ru_RU", ts)) as c:
            data = await c.fetchone()
            
            await self.conn.commit()

            return UserData(
                message.from_user.first_name,
                data[2],
                message.from_user.id,
                data[4],
                json.loads(data[5]),
                data[6],
                data[7],
                bool(data[0])
            )
    async def execute(self, query: str, *args, fetchall: bool=False) -> Union[aiosqlite.Row, None]:
        async with self.conn.execute(query, args) as c:
            return await c.fetchall() if fetchall else await c.fetchone()