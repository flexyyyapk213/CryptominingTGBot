from aiogram import types
from typing import Union
from copy import deepcopy

def build_keyboard(keyboards: list[list[Union[str]]]) -> list[list[types.KeyboardButton]]:
    """
    Создаёт types.ReplyKeyboardMarkup из массива.
    Пример: 
    ```python
    keyboards = [
        [
            'test', 'test1'
        ],
        [
            'test2', 'test3'
        ]
    ]

    types.ReplyKeyboardMarkup(build_keyboard(keyboards))
    ```
    """

    kbs = deepcopy(keyboards)

    for column in range(len(kbs)):
        for row in range(len(kbs[column])):
            kbs[column][row] = types.KeyboardButton(kbs[column][row])
    
    return kbs