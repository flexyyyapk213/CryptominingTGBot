from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils import open_i18n_text
from typing import Callable

SWEARING_OF_GOODS_BACK: InlineKeyboardButton = InlineKeyboardButton('◀', callback_data='swearing_goods -1')

SWEARING_OF_GOODS_FORWARD: InlineKeyboardButton = InlineKeyboardButton('▶', callback_data='swearing_goods 1')

SELECT_CLASS: Callable[[str], InlineKeyboardButton] = lambda class_name: InlineKeyboardButton(class_name, callback_data='select_class')

BACK_TO_PRODUCTS: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['back'], callback_data='swearing_goods 0')

BUY_PRODUCT: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['buy_product'], callback_data='buy_product')

BUY_CRYPTO: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['buy'], callback_data='buy_crypto')

EXCHANGE_CRYPTO: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['exchange_crypto'], callback_data='exchange_crypto 0')

BACK_EXCHANGE: Callable[[int], InlineKeyboardButton] = lambda page: InlineKeyboardButton('◀', callback_data=f'exchange_crypto {page-1}')

FORWARD_EXCHANGE: Callable[[int], InlineKeyboardButton] = lambda page: InlineKeyboardButton('▶', callback_data=f'exchange_crypto {page+1}')

EXCHANGE_COIN: Callable[[str], InlineKeyboardButton] = lambda coin: InlineKeyboardButton(coin, callback_data=f'exchange_coin {coin}')

BACK_TO_SHOP_MENU: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['back'], callback_data='back_to_shop_menu')

EQUIP_ITEMS: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['equip_items'], callback_data='equip_items')

REMOVE_COMPONENTS: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['remove_components'], callback_data='remove_components')

UPGRADES_FACTOR: Callable[[str], list[list[InlineKeyboardButton]]] = lambda lang: [
    [InlineKeyboardButton('+0.1x🚀', callback_data='upgrade_factor 0.1'), InlineKeyboardButton('🔄', callback_data='farm')],
    [InlineKeyboardButton('+0.5x🚀', callback_data='upgrade_factor 0.5'), InlineKeyboardButton('+1.0x🚀', callback_data='upgrade_factor 1.0'), InlineKeyboardButton('+1.5x🚀', callback_data='upgrade_factor 1.5')],
    [InlineKeyboardButton('+2.0x🚀', callback_data='upgrade_factor 2.0'), InlineKeyboardButton('+5.0x🚀', callback_data='upgrade_factor 5.0'), InlineKeyboardButton('+10.0x🚀', callback_data='upgrade_factor 10.0')],
    [InlineKeyboardButton(open_i18n_text(lang)['go_mine'], callback_data='mine'), InlineKeyboardButton(open_i18n_text(lang)['collect_coins_in_storage'], callback_data='collect_coins_from_the_vault')]
]

EXCHANGE_EVERYTHING: Callable[[str], InlineKeyboardButton] = lambda lang: InlineKeyboardButton(open_i18n_text(lang)['exchange_everything'], callback_data='exchange_coin everything')