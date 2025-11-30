from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from utils import open_i18n_text

REMOVE = ReplyKeyboardRemove

MAIN_MENU: list[list] = lambda lang: open_i18n_text(lang)['MAIN_MENU']

SHOP_MENU: list[list] = lambda lang: open_i18n_text(lang)['SHOP_MENU']