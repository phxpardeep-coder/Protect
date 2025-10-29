
"""
Telegram Channel Protection Bot
A bot to promote/demote admins and monitor their actions in channels
"""

import logging
import sqlite3
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ChatMemberHandler,
    ContextTypes,
    MessageHandler,
    filters
)
from telegram.constants import ChatMemberStatus, ParseMode
import os

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Database setup
DB_NAME = 'bot_database.db'

def init_db():
    """Initialize the database"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Table to track promoted admins
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS promoted_admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            username TEXT,
            promoted_by INTEGER NOT NULL,
            promoted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1,
            UNIQUE(chat_id, user_id)
        )
    ''')
    
    # Table to track admin actions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER NOT NULL,
            admin_id INTEGER NOT NULL,
            action_type TEXT NOT NULL,
            target_user_id INTEGER,
            action_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def add_promoted_admin(chat_id, user_id, username, promoted_by):
    """Add a promoted admin to the database"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO promoted_admins 
            (chat_id, user_id, username, promoted_by, is_active)
            VALUES (?, ?, ?, ?, 1)
        ''', (chat_id, user_id, username, promoted_by))
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Error adding promoted admin: {e}")
        return False
    finally:
        conn.close()

def remove_promoted_admin(chat_id, user_id):
    """Mark an admin as inactive"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE promoted_admins 
            SET is_active = 0 
            WHERE chat_id = ? AND user_id = ?
        ''', (chat_id, user_id))
        conn.commit()
        return True
    except Exception as e:
        logger.error(f"Error removing promoted admin: {e}")
        return False
    finally:
        conn.close()

def is_promoted_by_bot(chat_id, user_id):
    """Check if user was promoted by this bot"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT is_active FROM promoted_admins 
        WHERE chat_id = ? AND user_id = ? AND is_active = 1
    ''', (chat_id, user_id))
    result = cursor.fetchone()
    conn.close()
    return result is not None

def log_admin_action(chat_id, admin_id, action_type, target_user_id=None):
    """Log admin actions"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO admin_actions 
            (chat_id, admin_id, action_type, target_user_id)
            VALUES (?, ?, ?, ?)
        ''', (chat_id, admin_id, action_type, target_user_id))
        conn.commit()
    except Exception as e:
        logger.error(f"Error logging admin action: {e}")
    finally:
        conn.close()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send welcome message when /start is issued"""
    keyboard = [
        [
            InlineKeyboardButton("\ud83d\udcda USAGE", callback_data='usage'),
            InlineKeyboardButton("\ud83d\udc64 OWNER", url='https://t.me/YourUsername')
        ],
        [
            InlineKeyboardButton("\ud83d\udce2 CHANNEL INFO", callback_data='channel_info'),
        ],
        [
            InlineKeyboardButton("\ud83e\udd16 AUTO REACTION BOT", callback_data='auto_reaction'),
        ],
        [
            InlineKeyboardButton("\u2705 REQUEST APPROVAL BOT", callback_data='request_approval'),
        ],
        [
            InlineKeyboardButton("\ud83d\udd12 CHANNEL SECURITY BOT", callback_data='channel_security'),
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    welcome_text = (
        "\ud83d\udee1\ufe0f <b>I\u0274\u1d1b\u0280\u1d0f\u1d05\u1d1c\u1d04\u026a\u0274\u0262 C\u029c\u1d00\u0274\u0274\u1d07\u029f P\u0280\u1d0f\u1d1b\u1d07\u1d04\u1d1b\u026a\u1d0f\u0274 B\u1d0f\u1d1b</b>\
\
"
        "I\ua730 A\u0274\u028f A\u1d05\u1d0d\u026a\u0274 R\u1d07\u1d0d\u1d0f\u1d20\u1d07s M\u1d07\u1d0d\u0299\u1d07\u0280s, T\u029c\u1d07\u028f W\u026a\u029f\u029f B\u1d07 A\u1d1c\u1d1b\u1d0f\u1d0d\u1d00\u1d1b\u026a\u1d04\u1d00\u029f\u029f\u028f D\u1d07\u1d0d\u1d0f\u1d1b\u1d07\u1d05 F\u0280\u1d0f\u1d0d A\u1d05\u1d0d\u026a\u0274.\
\
"
        "\u2699\ufe0f <b>H\u1d0f\u1d21 T\u1d0f Us\u1d07:</b>\
"
        "1. M\u1d00\u1d0b\u1d07 M\u1d07 A\u1d05\u1d0d\u026a\u0274 I\u0274 Y\u1d0f\u1d1c\u0280 C\u029c\u1d00\u0274\u0274\u1d07\u029f.\
\
"
        "\u279c Us\u1d07 <code>/promote {username}</code> T\u1d0f P\u0280\u1d0f\u1d0d\u1d0f\u1d1b\u1d07 Us\u1d07\u0280 I\u0274 C\u029c\u1d00\u0274\u0274\u1d07\u029f.\
\
"
        "K\u1d07\u1d07\u1d18 Y\u1d0f\u1d1c\u0280 \u1d04\u029c\u1d00\u0274\u0274\u1d07\u029f S\u1d00\ua730\u1d07 F\u0280\u1d0f\u1d0d R\u026a\ua731\u1d0b\u028f A\u1d05\u1d0d\u026a\u0274\ua731."
    )
    
    if update.message:
        await update.message.reply_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )
    elif update.callback_query:
        await update.callback_query.message.edit_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Send help message"""
    help_text = (
        "\ud83d\udcda <b>Bot Usage Guide</b>\
\
"
        "<b>Available Commands:</b>\
"
        "\u2022 /start - Show the welcome message and main menu.\
"
        "\u2022 /help - Display this usage guide.\
"
        "\u2022 /promote @username or /promote username - Promote a user to admin in your channel. "
        "<i>(Use this command directly in your channel.)</i>\
"
        "\u2022 /demote @username or /demote username - Demote a user from admin in your channel. "
        "<i>(Use this command directly in your channel.)</i>\
\
"
        "<b>How the Bot Works:</b>\
"
        "1. <b>Admin Rights:</b> Ensure the bot has full admin permissions in your channel "
        "(including 'Add New Admins' and 'Manage Messages').\
"
        "2. <b>Admin Monitoring:</b> The bot monitors admin actions. If an admin removes a member, "
        "they will be automatically demoted.\
\
"
        "<b>Important:</b> Commands like /promote and /demote must be used directly within the channel "
        "you wish to manage, by an existing administrator."
    )
    
    await update.message.reply_text(help_text, parse_mode=ParseMode.HTML)

async def promote_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Promote a user to admin"""
    if not update.message or not update.message.chat:
        return
    
    chat = update.message.chat
    user = update.message.from_user
    
    # Check if command is used in a channel
    if chat.type not in ['channel', 'supergroup']:
        await update.message.reply_text(
            "\u26a0\ufe0f This command can only be used in channels or supergroups!"
        )
        return
    
    # Check if user has permission to promote
    try:
        member = await context.bot.get_chat_member(chat.id, user.id)
        if member.status not in [ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR]:
            await update.message.reply_text(
                "\u274c You need to be an admin to use this command!"
            )
            return
    except Exception as e:
        logger.error(f"Error checking user permissions: {e}")
        return
    
    # Parse username from command
    if len(context.args) == 0:
        await update.message.reply_text(
            "\u274c Please provide a username!\
\
"
            "Usage: <code>/promote @username</code> or <code>/promote username</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    username = context.args[0].replace('@', '')
    
    try:
        # Get user info
        try:
            target_user = await context.bot.get_chat_member(f"@{username}", user.id)
            target_user_id = target_user.user.id
        except:
            # Try to find user in chat
            await update.message.reply_text(
                f"\u26a0\ufe0f Searching for user @{username}..."
            )
            return
        
        # Promote user
        await context.bot.promote_chat_member(
            chat_id=chat.id,
            user_id=target_user_id,
            can_manage_chat=True,
            can_delete_messages=True,
            can_manage_video_chats=False,
            can_restrict_members=True,
            can_promote_members=False,
            can_change_info=True,
            can_invite_users=True,
            can_pin_messages=True,
            can_post_messages=True,
            can_edit_messages=True
        )
        
        # Add to database
        add_promoted_admin(chat.id, target_user_id, username, user.id)
        log_admin_action(chat.id, user.id, 'promote', target_user_id)
        
        await update.message.reply_text(
            f"\u2705 <b>PROMOTED</b> {target_user_id} <b>As An Admin.</b>",
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Error promoting user: {e}")
        await update.message.reply_text(
            f"\u274c Failed to promote @{username}. Make sure:\
"
            "1. The bot has 'Add New Admins' permission\
"
            "2. The username is correct\
"
            "3. The user is a member of this channel"
        )

async def demote_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Demote a user from admin"""
    if not update.message or not update.message.chat:
        return
    
    chat = update.message.chat
    user = update.message.from_user
    
    # Check if command is used in a channel
    if chat.type not in ['channel', 'supergroup']:
        await update.message.reply_text(
            "\u26a0\ufe0f This command can only be used in channels or supergroups!"
        )
        return
    
    # Check if user has permission to demote
    try:
        member = await context.bot.get_chat_member(chat.id, user.id)
        if member.status not in [ChatMemberStatus.CREATOR, ChatMemberStatus.ADMINISTRATOR]:
            await update.message.reply_text(
                "\u274c You need to be an admin to use this command!"
            )
            return
    except Exception as e:
        logger.error(f"Error checking user permissions: {e}")
        return
    
    # Parse username from command
    if len(context.args) == 0:
        await update.message.reply_text(
            "\u274c Please provide a username!\
\
"
            "Usage: <code>/demote @username</code> or <code>/demote username</code>",
            parse_mode=ParseMode.HTML
        )
        return
    
    username = context.args[0].replace('@', '')
    
    try:
        # Get user info
        try:
            target_user = await context.bot.get_chat_member(f"@{username}", user.id)
            target_user_id = target_user.user.id
        except:
            await update.message.reply_text(
                f"\u26a0\ufe0f Searching for user @{username}..."
            )
            return
        
        # Demote user
        await context.bot.promote_chat_member(
            chat_id=chat.id,
            user_id=target_user_id,
            can_manage_chat=False,
            can_delete_messages=False,
            can_manage_video_chats=False,
            can_restrict_members=False,
            can_promote_members=False,
            can_change_info=False,
            can_invite_users=False,
            can_pin_messages=False,
            can_post_messages=False,
            can_edit_messages=False
        )
        
        # Update database
        remove_promoted_admin(chat.id, target_user_id)
        log_admin_action(chat.id, user.id, 'demote', target_user_id)
        
        await update.message.reply_text(
            f"\u2705 <b>DEMOTED</b> {target_user_id} <b>From Admin Role.</b>",
            parse_mode=ParseMode.HTML
        )
        
    except Exception as e:
        logger.error(f"Error demoting user: {e}")
        await update.message.reply_text(
            f"\u274c Failed to demote @{username}. Make sure:\
"
            "1. The bot has 'Add New Admins' permission\
"
            "2. The username is correct\
"
            "3. The user is an admin in this channel"
        )

async def track_chat_member(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Track when members are removed and auto-demote the admin"""
    if not update.chat_member:
        return
    
    chat_member_update = update.chat_member
    chat_id = chat_member_update.chat.id
    
    # Check if a member was kicked/removed
    old_status = chat_member_update.old_chat_member.status
    new_status = chat_member_update.new_chat_member.status
    
    if old_status in [ChatMemberStatus.MEMBER, ChatMemberStatus.RESTRICTED] and \
       new_status in [ChatMemberStatus.LEFT, ChatMemberStatus.BANNED]:
        
        # Get who performed the action
        admin_id = chat_member_update.from_user.id
        removed_user_id = chat_member_update.new_chat_member.user.id
        
        # Check if the admin was promoted by this bot
        if is_promoted_by_bot(chat_id, admin_id):
            try:
                # Auto-demote the admin
                await context.bot.promote_chat_member(
                    chat_id=chat_id,
                    user_id=admin_id,
                    can_manage_chat=False,
                    can_delete_messages=False,
                    can_manage_video_chats=False,
                    can_restrict_members=False,
                    can_promote_members=False,
                    can_change_info=False,
                    can_invite_users=False,
                    can_pin_messages=False,
                    can_post_messages=False,
                    can_edit_messages=False
                )
                
                # Update database
                remove_promoted_admin(chat_id, admin_id)
                log_admin_action(chat_id, admin_id, 'kicked_member', removed_user_id)
                
                # Send notification in the channel
                notification_text = (
                    f"\u26a0\ufe0f <b>Admin Demoted</b>\
\
"
                    f"<b>Reason:</b> Kicked member {removed_user_id}\
"
                    f"<b>Admin ID:</b> {admin_id}\
"
                    f"<b>In Chat:</b> {chat_id}"
                )
                
                await context.bot.send_message(
                    chat_id=chat_id,
                    text=notification_text,
                    parse_mode=ParseMode.HTML
                )
                
                logger.info(f"Auto-demoted admin {admin_id} for kicking member {removed_user_id}")
                
            except Exception as e:
                logger.error(f"Error auto-demoting admin: {e}")

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    if query.data == 'usage':
        help_text = (
            "\ud83d\udcda <b>Bot Usage Guide</b>\
\
"
            "<b>Available Commands:</b>\
"
            "\u2022 /start - Show the welcome message and main menu.\
"
            "\u2022 /help - Display this usage guide.\
"
            "\u2022 /promote @username - Promote a user to admin.\
"
            "\u2022 /demote @username - Demote a user from admin.\
\
"
            "<b>How the Bot Works:</b>\
"
            "1. <b>Admin Rights:</b> Ensure the bot has full admin permissions.\
"
            "2. <b>Admin Monitoring:</b> The bot monitors admin actions.\
\
"
            "<b>Important:</b> Commands must be used directly in the channel."
        )
        
        keyboard = [[InlineKeyboardButton("\ud83d\udd19 Back", callback_data='back')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.message.edit_text(
            help_text,
            reply_markup=reply_markup,
            parse_mode=ParseMode.HTML
        )
    
    elif query.data == 'back':
        await start(update, context)
    
    elif query.data == 'channel_info':
        await query.message.edit_text(
            "\ud83d\udce2 <b>Channel Info</b>\
\
This feature is coming soon!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("\ud83d\udd19 Back", callback_data='back')]]),
            parse_mode=ParseMode.HTML
        )
    
    elif query.data in ['auto_reaction', 'request_approval', 'channel_security']:
        await query.message.edit_text(
            "\ud83e\udd16 <b>Additional Bot</b>\
\
This feature is coming soon!",
            reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("\ud83d\udd19 Back", callback_data='back')]]),
            parse_mode=ParseMode.HTML
        )

def main():
    """Start the bot"""
    # Initialize database
    init_db()
    
    # Get bot token from environment variable
    TOKEN = os.getenv('BOT_TOKEN')
    if not TOKEN:
        print("Error: BOT_TOKEN environment variable not set!")
        print("Please set your bot token: export BOT_TOKEN='your_bot_token_here'")
        return
    
    # Create application
    application = Application.builder().token(TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("promote", promote_command))
    application.add_handler(CommandHandler("demote", demote_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(ChatMemberHandler(track_chat_member, ChatMemberHandler.CHAT_MEMBER))
    
    # Start the bot
    print("Bot is starting...")
    print("Press Ctrl+C to stop the bot")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
