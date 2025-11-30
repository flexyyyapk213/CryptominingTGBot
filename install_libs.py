import subprocess
from sys import executable
import importlib.util

if importlib.util.find_spec('alive_progress') is None:
    subprocess.run([executable, '-m', 'pip', 'install', 'alive_progress'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

from alive_progress import alive_it, styles

with open('requirements.txt') as f:
    for lib in alive_it(f.readlines(), title='Установка библиотек', spinner=styles.SPINNERS['pulse'], theme='smooth'):
        subprocess.run([executable, '-m', 'pip', 'install', lib], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)