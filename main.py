from aiogram import Bot, Dispatcher, types, executor
from handlers.admin import register_admin_handlers
from handlers.user import register_user_handlers
import logging
from typing import Final
from Data import DataBase
import asyncio
import json
from utils import calculate_crypto_at_time
import random
from typing import Optional
from Data.Other import TIME_TO_COLLECT_COINS_IN_THE_VAULT

logging.basicConfig(
    filename='log.log',
    format='%(asctime)s - %(levelname)s - %(name)s:  %(message)s',
    level=logging.WARN,
    encoding='utf-8'
)

bot: Optional[Bot] = None
dp: Optional[Dispatcher] = None
db: Optional[DataBase] = None

async def on_startup(dp: Dispatcher):
    name: Final[str] = (await dp.bot.get_me()).username

    logging.warning(f'Бот был запущен с именем: {name}')

    asyncio.create_task(update_ram_storage(db))

async def update_ram_storage(db: DataBase):
    print('aloo')
    while True:
        users = await db.execute('SELECT user_id FROM user_data', fetchall=True)

        len_users = len(users)

        batch_size = len_users // 10 + 1
        print(batch_size)

        for i in range(0, len_users, batch_size):
            batch_users = users[i:i + batch_size]

            await update_ram_storage_batch(db, batch_users)

        await db.conn.commit()

        await asyncio.sleep(TIME_TO_COLLECT_COINS_IN_THE_VAULT)

async def update_ram_storage_batch(db: DataBase, batch: list):
    coins = await db.execute('SELECT name FROM cryptocurrencies', fetchall=True)
    
    for user_id in batch:
        user_id = user_id[0]
        _result = await db.execute('SELECT factor, storage, equipped_items, inventory FROM user_data WHERE user_id = ?', user_id)
        factor = _result[0]
        storage = _result[1]
        equipped_items = _result[2]
        inventory = _result[3]

        storage = json.loads(storage)
        equipped_items = json.loads(equipped_items)
        inventory = json.loads(inventory)

        if equipped_items['RAM'] == None and equipped_items['MAT_BOARD'] == None and not inventory['GPU']:
            continue

        crypto_at_time = await calculate_crypto_at_time(inventory['GPU'], json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', equipped_items['MAT_BOARD']))[0])['capacity'], db)

        crypto_coin = random.choice(coins)[0]

        if crypto_coin not in storage:
            storage.update({crypto_coin: crypto_at_time * factor})
        else:
            storage[crypto_coin] += crypto_at_time * factor
        
        await db.execute('UPDATE user_data SET storage = ? WHERE user_id = ?', json.dumps(storage, ensure_ascii=False), user_id)
    
    await db.conn.commit()

def start_bot(_bot: Bot, _dp: Dispatcher, _db: DataBase, *args, **kwargs):
    global bot, dp, db
    
    bot = _bot,
    dp = _dp
    db = _db
    
    register_admin_handlers(_bot, _dp, _db)
    register_user_handlers(_bot, _dp, _db)

    executor.start_polling(_dp, on_startup=on_startup)