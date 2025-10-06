"""
Скрипт для создания поста в канале с кнопкой подписки
"""

import asyncio
import sys
from telegram import Bot, InlineKeyboardButton, InlineKeyboardMarkup
from config import config

async def create_subscription_post(
    channel_id: str,
    bot_username: str,
    custom_message: str = None
):
    """
    Создать пост в канале с кнопкой подписки
    
    Args:
        channel_id: ID канала (например: @your_channel или -100123456789)
        bot_username: Username вашего бота (без @)
        custom_message: Кастомное сообщение (опционально)
    """
    
    print(f"📢 Создание поста в канале {channel_id}...")
    
    # Проверка токена
    if not config.BOT_TOKEN:
        print("❌ Ошибка: BOT_TOKEN не найден в .env")
        return False
    
    try:
        bot = Bot(token=config.BOT_TOKEN)
        
        # Проверяем, что бот может отправлять в канал
        print("🔍 Проверка прав бота в канале...")
        chat = await bot.get_chat(channel_id)
        print(f"✅ Канал найден: {chat.title}")
        
        # Создаём кнопку, которая открывает бота
        keyboard = [
            [InlineKeyboardButton(
                "📧 Подписаться на рассылку",
                url=f"https://t.me/{bot_username}?start=subscribe"
            )]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Текст поста (используем кастомный или дефолтный)
        if custom_message:
            message = custom_message
        else:
            message = """
🎉 **Подпишитесь на нашу email-рассылку!**

Получайте эксклюзивные новости, обновления и специальные предложения прямо на ваш email.

✅ Без спама
✅ Только важная информация  
✅ Отписка в любой момент

👇 Нажмите кнопку ниже, чтобы подписаться
"""
        
        print("📝 Отправка поста...")
        
        # Отправляем пост
        message_result = await bot.send_message(
            chat_id=channel_id,
            text=message,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        
        print(f"✅ Пост успешно создан!")
        print(f"🔗 Message ID: {message_result.message_id}")
        print(f"🔗 Ссылка: https://t.me/{chat.username}/{message_result.message_id}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при создании поста: {e}")
        print("\n💡 Проверьте:")
        print("   1. Бот добавлен в канал как администратор")
        print("   2. У бота есть права 'Post Messages'")
        print("   3. Channel ID правильный (формат: @channel или -100...)")
        return False


async def create_multiple_variants(channel_id: str, bot_username: str):
    """Создать несколько вариантов постов для A/B тестирования"""
    
    variants = [
        {
            "name": "Минималистичный",
            "text": """
📧 **Хотите получать наши обновления на email?**

Нажмите кнопку ниже 👇
"""
        },
        {
            "name": "С преимуществами",
            "text": """
🎉 **Подпишитесь на email-рассылку!**

✅ Эксклюзивный контент
✅ Ранний доступ к новостям  
✅ Специальные предложения

👇 Нажмите, чтобы подписаться
"""
        },
        {
            "name": "С призывом к действию",
            "text": """
🔥 **СПЕЦИАЛЬНОЕ ПРЕДЛОЖЕНИЕ!**

Подпишитесь на рассылку и получите:
• Бонус при регистрации
• Доступ к закрытым материалам
• Персональные рекомендации

⏰ Предложение ограничено!

👇 Подписаться сейчас
"""
        }
    ]
    
    print("📊 Создание нескольких вариантов постов...\n")
    
    for i, variant in enumerate(variants, 1):
        print(f"\n{'='*60}")
        print(f"Вариант {i}: {variant['name']}")
        print(f"{'='*60}")
        
        response = input(f"Создать этот вариант? (y/n): ")
        
        if response.lower() == 'y':
            await create_subscription_post(
                channel_id=channel_id,
                bot_username=bot_username,
                custom_message=variant['text']
            )
            print("Готово!")
        else:
            print("Пропущено.")
        
        print()


async def main():
    """Главная функция"""
    print("=" * 60)
    print("  📢 Создание поста в канале")
    print("=" * 60)
    print()
    
    # Получаем данные от пользователя
    print("📝 Введите данные:")
    print()
    
    # Channel ID
    channel_id = input("1. Channel ID (например: @your_channel или -100123456789): ").strip()
    if not channel_id:
        print("❌ Channel ID обязателен!")
        return
    
    # Bot username
    bot_username = input("2. Bot username (без @, например: my_email_bot): ").strip()
    if not bot_username:
        print("❌ Bot username обязателен!")
        return
    
    print()
    print("Выберите вариант:")
    print("1. Создать один пост (дефолтный текст)")
    print("2. Создать пост с кастомным текстом")
    print("3. Создать несколько вариантов (A/B тестирование)")
    print()
    
    choice = input("Ваш выбор (1/2/3): ").strip()
    
    print()
    
    if choice == "1":
        await create_subscription_post(channel_id, bot_username)
    
    elif choice == "2":
        print("Введите текст поста (Markdown поддерживается):")
        print("(Для завершения ввода нажмите Enter дважды)")
        print()
        
        lines = []
        while True:
            line = input()
            if line == "" and lines and lines[-1] == "":
                break
            lines.append(line)
        
        custom_text = "\n".join(lines[:-1])  # Убираем последнюю пустую строку
        
        if custom_text:
            await create_subscription_post(channel_id, bot_username, custom_text)
        else:
            print("❌ Текст не может быть пустым!")
    
    elif choice == "3":
        await create_multiple_variants(channel_id, bot_username)
    
    else:
        print("❌ Неверный выбор!")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n❌ Прервано пользователем")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")
        sys.exit(1)
