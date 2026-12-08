# CryptoMiningTGBot

<table>
  <thead>
    <tr>
      <th colspan="3" align="center">Пример работы</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td align="center">
        <img src="./screenshots/choice_components_class.png" alt="Выбор комплектующих определённого класса" /><br />
        Выбор комплектующих определённого класса
      </td>
      <td align="center">
        <img src="./screenshots/exch.png" alt="Обмен криптовалюты" /><br />
        Обмен криптовалюты
      </td>
      <td align="center">
        <img src="./screenshots/farm.png" alt="Ферма криптовалюты" /><br />
        Ферма криптовалюты
      </td>
    </tr>
    <tr>
      <td align="center">
        <img src="./screenshots/profile.png" alt="Профиль" /><br />
        Профиль
      </td>
      <td align="center">
        <img src="./screenshots/store.png" alt="Выбор комплектующих" /><br />
        Выбор комплектующих
      </td>
      <td align="center">
        <img src="./screenshots/store_buttons.png" alt="Кнопки в магазине" /><br />
        Кнопки в магазине
      </td>
    </tr>
  </tbody>
</table>

## Запуск

Установите необходимые библиотеки в `requirements.txt`

```bash
pip install -r requirements.txt
```

Запустите `populate_components.py` чтобы сформировать товары и криптовалюту в базе данных. По желанию можно добавить свои.

```bash
python populate_components.py
```

В корне папки создайте файл `.env` и в строке введите токен бота:
```env
BOT_TOKEN=abcdefg
```

Запустите скрипт:

```bash
python run.py
```

## Локализация

В папке `i18n` Содержаться папки с названием `страна_ЯЗЫК`. В каждой папке должен лежать один файл: `text.json`, за основу ключей и вид значений берите в `i18n/ru_RU/text.json`. Ограничений в языках нет, но вам придётся самому сделать выбор языков в боте.