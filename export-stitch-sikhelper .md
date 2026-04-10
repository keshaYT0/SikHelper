---
description: Перенос экрана из Stitch-проекта "SikHelper UI Redesign" в Python/Tkinter-приложение SikHelper
---

# Перенос интерфейса Stitch → SikHelper

**Использование:** `/export-stitch-screen` или скажи: "Примени инструкцию Pixel-Perfect для экрана [Название экрана] из Stitch"

## Контекст проекта

- **Stitch-проект:** "SikHelper UI Redesign" — содержит макеты всех экранов в стиле "Obsidian Mod"
- **Приложение:** Python/CustomTkinter проект `SikHelper`
- **Стиль:** Тёмный обсидиан + лавандовые акценты. Фреймы строятся через `CTkFrame`, навигация — SPA через `.pack_forget()` / `.pack()`

## Шаги

### 1. Получить макет из Stitch

1. Открой Stitch-проект `SikHelper UI Redesign` через `mcp_stitch_list_projects` → `mcp_stitch_list_screens`
2. Найди экран по названию, переданному пользователем
3. Получи детали через `mcp_stitch_get_screen` — запомни layout, HEX-цвета, радиусы скругления (`corner_radius`), тексты кнопок, порядок элементов

### 2. Изучить существующий экран в приложении

1. Найди соответствующий Python-файл в папке проекта `SikHelper`
2. Прочитай его полностью, обрати внимание на:
   - Функцию `build_ui()` или аналог — сборка виджетов
   - Используемые цвета (строки вида `fg_color=`, `text_color=`, `hover_color=`)
   - Параметры сетки (`padx`, `pady`, `grid`/`pack`)
   - Размеры карточек и полей ввода (`height=`, `width=`)

### 3. Применить стиль Obsidian Mod

#### 3.1 Цвета — заменить ВСЕ старые цвета на константы палитры:

| Назначение | Старое (типичное) | Новое |
|---|---|---|
| Общий фон окна | `"#1a1a2e"` / системный | `fg_color="#0e0e0f"` |
| Фон панелей / сайдбара | любой тёмно-серый | `fg_color="#1b1b1e"`, `corner_radius=0` |
| Фон карточек / виджетов | `"#2a2a2a"` и подобные | `fg_color="#252529"`, `corner_radius=12` |
| Акцентная кнопка (главное действие) | любой синий/зелёный | `fg_color="#b4befe"`, `hover_color="#94a3f8"` |
| Текст на тёмном фоне / терминал | белый / светло-серый | `text_color="#cdd6f4"` |
| Второстепенный текст / подписи | серый | `text_color="#6c7086"` |
| Кнопка "Назад/Отмена" | любой красный / серый | `fg_color="#313244"`, `hover_color="#45475a"` |
| Разделитель секций | — | `CTkFrame(..., fg_color="#313244", height=1)` |

> **ВАЖНО:** Фон в Obsidian Mod — почти чёрный `#0e0e0f`. Тёмно-серый текст на нём НЕВИДИМ. Всегда используй `text_color="#cdd6f4"` для основного текста и `text_color="#6c7086"` для вспомогательного!

#### 3.2 Плотность — High Density стиль:

```python
CARD_HEIGHT   = 45     # высота строки карточки (узкая!)
PAD_X         = 8      # горизонтальный отступ между элементами
PAD_Y         = 4      # вертикальный отступ (плотная компоновка)
CORNER_CARD   = 12     # скругление карточек
CORNER_BTN    = 8      # скругление кнопок
FONT_MAIN     = ("JetBrains Mono", 13)
FONT_LABEL    = ("JetBrains Mono", 11)
```

**ЗАПРЕЩЕНО:** `pady > 10` и `padx > 10` — убирают ощущение плотности.

**ОБЯЗАТЕЛЬНО:** Все элементы внутри карточки (ник, срок, причина, кнопки) — строго в одну горизонтальную линию через `grid(row=0, column=N)`.

#### 3.3 Карточка — шаблон строки:

**Удалить** старый вертикальный layout карточки и заменить на:
```python
card = CTkFrame(parent, fg_color="#252529", corner_radius=12, height=CARD_HEIGHT)
card.pack(fill="x", padx=8, pady=4)
card.pack_propagate(False)  # фиксировать высоту!

CTkLabel(card, text=nickname, text_color="#cdd6f4", font=FONT_MAIN).grid(row=0, column=0, padx=8)
CTkLabel(card, text=expire,   text_color="#6c7086", font=FONT_LABEL).grid(row=0, column=1, padx=8)
CTkLabel(card, text=reason,   text_color="#6c7086", font=FONT_LABEL).grid(row=0, column=2, padx=8)
# ... кнопки в column=N справа
```

#### 3.4 Заголовок экрана:

```python
CTkLabel(
    frame,
    text="НАЗВАНИЕ ЭКРАНА",
    font=("JetBrains Mono", 15, "bold"),
    text_color="#b4befe"   # лавандовый акцент для заголовка
).pack(anchor="w", padx=12, pady=(12, 4))

# Разделитель под заголовком:
CTkFrame(frame, fg_color="#313244", height=1).pack(fill="x", padx=12, pady=(0, 8))
```

### 4. Логика переключения экранов (SPA)

Все экраны — отдельные `CTkFrame`, смонтированные в один контейнер. Навигация:

```python
def show_screen(new_frame: CTkFrame):
    for frame in all_screens:
        frame.pack_forget()                       # скрыть все
    new_frame.pack(fill="both", expand=True)      # показать нужный
```

> **Не используй** `destroy()` / пересоздание виджетов — только `pack_forget` / `pack`.

### 5. Поля ввода и текстовые области

Если на макете есть `Report Payload` или `Verdict Preview` — их высота должна быть фиксированной:

```python
CTkTextbox(
    frame,
    height=80,           # не более 120px — не "пустая дыра"!
    fg_color="#1b1b1e",
    text_color="#cdd6f4",
    corner_radius=8
).pack(fill="x", padx=8, pady=4)
```

### 6. Кнопка "Copy" — всегда в правом нижнем углу

Если на макете есть кнопка копирования:
- Размещай через `pack(side="right", anchor="se")` или `grid` в последней колонке
- Цвет: `fg_color="#b4befe"`, `hover_color="#94a3f8"`, `text_color="#0e0e0f"`
- Ширина фиксированная: `width=80`

### 7. Верификация

- Текст читается на тёмном фоне? (не сливается с `#0e0e0f`)
- Карточки плотные? (`height=45`, одна горизонтальная линия)
- `pack_propagate(False)` установлен на всех карточках с фиксированной высотой?
- Кнопка "Copy" — правый нижний угол, лавандовый цвет?
- Приложение не выглядит "растянутым"? (нет `pady > 10`)
- Переключение экранов работает через `pack_forget` / `pack`?
- Цвета соответствуют палитре Obsidian (проверь фон: `#0e0e0f`, карточки: `#252529`)?

## Ключевые файлы

| Файл | Роль |
|---|---|
| `theme.py` | Константы цветов, шрифтов, размеров |
| `components/card_row.py` | Шаблон строки-карточки (High Density) |
| `screens/dashboard.py` | Эталонный пример Obsidian Mod экрана |
| `app.py` | SPA-роутер, регистрация всех фреймов |
| `assets/icons/` | SVG/PNG иконки для кнопок |
