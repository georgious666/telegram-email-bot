"""
Скрипт для включения режима работы в группах с privacy protection
Добавляет автоудаление сообщений с email в группах
"""

import os
import shutil
from datetime import datetime


def backup_file(filepath):
    """Создать backup файла"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_path = f"{filepath}.backup_{timestamp}"
    shutil.copy2(filepath, backup_path)
    print(f"✅ Backup создан: {backup_path}")
    return backup_path


def enable_group_privacy_mode():
    """
    Модифицировать main.py для работы в группах с автоудалением
    """
    
    print("=" * 60)
    print("  🔧 Включение режима работы в группах")
    print("=" * 60)
    print()
    
    main_py_path = "main.py"
    
    # Проверка существования файла
    if not os.path.exists(main_py_path):
        print(f"❌ Файл {main_py_path} не найден!")
        return False
    
    # Создаём backup
    print("📦 Создание backup...")
    backup_file(main_py_path)
    
    # Читаем существующий код
    with open(main_py_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Проверяем, не включён ли уже group mode
    if "# GROUP MODE ENABLED" in content:
        print("⚠️  Group mode уже включён!")
        return True
    
    # Добавляем импорт asyncio если его нет
    if "import asyncio" not in content:
        content = content.replace(
            "from datetime import datetime",
            "from datetime import datetime\nimport asyncio"
        )
    
    # Находим функцию handle_email_input и модифицируем её
    old_success_section = """        # Send success message
        await update.message.reply_text(config.SUCCESS_MESSAGE)"""
    
    new_success_section = """        # Send success message
        # GROUP MODE ENABLED: Privacy protection
        is_private = update.effective_chat.type == "private"
        
        if not is_private:
            # В группе - удаляем сообщение с email для privacy
            try:
                await update.message.delete()
                logger.info(f"Email message deleted from group for privacy (user {user_id})")
                
                # Отправляем эфемерное подтверждение
                confirmation = await update.message.reply_text(
                    "✅ Email сохранён! (это сообщение исчезнет через 5 секунд)",
                )
                
                # Удаляем подтверждение через 5 секунд
                await asyncio.sleep(5)
                await confirmation.delete()
                logger.debug("Confirmation message deleted from group")
            except Exception as e:
                logger.error(f"Failed to delete messages in group: {e}")
                # Fallback: обычное подтверждение
                await update.message.reply_text(config.SUCCESS_MESSAGE)
        else:
            # В приватном чате - обычное подтверждение
            await update.message.reply_text(config.SUCCESS_MESSAGE)"""
    
    if old_success_section in content:
        content = content.replace(old_success_section, new_success_section)
        print("✅ Group mode функционал добавлен")
    else:
        print("⚠️  Не удалось найти секцию для модификации")
        print("    Возможно, код был изменён")
        return False
    
    # Сохраняем модифицированный файл
    with open(main_py_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print("✅ main.py обновлён")
    print()
    print("=" * 60)
    print("  📋 Следующие шаги:")
    print("=" * 60)
    print()
    print("1. Откройте @BotFather")
    print("2. Отправьте /mybots")
    print("3. Выберите вашего бота")
    print("4. Bot Settings → Group Privacy → Turn OFF")
    print("   (чтобы бот мог видеть и удалять сообщения)")
    print()
    print("5. Добавьте бота в группу")
    print("6. Дайте боту права администратора с правом 'Delete Messages'")
    print()
    print("7. Перезапустите бота:")
    print("   ./run.sh")
    print()
    print("✅ Готово! Теперь бот будет автоматически удалять emails в группах")
    print()
    
    return True


def create_instructions_file():
    """Создать файл с инструкциями"""
    
    instructions = """# 📋 Инструкция по работе бота в группах

## ✅ Что было сделано:

Бот теперь поддерживает работу в группах с **автоматической защитой privacy**:

- ✅ Сообщения с email автоматически удаляются
- ✅ Показывается временное подтверждение (5 секунд)
- ✅ В приватных чатах работает как раньше

## 🔧 Настройка в BotFather:

1. Откройте [@BotFather](https://t.me/botfather)
2. Отправьте `/mybots`
3. Выберите вашего бота
4. **Bot Settings** → **Group Privacy** → **Turn OFF**

⚠️ **Важно:** Group Privacy должен быть OFF, иначе бот не сможет видеть и удалять сообщения!

## 👥 Добавление бота в группу:

### Шаг 1: Добавьте бота
1. Откройте группу
2. Добавить участников → Найдите бота
3. Добавьте

### Шаг 2: Дайте права администратора
1. Настройки группы → Administrators
2. Добавить администратора → Выберите бота
3. **Обязательные права:**
   - ✅ Delete Messages (удалять сообщения)
4. Остальные права можно отключить

## 🧪 Тестирование:

1. В группе отправьте `/start`
2. Нажмите "Ввести Email"
3. Отправьте email
4. **Результат:**
   - ✅ Email сохранён в БД
   - ✅ Ваше сообщение с email удалено
   - ✅ Показано подтверждение на 5 секунд
   - ✅ Подтверждение удалено

## 🔒 Privacy Protection:

| Где | Email виден | Действие |
|-----|-------------|----------|
| **Приватный чат** | Только боту | Обычное подтверждение |
| **Группа** | Никому (удаляется) | Временное подтверждение |

## 🎯 Рекомендации:

### ✅ Лучший вариант: Кнопка в канале
Вместо работы в группе, рекомендуем использовать кнопку в канале, которая открывает приватный чат:

```python
# Используйте post_to_channel.py
python post_to_channel.py
```

Это **самый privacy-friendly** способ!

### ⚠️ Работа в группе
Используйте только если:
- Нужна публичная активность
- Участники понимают, что их взаимодействие видно
- Вы дали боту права на удаление сообщений

## 🐛 Troubleshooting:

**Бот не удаляет сообщения:**
- Проверьте Group Privacy (должен быть OFF)
- Проверьте права администратора (Delete Messages)
- Проверьте логи бота

**Сообщения удаляются, но подтверждение не показывается:**
- Это нормально, если у бота нет прав на отправку
- Дайте боту права "Send Messages"

## 📞 Поддержка:

Если возникли проблемы, проверьте логи:
```bash
# В терминале где запущен бот увидите:
# "Email message deleted from group for privacy"
```
"""
    
    with open("GROUP_MODE_INSTRUCTIONS.md", 'w', encoding='utf-8') as f:
        f.write(instructions)
    
    print("📄 Создан файл GROUP_MODE_INSTRUCTIONS.md с инструкциями")


if __name__ == '__main__':
    print()
    result = enable_group_privacy_mode()
    
    if result:
        print()
        create_instructions_file()
        print()
        print("🎉 Готово! Проверьте GROUP_MODE_INSTRUCTIONS.md для деталей")
    else:
        print()
        print("❌ Не удалось включить group mode")
        print("   Проверьте backup файлы и попробуйте вручную")
