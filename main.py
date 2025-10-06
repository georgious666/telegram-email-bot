"""
Telegram Email Collection Bot
Main application file with handlers and bot logic
"""

import logging
from datetime import datetime
from io import BytesIO
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ForceReply
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes
)

from config import config
from db import db
from utils import (
    validate_email,
    generate_csv_from_data,
    sanitize_for_logging,
    format_timestamp
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# User states for conversation
WAITING_FOR_EMAIL = 'waiting_for_email'


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle /start command
    Display welcome message and email input button
    """
    logger.info(f"Start command from user {update.effective_user.id}")
    logger.debug(f"User info: @{update.effective_user.username}")
    
    try:
        # Create inline keyboard with email button
        keyboard = [
            [InlineKeyboardButton("📧 Ввести Email", callback_data='enter_email')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        # Send welcome message
        await update.message.reply_text(
            config.WELCOME_MESSAGE,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
        
        logger.debug(f"Welcome message sent to user {update.effective_user.id}")
        
    except Exception as e:
        logger.error(f"Error in start_command: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Произошла ошибка. Пожалуйста, попробуйте снова."
        )


async def enter_email_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle 'enter_email' callback query
    Display consent message and prompt for email
    """
    query = update.callback_query
    user_id = query.from_user.id
    
    logger.info(f"Enter email callback from user {user_id}")
    
    try:
        # Answer callback query
        await query.answer()
        
        logger.debug(f"Checking rate limit for user {user_id}")
        
        # Check rate limit
        rate_limited = await db.check_rate_limit(user_id)
        
        if rate_limited:
            logger.warning(f"Rate limit exceeded for user {user_id}")
            await query.message.reply_text(
                config.RATE_LIMIT_MESSAGE.format(hours=config.RATE_LIMIT_HOURS)
            )
            return
        
        logger.debug(f"Rate limit OK for user {user_id}")
        
        # Set user state
        context.user_data['state'] = WAITING_FOR_EMAIL
        
        # Send consent message with force reply
        consent_msg = config.CONSENT_MESSAGE.format(
            policy_url=config.PRIVACY_POLICY_URL
        )
        
        await query.message.reply_text(
            consent_msg,
            parse_mode='Markdown',
            reply_markup=ForceReply(selective=True)
        )
        
        logger.debug(f"Consent message sent to user {user_id}, waiting for email")
        
    except Exception as e:
        logger.error(f"Error in enter_email_callback: {e}", exc_info=True)
        await query.message.reply_text(
            "❌ Произошла ошибка. Пожалуйста, попробуйте /start снова."
        )


async def handle_email_input(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle email input from user
    Validate, save, and send confirmation
    """
    user_id = update.effective_user.id
    user_message = update.message.text
    
    logger.info(f"Email input received from user {user_id}")
    logger.debug(f"Message text (sanitized): {sanitize_for_logging(user_message)}")
    
    try:
        # Check if user is in email input state
        user_state = context.user_data.get('state')
        
        if user_state != WAITING_FOR_EMAIL:
            logger.debug(f"User {user_id} not in WAITING_FOR_EMAIL state, ignoring")
            return
        
        logger.debug(f"Validating email for user {user_id}")
        
        # Validate email
        if not validate_email(user_message):
            logger.warning(f"Invalid email format from user {user_id}")
            await update.message.reply_text(
                config.INVALID_EMAIL_MESSAGE,
                reply_markup=ForceReply(selective=True)
            )
            return
        
        logger.info(f"Valid email received from user {user_id}")
        
        # Check rate limit again (double-check)
        rate_limited = await db.check_rate_limit(user_id)
        
        if rate_limited:
            logger.warning(f"Rate limit exceeded for user {user_id} during save")
            await update.message.reply_text(
                config.RATE_LIMIT_MESSAGE.format(hours=config.RATE_LIMIT_HOURS)
            )
            # Clear state
            context.user_data['state'] = None
            return
        
        logger.debug(f"Saving email to database for user {user_id}")
        
        # Save to database
        timestamp = format_timestamp()
        success = await db.save_email(user_id, user_message, timestamp)
        
        if not success:
            logger.error(f"Failed to save email for user {user_id}")
            await update.message.reply_text(
                "❌ Не удалось сохранить email. Возможно, он уже зарегистрирован."
            )
            # Clear state
            context.user_data['state'] = None
            return
        
        logger.info(f"Email saved successfully for user {user_id}")
        
        # Clear user state
        context.user_data['state'] = None
        
        # Send success message
        await update.message.reply_text(config.SUCCESS_MESSAGE)
        
        logger.debug(f"Success message sent to user {user_id}")
        
        # Send notification to admin
        if config.ADMIN_ID:
            try:
                logger.debug(f"Sending notification to admin {config.ADMIN_ID}")
                await notify_admin_new_email(context, user_id)
            except Exception as e:
                logger.error(f"Failed to notify admin: {e}")
        
        logger.info(f"Email collection completed for user {user_id}")
        
    except Exception as e:
        logger.error(f"Error in handle_email_input: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Произошла ошибка при сохранении. Пожалуйста, попробуйте снова."
        )
        # Clear state
        context.user_data['state'] = None


async def notify_admin_new_email(context: ContextTypes.DEFAULT_TYPE, user_id: int):
    """
    Send notification to admin about new email submission
    
    Args:
        context: Bot context
        user_id: User ID who submitted email
    """
    logger.debug(f"Preparing admin notification for new email from user {user_id}")
    
    try:
        # Get total count
        total_count = await db.get_email_count()
        
        logger.debug(f"Total email count: {total_count}")
        
        # Create notification message (no email details for privacy)
        notification = f"""
📧 Новый email добавлен!

👤 User ID: {user_id}
📊 Всего emails: {total_count}
🕐 Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        # Send to admin
        await context.bot.send_message(
            chat_id=config.ADMIN_ID,
            text=notification
        )
        
        logger.info(f"Admin notification sent successfully")
        
    except Exception as e:
        logger.error(f"Error sending admin notification: {e}")
        raise


async def export_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle /export command (admin only)
    Export all emails to CSV
    """
    user_id = update.effective_user.id
    
    logger.info(f"Export command from user {user_id}")
    
    try:
        # Check if user is admin
        if config.ADMIN_ID is None or user_id != config.ADMIN_ID:
            logger.warning(f"Unauthorized export attempt by user {user_id}")
            await update.message.reply_text(config.ADMIN_NOT_AUTHORIZED)
            return
        
        logger.info(f"Admin {user_id} authorized, starting export")
        
        # Send "working" message
        working_msg = await update.message.reply_text(
            "⏳ Генерирую CSV-файл..."
        )
        
        logger.debug("Fetching all emails from database")
        
        # Get all emails
        emails = await db.get_all_emails()
        
        logger.info(f"Fetched {len(emails)} emails for export")
        
        if not emails:
            logger.warning("No emails found for export")
            await working_msg.edit_text("❌ Нет emails для экспорта.")
            return
        
        logger.debug("Generating CSV file")
        
        # Generate CSV
        csv_data = generate_csv_from_data(emails, include_raw_emails=True)
        
        # Convert to BytesIO for sending
        csv_bytes = BytesIO(csv_data.getvalue().encode('utf-8'))
        csv_bytes.name = f'emails_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        
        logger.debug(f"CSV generated: {csv_bytes.name}")
        
        # Send document
        await update.message.reply_document(
            document=csv_bytes,
            filename=csv_bytes.name,
            caption=f"📊 Экспорт emails\n\n📧 Всего записей: {len(emails)}"
        )
        
        logger.info(f"CSV exported successfully to admin {user_id}")
        
        # Delete working message
        await working_msg.delete()
        
    except Exception as e:
        logger.error(f"Error in export_command: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Ошибка при экспорте. Проверьте логи."
        )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle /stats command (admin only)
    Show statistics
    """
    user_id = update.effective_user.id
    
    logger.info(f"Stats command from user {user_id}")
    
    try:
        # Check if user is admin
        if config.ADMIN_ID is None or user_id != config.ADMIN_ID:
            logger.warning(f"Unauthorized stats attempt by user {user_id}")
            await update.message.reply_text(config.ADMIN_NOT_AUTHORIZED)
            return
        
        logger.debug("Fetching statistics")
        
        # Get email count
        total_count = await db.get_email_count()
        
        # Create stats message
        stats_msg = f"""
📊 Статистика бота

📧 Всего emails: {total_count}
🗄️ База данных: {'Google Sheets + SQLite' if db.sheets_available else 'SQLite'}
⏱️ Rate limit: 1 email / {config.RATE_LIMIT_HOURS}h
🕐 Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        
        await update.message.reply_text(stats_msg)
        
        logger.info(f"Stats sent to admin {user_id}")
        
    except Exception as e:
        logger.error(f"Error in stats_command: {e}", exc_info=True)
        await update.message.reply_text(
            "❌ Ошибка при получении статистики."
        )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle /help command
    Show help information
    """
    logger.info(f"Help command from user {update.effective_user.id}")
    
    help_text = """
ℹ️ Помощь по боту

Этот бот собирает email-адреса для подписки на рассылку.

📝 Доступные команды:
/start - Начать работу с ботом
/help - Показать эту справку

🔐 Конфиденциальность:
Ваш email будет использован только для отправки информационных материалов.
Мы не передаём данные третьим лицам.

Политика конфиденциальности: {policy_url}
"""
    
    try:
        await update.message.reply_text(
            help_text.format(policy_url=config.PRIVACY_POLICY_URL),
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"Error in help_command: {e}", exc_info=True)


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """
    Handle errors in the bot
    """
    logger.error(f"Exception while handling an update: {context.error}", exc_info=context.error)
    
    # Try to notify admin about critical errors
    try:
        if config.ADMIN_ID and isinstance(update, Update):
            error_msg = f"""
⚠️ Ошибка в боте!

Error: {str(context.error)[:200]}
Update: {str(update)[:200]}
"""
            await context.bot.send_message(
                chat_id=config.ADMIN_ID,
                text=error_msg
            )
    except Exception as e:
        logger.error(f"Failed to send error notification to admin: {e}")


def main():
    """Main function to start the bot"""
    logger.info("=" * 60)
    logger.info("Starting Telegram Email Collection Bot")
    logger.info("=" * 60)
    
    # Validate configuration
    if not config.BOT_TOKEN:
        logger.error("BOT_TOKEN is not set! Cannot start bot.")
        return
    
    logger.info(f"Bot token: {config.BOT_TOKEN[:10]}...")
    logger.info(f"Admin ID: {config.ADMIN_ID}")
    logger.info(f"Sheets enabled: {config.SHEETS_ENABLED}")
    logger.info(f"Database: {db.sheets_available and 'Sheets+SQLite' or 'SQLite only'}")
    
    try:
        # Create application
        logger.debug("Creating Application instance")
        application = Application.builder().token(config.BOT_TOKEN).build()
        
        # Add handlers
        logger.debug("Registering command handlers")
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("export", export_command))
        application.add_handler(CommandHandler("stats", stats_command))
        
        logger.debug("Registering callback query handlers")
        application.add_handler(
            CallbackQueryHandler(enter_email_callback, pattern='^enter_email$')
        )
        
        logger.debug("Registering message handlers")
        application.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                handle_email_input
            )
        )
        
        # Add error handler
        logger.debug("Registering error handler")
        application.add_error_handler(error_handler)
        
        logger.info("All handlers registered successfully")
        logger.info("=" * 60)
        logger.info("Bot is ready! Starting polling...")
        logger.info("=" * 60)
        
        # Start the bot
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        logger.error(f"Fatal error starting bot: {e}", exc_info=True)
        raise


if __name__ == '__main__':
    main()
