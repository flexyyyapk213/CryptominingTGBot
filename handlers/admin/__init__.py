from aiogram import Bot, Dispatcher
from typing import Optional
# Для отладки в консоли(улучшенная версия print)
from icecream import ic
from Data import DataBase

bot: Optional[Bot] = None
dp: Optional[Dispatcher] = None
db: Optional[DataBase] = None

def register_admin_handlers(_bot: Bot, _dp: Dispatcher, _db: DataBase, *args, **kwargs):
    global bot, dp, db
    bot = _bot
    dp = _dp
    db = _db