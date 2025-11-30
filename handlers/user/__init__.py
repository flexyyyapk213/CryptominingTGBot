from aiogram import Bot, Dispatcher, types
from typing import Optional
# Для отладки в консоли(улучшенная версия print)
from icecream import ic
from Data import DataBase
from handlers.user.main import register_main_handlers
from keyboards.reply import MAIN_MENU
from keyboards.utils import build_keyboard

bot: Optional[Bot] = None
dp: Optional[Dispatcher] = None
db: Optional[DataBase] = None

async def start(message: types.Message):
    ud = await db.check_user(message)

    if ud.is_new:
        await db.execute('UPDATE user_data SET usdt = ? WHERE user_id = ?', 3500, message.from_user.id)

        await bot.send_message(message.from_user.id, 'Привет новый шахтёр!На твой счёт был пополнен 3500 USDT, воспользуйся ними с умом.', reply_markup=types.ReplyKeyboardMarkup(build_keyboard(MAIN_MENU(ud.lang)), resize_keyboard=True))
    else:
        await bot.send_message(message.from_user.id, 'Привет!', reply_markup=types.ReplyKeyboardMarkup(build_keyboard(MAIN_MENU(ud.lang)), resize_keyboard=True))

def register_user_handlers(_bot: Bot, _dp: Dispatcher, _db: DataBase, *args, **kwargs):
    global bot, dp, db
    bot = _bot
    dp = _dp
    db = _db

    dp.register_message_handler(start, commands='start')
    register_main_handlers(_bot, _dp, _db)