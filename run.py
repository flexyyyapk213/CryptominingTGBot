try:
    from aiogram import Bot, Dispatcher
    from secret import Tokens
    from main import start_bot
    from typing import Final
    from Data import DataBase
    from aiogram.contrib.fsm_storage.memory import MemoryStorage
    import sys
    import asyncio

    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    SECRETS: Final[Tokens] = Tokens(

    )

    storage = MemoryStorage()
    bot = Bot(SECRETS.BOT_TOKEN)
    dp = Dispatcher(bot, storage=storage)
    db = DataBase()

    start_bot(bot, dp, db)
except ModuleNotFoundError:
    import install_libs
    import sys
    import subprocess

    #Перезапуск скрипта
    subprocess.run([sys.executable] + sys.argv)
    sys.exit()
except Exception as e:
    import traceback
    traceback.print_exc()