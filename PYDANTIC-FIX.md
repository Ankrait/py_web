# Исправление ошибки с pydantic-core

## Проблема

```
Encountered error while generating package metadata.
╰─> pydantic-core
```

Эта ошибка возникает из-за проблем с компиляцией pydantic-core на некоторых системах Windows.

## Решения

### Решение 1: Используйте проверенный requirements-win.txt

Обновленный файл с совместимыми версиями:
```cmd
pip install -r requirements-win.txt
```

### Решение 2: Используйте минимальные зависимости

Самый надежный способ:
```cmd
pip install -r requirements-minimal.txt
```

### Решение 3: Установите без компиляции

```cmd
pip install --only-binary=:all: pydantic
pip install --only-binary=:all: pydantic-core
pip install -r requirements.txt
```

### Решение 4: Установите более старую версию pydantic

```cmd
pip install "pydantic<2.0"
pip install -r requirements.txt
```

### Решение 5: Используйте conda (если установлен)

```cmd
conda install pydantic
pip install -r requirements.txt
```

## Что было изменено

В requirements-win.txt:
- pydantic: 2.7.1 → 2.0.3
- typing-extensions: 4.15.0 → 4.7.1
- django-allauth - удален (может вызывать проблемы)
- Вернуты проверенные версии всех пакетов

## Устойчивые версии пакетов

| Пакет | Проблемная версия | Рабочая версия |
|-------|------------------|----------------|
| pydantic | 2.7.1 | 2.0.3 |
| typing-extensions | 4.15.0 | 4.7.1 |
| Pillow | 12.0.0 | 10.2.0 |
| Django | 5.0.4 | 5.0.4 (OK) |
| djangorestframework | 3.15.1 | 3.15.1 (OK) |

## Порядок установки (важно!)

1. **Очистите кэш pip:**
   ```cmd
   pip cache purge
   ```

2. **Обновите pip:**
   ```cmd
   python -m pip install --upgrade pip
   ```

3. **Установите системные зависимости:**
   - Установите [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)
   - Или Visual Studio Community с компонентами C++

4. **Установите зависимости:**
   ```cmd
   pip install -r requirements-win.txt
   ```

## Если ничего не помогает

### Вариант А: Удалите проблемные пакеты
Отредактируйте requirements.txt и закомментируйте:
```
# pydantic==2.7.1
# typing-extensions==4.15.0
# structlog==24.1.0
# sentry-sdk==2.1.1
# django-stubs==5.0.0
# types-redis==4.6.0
```

### Вариант Б: Используйте Docker
Docker решает все проблемы с зависимостями:
```cmd
start-docker.bat
```

## Проверка после установки

После успешной установки проверьте:
```cmd
python check_installation.py
```

Или запустите Django:
```cmd
python manage.py check
```

## Частая причина

Основная проблема - pydantic-core 2.7+ требует Rust компилятор на Windows.
Версия 2.0.3 использует pre-compiled wheels и работает без дополнительных настроек.