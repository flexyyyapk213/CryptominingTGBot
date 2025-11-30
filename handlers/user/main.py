"""
GPU -- Отвечает, сколько крипты будет выдавать за раз
SSD -- Отвечает за КД на майнинг(Чем лучше, тем меньше, пусть будет 10с.)
MAT_BOARD -- Отвечает, сколько GPU можно будет поставить
CPU -- Отвечает за удачу, выпадет ли крипта или нечего
"""

from aiogram import Bot, Dispatcher, types
from typing import Optional
# Для отладки в консоли(улучшенная версия print)
from icecream import ic
from Data import DataBase
from keyboards.reply import MAIN_MENU, SHOP_MENU
from keyboards.inline import (
    SWEARING_OF_GOODS_BACK,
    SWEARING_OF_GOODS_FORWARD,
    SELECT_CLASS,
    BACK_TO_PRODUCTS,
    BUY_PRODUCT,
    BUY_CRYPTO,
    EXCHANGE_CRYPTO,
    BACK_EXCHANGE,
    FORWARD_EXCHANGE,
    EXCHANGE_COIN,
    BACK_TO_SHOP_MENU,
    EQUIP_ITEMS,
    REMOVE_COMPONENTS,
    UPGRADES_FACTOR,
    EXCHANGE_EVERYTHING
)
from keyboards.utils import build_keyboard
from Data.Other.states import UserStates
from aiogram.dispatcher.storage import FSMContext
from utils import get_component, get_beautiful_text_characters, get_inventory, get_all_coins, humanize_digits, sort_component
from Data.Other import EMOJI_FOR_CLASS, type_component, trans_name_component, Component, Rangs, MULTIPLIER_FACTOR
from utils import open_i18n_text, calculate_condition, clump
import json
from aiosqlite import Connection
import random
from datetime import datetime, timedelta

bot: Optional[Bot] = None
dp: Optional[Dispatcher] = None
db: Optional[DataBase] = None

async def swearing_goods(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)
    
    add = int(call.data.split()[1])

    data = await state.get_data()

    if not data:
        return await call.answer(open_i18n_text(ud.lang)['return_to_shop'])

    await state.update_data(
        page=data['page']+add
    )

    if len(call.data.split()) == 3:
        await state.update_data(
            rang=call.data.split()[2],
            page=0
        )

    data = await state.get_data()
    
    component = await get_component(db.conn, type_component[data['type_component']], data['rang'], data['page'])

    move = types.InlineKeyboardMarkup()
    btns = []

    if not component:
        return await call.answer(open_i18n_text(ud.lang)['no_have_any'])
    
    if component[5]:
        btns.append(SWEARING_OF_GOODS_BACK)
    
    if component[6]:
        btns.append(SWEARING_OF_GOODS_FORWARD)
    
    btns.append(SELECT_CLASS(data['rang']))

    move.add(*btns)

    move.add(BUY_PRODUCT(ud.lang))

    characters = get_beautiful_text_characters(json.loads(component[2]))

    await call.message.edit_text(f'🏷Название: {component[1]}\n🖥Тип: {component[0]}\n{EMOJI_FOR_CLASS[component[4]]}Класс: {component[4]}\n⚙️Характеристики:\n{characters}\n\n💳Цена: {component[3]:.2f} USDT', reply_markup=move)

async def get_profile(user_id: int, conn: Connection) -> str:
    async with conn.execute('SELECT user_name, first_name, registration_date, usdt, other_coins, equipped_items FROM user_data WHERE user_id = ?', (user_id,)) as c:
        characters = await c.fetchone()
    
    balance_text = ""

    other_coins = json.loads(characters[4])

    count_other_coins = len(other_coins)

    equipped_items = json.loads(characters[5])

    count_gpu = len((await get_inventory(db.conn, user_id))['GPU'] or [])

    storage = json.loads((await db.execute('SELECT storage FROM user_data WHERE user_id = ?', user_id))[0])
    coins_collected_in_storage = await calculate_condition(conn, storage)

    for i, key in enumerate(other_coins):
        if i != count_other_coins-1:
            balance_text += f"    ├─ {round(other_coins[key], 5)} {key}\n"
        else:
            balance_text += f"    └─ {round(other_coins[key], 5)} {key}"
    
    profile_text = f"""╔════ ✦ Профиль майнера ✦ ════╗
   👤  Никнейм: {'@' + characters[0] if characters[0] != 'None' else characters[1]}
   🪙  Баланс
{balance_text}

   💼  Портфель: {humanize_digits(round(characters[3], 2), 'suffix')} USDT
   💾  Хранилище: {humanize_digits(round(coins_collected_in_storage, 2), 'suffix')} USDT

   ───────────────────
   ⚙️  Комплектующие
    ├─ GPU: {count_gpu} шт.
    ├─ CPU: {equipped_items['CPU'] if equipped_items['CPU'] is not None else '❌'}
    ├─ RAM: {equipped_items['RAM'] if equipped_items['RAM'] is not None else '❌'}
    ├─ SSD: {equipped_items['SSD'] if equipped_items['SSD'] is not None else '❌'}
    └─ MB: {equipped_items['MAT_BOARD'] if equipped_items['MAT_BOARD'] is not None else '❌'}
    ──────────────────
   📈  Статистика
    ├─ Hashrate: [В разработке]
    ├─ Efficiency: [В разработке]
    └─ Uptime: [В разработке]
   ───────────────────
   🏆  Ранг: [В разработке]
   📅  Стал майнером в: {characters[2]}
╚═════════════════════════╝"""

    return profile_text

async def get_farm_info(user_id: int, conn: Connection, state: FSMContext=None) -> str:
    async with conn.execute('SELECT equipped_items FROM user_data WHERE user_id = ?', (user_id,)) as c:
        equipped_items = json.loads((await c.fetchone())[0])
    
    crypto_at_time = 0.000000
    count_gpu = 0
    cd_mining = 10.0

    expect_cd = 0

    luck = json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', equipped_items['CPU']))[0])['luck']
    factor: int = (await db.execute('SELECT factor FROM user_data WHERE user_id = ?', user_id))[0]

    cd_mining -= json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', equipped_items['SSD']))[0])['cool_down']
    capacity = json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', equipped_items['MAT_BOARD']))[0])['capacity']
    inventory = await get_inventory(conn, user_id)

    balance = (await db.execute('SELECT usdt FROM user_data WHERE user_id = ?', user_id))[0]

    quantity_gpu = 0

    for _gpu_name, value in inventory['GPU'].items():
        quantity_gpu += value['count']
    
    data = await state.get_data()

    if 'cool_down' in data:
        time1 = datetime.strptime(data['cool_down'], '%Y-%m-%d %H:%M:%S') - datetime.now()
        expect_cd = max(0, time1.total_seconds())

    if data:
        if data['cd_mining'] == cd_mining and data['factor'] == factor and data['cpu_luck'] == luck and data['capacity'] == capacity and data['count_gpu'] == quantity_gpu:
            text = f"""
🍀Удача: {luck}%
⏱️КД на майнинг: {round(cd_mining, 2)}сек.
🪙Крипты: {data['crypto_at_time']:.6f} за раз
🚀Множитель: {factor:.1f}x
🔄Ожидать: {round(expect_cd, 2)} сек.
💾Хранилище: {humanize_digits(round(data['coins_collected_in_storage'], 2), 'suffix')} USDT

💰Баланс: {humanize_digits(round(balance, 2), 'suffix')} USDT

🚀0.1x: {humanize_digits((factor + 0.1) * MULTIPLIER_FACTOR, 'suffix')}$
🚀0.5x: {humanize_digits((factor + 0.5) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀1.0x: {humanize_digits((factor + 1.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀1.5x: {humanize_digits((factor + 1.5) * MULTIPLIER_FACTOR, 'suffix')}$
🚀2.0x: {humanize_digits((factor + 2.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀5.0x: {humanize_digits((factor + 5.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀10.0x: {humanize_digits((factor + 10.0) * MULTIPLIER_FACTOR, 'suffix')}$
""".strip()
            
            return text

    for i in range(capacity):
        gpu_name = list(inventory['GPU'].keys())[i]

        count_multiply = clump(abs(count_gpu - inventory['GPU'][gpu_name]['count']), 0, capacity)
        
        count_gpu = clump(count_gpu + inventory['GPU'][gpu_name]['count'], 0, capacity)

        crypto_at_time += json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', gpu_name))[0])['issues_cryptocurrencies'] * count_multiply

        if count_gpu == capacity:
            break

        if len(list(inventory['GPU'].keys())) == i+1:
            break
    
    storage = json.loads((await db.execute('SELECT storage FROM user_data WHERE user_id = ?', user_id))[0])
    coins_collected_in_storage = await calculate_condition(conn, storage)
    
    await state.update_data(
        cd_mining=cd_mining,
        crypto_at_time=crypto_at_time,
        factor=factor,
        cpu_luck=luck,
        capacity=capacity,
        count_gpu=quantity_gpu,
        coins_collected_in_storage=coins_collected_in_storage
    )
    
    text = f"""
🍀Удача: {luck}%
⏱️КД на майнинг: {round(cd_mining, 2)}сек.
🪙Крипты: {crypto_at_time:.6f} за раз
🚀Множитель: {factor:.1f}x
🔄Ожидать: {round(expect_cd, 2)} сек.
💾Хранилище: {humanize_digits(round(coins_collected_in_storage, 2), 'suffix')} USDT

💰Баланс: {humanize_digits(round(balance, 2), 'suffix')} USDT

🚀0.1x: {humanize_digits((factor + 0.1) * MULTIPLIER_FACTOR, 'suffix')}$
🚀0.5x: {humanize_digits((factor + 0.5) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀1.0x: {humanize_digits((factor + 1.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀1.5x: {humanize_digits((factor + 1.5) * MULTIPLIER_FACTOR, 'suffix')}$
🚀2.0x: {humanize_digits((factor + 2.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀5.0x: {humanize_digits((factor + 5.0) * MULTIPLIER_FACTOR, 'suffix')}$ 🚀10.0x: {humanize_digits((factor + 10.0) * MULTIPLIER_FACTOR, 'suffix')}$
""".strip()

    return text

async def text(message: types.Message, state: FSMContext):
    ud = await db.check_user(message)

    if message.text == MAIN_MENU(ud.lang)[0][1]:
        await UserStates.shop.set()

        await bot.send_message(message.from_user.id, 'Добро пожаловать в магазин!', reply_markup=types.ReplyKeyboardMarkup(build_keyboard(SHOP_MENU(ud.lang)), resize_keyboard=True))
    elif message.text == MAIN_MENU(ud.lang)[0][0]:
        async with db.conn.execute('SELECT equipped_items FROM user_data WHERE user_id = ?', (message.from_user.id,)) as c:
            equipped_items = json.loads((await c.fetchone())[0])
        
        if equipped_items['CPU'] is None or equipped_items['RAM'] is None or equipped_items['SSD'] is None or equipped_items['MAT_BOARD'] is None:
            return await message.answer('У вас не установлено некоторые комплектующие.')
        
        upgrade_factor = types.InlineKeyboardMarkup(inline_keyboard=UPGRADES_FACTOR(ud.lang))
        
        await message.answer(await get_farm_info(ud.user_id, db.conn, state), reply_markup=upgrade_factor)
    elif message.text == MAIN_MENU(ud.lang)[1][0]:
        btn = types.InlineKeyboardMarkup()
        btn.add(EQUIP_ITEMS(ud.lang))

        await message.answer(await get_profile(message.from_user.id, db.conn), reply_markup=btn)

async def shops(message: types.Message, state: FSMContext):
    ud = await db.check_user(message)
    
    if message.text in SHOP_MENU(ud.lang)[0] or message.text in SHOP_MENU(ud.lang)[1]:
        await state.update_data(
            product=message.text,
            type_component=message.text[1:].replace('⌨️'[1], ''),
            rang=Rangs.CLASS_G,
            page=0
            )
        component = await get_component(db.conn, type_component[message.text[1:].replace('⌨️'[1], '')], Rangs.CLASS_G, 0)

        move = types.InlineKeyboardMarkup()
        btns = []

        if not component:
            return await message.answer('На данный момент нечего нет.')
        
        if component[6]:
            btns.append(SWEARING_OF_GOODS_FORWARD)
        
        btns.append(SELECT_CLASS(Rangs.CLASS_G))
        
        move.add(*btns)

        move.add(BUY_PRODUCT(ud.lang))

        characters = get_beautiful_text_characters(json.loads(component[2]))

        await message.reply(f'🏷Название: {component[1]}\n🖥Тип: {component[0]}\n{EMOJI_FOR_CLASS[component[4]]}Класс: {component[4]}\n⚙️Характеристики:\n{characters}\n💳Цена: {component[3]:.2f} USDT', reply_markup=move)
    elif message.text == SHOP_MENU(ud.lang)[2][0]:
        buy_or_exchange = types.InlineKeyboardMarkup()
        buy_or_exchange.add(BUY_CRYPTO(ud.lang), EXCHANGE_CRYPTO(ud.lang))

        condition = await calculate_condition(db.conn, ud.other_coins)

        await message.answer(f'💸У вас на балансе: {ud.usdt} USDT\n💰Другие монеты в переводе на USDT: {condition}', reply_markup=buy_or_exchange)
    elif message.text == SHOP_MENU(ud.lang)[3][0]:
        await state.finish()

        await bot.send_message(message.from_user.id, 'Привет!', reply_markup=types.ReplyKeyboardMarkup(build_keyboard(MAIN_MENU(ud.lang)), resize_keyboard=True))

async def select_class(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)

    classes = types.InlineKeyboardMarkup(row_width=3)
    btns = []

    for _class_select in EMOJI_FOR_CLASS:
        btns.append(types.InlineKeyboardButton(_class_select, callback_data=f'swearing_goods 0 {_class_select}'))

    classes.add(*btns)

    classes.add(BACK_TO_PRODUCTS(ud.lang))

    await call.message.edit_text(open_i18n_text(lang=ud.lang)['select_class'], reply_markup=classes)

async def buy_product(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)

    data = await state.get_data()

    component = await get_component(db.conn, data['type_component'], data['rang'], data['page'])

    if not component or component is None:
        return await call.answer(open_i18n_text(ud.lang)['none_product'], show_alert=True)

    if ud.usdt < component[3]: 
        return await call.answer(open_i18n_text(ud.lang)['no_have_money'], show_alert=True)
    
    inventory: dict = await get_inventory(db.conn, call.from_user.id)
    
    price = 0.0

    async with db.conn.execute('SELECT price FROM components WHERE name = ?', (component[1],)) as c:
        price = (await c.fetchone())[0]

    count = 1

    if component[1] in inventory[trans_name_component[data['type_component']]]:
        count += inventory[trans_name_component[data['type_component']]][component[1]]['count']

    inventory[trans_name_component[data['type_component']]].update({component[1]: {"rang": data['rang'], "type": data['type_component'], "price": price, "count": count}})

    if data['type_component'] == 'Видеокарта':
        inventory['GPU'] = {k: v for k, v in sorted(inventory['GPU'].items(), key=lambda item: item[1]['price'], reverse=True)}

    await db.conn.execute('UPDATE user_data SET inventory = ?, usdt = ? WHERE user_id = ?', (json.dumps(inventory, ensure_ascii=False), ud.usdt - price, call.from_user.id))
    await db.conn.commit()

    await call.answer(open_i18n_text(ud.lang)['you_buy_this_product'], show_alert=True)

async def exchange_crypto(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)
    
    page = int(call.data.split()[1])

    coins = await get_all_coins(db.conn, page)

    _coins = types.InlineKeyboardMarkup(row_width=4)
    btns = []

    output = ''
    for coin in coins[0]:
        output += f'<b>{coin}</b>: {coins[0][coin]["to_sale"]} USDT {"<b>👝" + str(round(ud.other_coins[coin], 2)) + "</b>" if coin in ud.other_coins else ""}\n'

        btns.append(EXCHANGE_COIN(coin))
    
    _coins.add(*btns)

    btns.clear()

    if page != 0:
        btns.append(BACK_EXCHANGE(page))
    
    if coins[1]:
        btns.append(FORWARD_EXCHANGE(page))
    
    _coins.add(*btns)

    _coins.add(EXCHANGE_EVERYTHING(ud.lang))

    _coins.add(BACK_TO_SHOP_MENU(ud.lang))
    
    await call.message.edit_text('Вся стоимость крипты:\n\n'+output, reply_markup=_coins, parse_mode='html')

async def shop_menu(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)

    buy_or_exchange = types.InlineKeyboardMarkup()
    buy_or_exchange.add(BUY_CRYPTO(ud.lang), EXCHANGE_CRYPTO(ud.lang))

    condition = await calculate_condition(db.conn, ud.other_coins)

    await call.message.edit_text(open_i18n_text(ud.lang)['your_balance'].format(usdt=ud.usdt, condition=condition), reply_markup=buy_or_exchange)

async def exchange_cryptocoin(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)
    
    coin = ' '.join(call.data.split()[1:])

    if coin == 'everything':
        _price = await calculate_condition(db.conn, ud.other_coins)

        await db.execute('UPDATE user_data SET usdt = ? WHERE user_id = ?', _price, ud.user_id)
        await db.execute('UPDATE user_data SET other_coins = ? WHERE user_id = ?', '{}', ud.user_id)

        await db.conn.commit()

        return await call.message.answer(open_i18n_text(ud.lang)['successfully_exchange_all_coins'].format(count_coin_exchanged=_price, coin_exchanged='USDT'))

    if coin not in ud.other_coins:
        return await call.answer(open_i18n_text(ud.lang)['no_have_coin_for_exchange'].format(crypto_coin=coin), show_alert=True)

    price = 0.0
    count_coin = 0.0

    async with db.conn.execute('SELECT to_sale FROM cryptocurrencies WHERE name = ?', (coin,)) as c:
        currency = (await c.fetchone())[0]

        ud.usdt += ud.other_coins[coin] * currency
        
        count_coin = ud.other_coins[coin]
        price = ud.other_coins[coin] * currency

        ud.other_coins[coin] = 0.0
    
    await db.conn.execute('UPDATE user_data SET usdt = ?, other_coins = ? WHERE user_id = ?', (ud.usdt, json.dumps(ud.other_coins, ensure_ascii=False), call.from_user.id))
    await db.conn.commit()

    await call.message.answer(open_i18n_text(ud.lang)['exchange_successful'].format(count_coin_for_exchange=count_coin, coin_for_exchange=coin, count_coin_exchanged=price, coin_exchanged='USDT'))

async def view_classes(call: types.CallbackQuery):
    ud = await db.check_user(call)

    set_class = types.InlineKeyboardMarkup(1)
    set_class.add(
        types.InlineKeyboardButton('G', callback_data='set_equip_class G'),
        types.InlineKeyboardButton('F', callback_data='set_equip_class F'),
        types.InlineKeyboardButton('E', callback_data='set_equip_class E'),
        types.InlineKeyboardButton('D', callback_data='set_equip_class D'),
        types.InlineKeyboardButton('C', callback_data='set_equip_class C'),
        types.InlineKeyboardButton('B', callback_data='set_equip_class B'),
        types.InlineKeyboardButton('A', callback_data='set_equip_class A'),
        types.InlineKeyboardButton('S', callback_data='set_equip_class S'),
        REMOVE_COMPONENTS(ud.lang),
        types.InlineKeyboardButton(open_i18n_text(ud.lang)['back'], callback_data='back_to_profile')
    )

    await call.message.edit_text(open_i18n_text(ud.lang)['select_class'], reply_markup=set_class)

async def upgrade_factor(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)

    value_upgrade = float(call.data.split()[1])

    factor: float = (await db.execute('SELECT factor FROM user_data WHERE user_id = ?', ud.user_id))[0]

    if ud.usdt < (factor + value_upgrade) * MULTIPLIER_FACTOR:
        return await call.answer(open_i18n_text(ud.lang)['no_have_money'], show_alert=True)
    
    await db.execute('UPDATE user_data SET factor = factor + ?, usdt = usdt - ? WHERE user_id = ?', value_upgrade, (factor + value_upgrade) * MULTIPLIER_FACTOR, ud.user_id)
    await db.conn.commit()

    await call.answer(open_i18n_text(ud.lang)['factor_is_upgraded'].format(value_upgrade=value_upgrade))

    upgrade_factor = types.InlineKeyboardMarkup(inline_keyboard=UPGRADES_FACTOR(ud.lang))
    
    await call.message.edit_text(await get_farm_info(ud.user_id, db.conn, state), reply_markup=upgrade_factor)

async def calls(call: types.CallbackQuery, state: FSMContext):
    ud = await db.check_user(call)

    if call.data == 'back_to_profile':
        btn = types.InlineKeyboardMarkup()
        btn.add(EQUIP_ITEMS(ud.lang))

        await call.message.answer(await get_profile(call.from_user.id, db.conn), reply_markup=btn)
    elif call.data.startswith('set_equip_class '):
        item_class = call.data.split()[1]

        async with db.conn.execute('SELECT inventory, equipped_items FROM user_data WHERE user_id = ?', (call.from_user.id,)) as c:
            inventory, equipped_items = await c.fetchone()
            inventory = json.loads(inventory)
            equipped_items = json.loads(equipped_items)

        for _type_component in [Component.CPU, Component.SSD, Component.RAM, Component.MAT_BOARD]:
            best_component = await sort_component(inventory[trans_name_component[_type_component]], _type_component, item_class)

            if best_component is None:
                continue

            if equipped_items[trans_name_component[_type_component]] is not None:
                if inventory[trans_name_component[_type_component]].get(equipped_items[trans_name_component[_type_component]], False):
                    inventory[trans_name_component[_type_component]][equipped_items[trans_name_component[_type_component]]]['count'] += 1
                else:
                    character_component = await db.execute('SELECT type, price, rang FROM components WHERE name = ?', equipped_items[trans_name_component[_type_component]])

                    inventory[trans_name_component[_type_component]].update({equipped_items[trans_name_component[_type_component]]: {"rang": character_component[2], "type": character_component[0], "price": character_component[1], "count": 1}})
            
            if inventory[trans_name_component[_type_component]][best_component['name']]['count'] == 1:
                inventory[trans_name_component[_type_component]].pop(best_component['name'])
            else:
                inventory[trans_name_component[_type_component]][best_component['name']]['count'] -= 1
            
            equipped_items[trans_name_component[_type_component]] = best_component['name']
        
        await db.conn.execute('UPDATE user_data SET inventory = ?, equipped_items = ? WHERE user_id = ?', (json.dumps(inventory, ensure_ascii=False), json.dumps(equipped_items, ensure_ascii=False), call.from_user.id))
        await db.conn.commit()

        await call.answer(open_i18n_text(ud.lang)['components_is_installed'].format(item_class=item_class))
    elif call.data == 'remove_components':
        _exc = await db.execute('SELECT inventory, equipped_items FROM user_data WHERE user_id = ?', ud.user_id)
        inventory: dict = json.loads(_exc[0])
        equipped_items: dict = json.loads(_exc[1])

        for key, value in equipped_items.items():
            if value is None:
                continue

            if value in inventory[key]:
                inventory[key][value]['count'] += 1
            else:
                info_component = await db.execute('SELECT rang, type, price FROM components WHERE name = ?', value)

                inventory[key].update({value: {"rang": info_component[0], "type": info_component[1], "price": info_component[2], "count": 1}})
            
            equipped_items[key] = None
        
        await db.execute('UPDATE user_data SET inventory = ?, equipped_items = ? WHERE user_id = ?', json.dumps(inventory, ensure_ascii=False), json.dumps(equipped_items, ensure_ascii=False), ud.user_id)
        await db.conn.commit()

        await call.answer(open_i18n_text(ud.lang)['components_is_removed'])
    elif call.data == 'mine':
        async with db.conn.execute('SELECT equipped_items FROM user_data WHERE user_id = ?', (call.from_user.id,)) as c:
            equipped_items = json.loads((await c.fetchone())[0])
        
        if equipped_items['CPU'] is None or equipped_items['RAM'] is None or equipped_items['SSD'] is None or equipped_items['MAT_BOARD'] is None:
            return await call.message.answer(open_i18n_text(ud.lang)['no_have_components'])
        
        data = await state.get_data()

        if 'cd_mining' not in data:
            await get_farm_info(call.from_user.id, db.conn, state)
            data = await state.get_data()
        
        if 'cool_down' not in data:
            await state.update_data(
                cool_down=(datetime.now() + timedelta(seconds=data['cd_mining'])).strftime('%Y-%m-%d %H:%M:%S')
            )
        elif datetime.strptime(data['cool_down'], '%Y-%m-%d %H:%M:%S') > datetime.now():
            time1 = datetime.strptime(data['cool_down'], '%Y-%m-%d %H:%M:%S') - datetime.now()
            seconds = time1.seconds % 60

            return await call.answer(open_i18n_text(ud.lang)['cd_mining_not_over'].format(seconds_left=seconds))
        else:
            await state.update_data(
                cool_down=(datetime.now() + timedelta(seconds=data['cd_mining'])).strftime('%Y-%m-%d %H:%M:%S')
            )

        luck = json.loads((await db.execute('SELECT characters FROM components WHERE name = ?', equipped_items['CPU']))[0])['luck']

        is_lucky = random.randint(0, 100)

        is_lucky = is_lucky < luck

        all_coins = await db.execute('SELECT name FROM cryptocurrencies', fetchall=True)

        if is_lucky:
            coin = random.choice(all_coins)[0]
            count_coin = data['crypto_at_time'] * data['factor'] if random.randint(0, 100) < luck else data['crypto_at_time']

            if coin in ud.other_coins:
                ud.other_coins[coin] += count_coin
            else:
                ud.other_coins[coin] = count_coin
            
            await db.execute('UPDATE user_data SET other_coins = ? WHERE user_id = ?', json.dumps(ud.other_coins, ensure_ascii=False), call.from_user.id)
            await db.conn.commit()

            await call.answer(open_i18n_text(ud.lang)['you_get_coins'].format(count_coin=count_coin, coin=coin))
        else:
            await call.answer(open_i18n_text(ud.lang)['not_lucky'])
    elif call.data == 'farm':
        upgrade_factor = types.InlineKeyboardMarkup(inline_keyboard=UPGRADES_FACTOR(ud.lang))
        
        await call.message.edit_text(await get_farm_info(ud.user_id, db.conn, state), reply_markup=upgrade_factor)
    elif call.data == 'collect_coins_from_the_vault':
        storage = json.loads((await db.execute('SELECT storage FROM user_data WHERE user_id = ?', call.from_user.id))[0])

        for coin, count in storage.items():
            if coin not in ud.other_coins:
                ud.other_coins.update({coin: count})
            else:
                ud.other_coins[coin] += count
        
        await db.execute('UPDATE user_data SET other_coins = ?, storage = ? WHERE user_id = ?', json.dumps(ud.other_coins, ensure_ascii=False), json.dumps({}), call.from_user.id)
        await db.conn.commit()

        await call.answer(open_i18n_text(ud.lang)['successful_exchange'].format(count_usdt=humanize_digits(await calculate_condition(db.conn, storage), 'suffix')))

        upgrade_factor = types.InlineKeyboardMarkup(inline_keyboard=UPGRADES_FACTOR(ud.lang))
        
        await call.message.edit_text(await get_farm_info(ud.user_id, db.conn, state), reply_markup=upgrade_factor)

def register_main_handlers(_bot: Bot, _dp: Dispatcher, _db: DataBase, *args, **kwargs):
    global bot, dp, db
    bot = _bot
    dp = _dp
    db = _db

    dp.register_message_handler(shops, lambda message: message.chat.type == 'private', content_types='text', state=UserStates.shop)
    dp.register_callback_query_handler(swearing_goods, lambda call: call.message.chat.type == 'private' and call.data.startswith('swearing_goods '), state=UserStates.shop)
    dp.register_callback_query_handler(select_class, lambda call: call.message.chat.type == 'private' and call.data == 'select_class', state=UserStates.shop)
    dp.register_callback_query_handler(buy_product, lambda call: call.message.chat.type == 'private' and call.data == 'buy_product', state=UserStates.shop)
    dp.register_callback_query_handler(exchange_crypto, lambda call: call.message.chat.type == 'private' and call.data.startswith('exchange_crypto '), state=UserStates.shop)
    dp.register_callback_query_handler(shop_menu, lambda call: call.message.chat.type == 'private' and call.data == 'back_to_shop_menu', state=UserStates.shop)
    dp.register_callback_query_handler(exchange_cryptocoin, lambda call: call.message.chat.type == 'private' and call.data.startswith('exchange_coin '), state=UserStates.shop)
    dp.register_callback_query_handler(view_classes, lambda call: call.message.chat.type == 'private' and call.data == 'equip_items')
    dp.register_callback_query_handler(upgrade_factor, lambda call: call.message.chat.type == 'private' and call.data.startswith('upgrade_factor '))
    dp.register_message_handler(text, lambda message: message.chat.type == 'private', content_types='text')
    dp.register_callback_query_handler(calls, lambda call: call.message.chat.type == 'private')