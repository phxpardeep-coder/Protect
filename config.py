
"""
Configuration file for the bot
"""

# Bot Configuration
BOT_NAME = "Channel Protection Bot"
BOT_VERSION = "1.0.0"

# Admin Permissions for promoted users
DEFAULT_ADMIN_PERMISSIONS = {
    'can_manage_chat': True,
    'can_delete_messages': True,
    'can_manage_video_chats': False,
    'can_restrict_members': True,
    'can_promote_members': False,  # Don't allow promoted admins to promote others
    'can_change_info': True,
    'can_invite_users': True,
    'can_pin_messages': True,
    'can_post_messages': True,
    'can_edit_messages': True
}

# Messages
WELCOME_MESSAGE = """\ud83d\udee1\ufe0f <b>I\u0274\u1d1b\u0280\u1d0f\u1d05\u1d1c\u1d04\u026a\u0274\u0262 C\u029c\u1d00\u0274\u0274\u1d07\u029f P\u0280\u1d0f\u1d1b\u1d07\u1d04\u1d1b\u026a\u1d0f\u0274 B\u1d0f\u1d1b</b>

I\ua730 A\u0274\u028f A\u1d05\u1d0d\u026a\u0274 R\u1d07\u1d0d\u1d0f\u1d20\u1d07s M\u1d07\u1d0d\u0299\u1d07\u0280s, T\u029c\u1d07\u028f W\u026a\u029f\u029f B\u1d07 A\u1d1c\u1d1b\u1d0f\u1d0d\u1d00\u1d1b\u026a\u1d04\u1d00\u029f\u029f\u028f D\u1d07\u1d0d\u1d0f\u1d1b\u1d07\u1d05 F\u0280\u1d0f\u1d0d A\u1d05\u1d0d\u026a\u0274.

\u2699\ufe0f <b>H\u1d0f\u1d21 T\u1d0f Us\u1d07:</b>
1. M\u1d00\u1d0b\u1d07 M\u1d07 A\u1d05\u1d0d\u026a\u0274 I\u0274 Y\u1d0f\u1d1c\u0280 C\u029c\u1d00\u0274\u0274\u1d07\u029f.

\u279c Us\u1d07 <code>/promote {username}</code> T\u1d0f P\u0280\u1d0f\u1d0d\u1d0f\u1d1b\u1d07 Us\u1d07\u0280 I\u0274 C\u029c\u1d00\u0274\u0274\u1d07\u029f.

K\u1d07\u1d07\u1d18 Y\u1d0f\u1d1c\u0280 \u1d04\u029c\u1d00\u0274\u0274\u1d07\u029f S\u1d00\ua730\u1d07 F\u0280\u1d0f\u1d0d R\u026a\ua731\u1d0b\u028f A\u1d05\u1d0d\u026a\u0274\ua731."""

HELP_MESSAGE = """\ud83d\udcda <b>Bot Usage Guide</b>

<b>Available Commands:</b>
\u2022 /start - Show the welcome message and main menu.
\u2022 /help - Display this usage guide.
\u2022 /promote @username or /promote username - Promote a user to admin in your channel. <i>(Use this command directly in your channel.)</i>
\u2022 /demote @username or /demote username - Demote a user from admin in your channel. <i>(Use this command directly in your channel.)</i>

<b>How the Bot Works:</b>
1. <b>Admin Rights:</b> Ensure the bot has full admin permissions in your channel (including 'Add New Admins' and 'Manage Messages').
2. <b>Admin Monitoring:</b> The bot monitors admin actions. If an admin removes a member, they will be automatically demoted.

<b>Important:</b> Commands like /promote and /demote must be used directly within the channel you wish to manage, by an existing administrator."""

# Error Messages
ERROR_NOT_ADMIN = "\u274c You need to be an admin to use this command!"
ERROR_NOT_CHANNEL = "\u26a0\ufe0f This command can only be used in channels or supergroups!"
ERROR_NO_USERNAME = "\u274c Please provide a username!\
\
Usage: <code>/promote @username</code> or <code>/promote username</code>"
ERROR_PROMOTE_FAILED = "\u274c Failed to promote user. Make sure:\
1. The bot has 'Add New Admins' permission\
2. The username is correct\
3. The user is a member of this channel"
ERROR_DEMOTE_FAILED = "\u274c Failed to demote user. Make sure:\
1. The bot has 'Add New Admins' permission\
2. The username is correct\
3. The user is an admin in this channel"

# Success Messages
SUCCESS_PROMOTED = "\u2705 <b>PROMOTED</b> {} <b>As An Admin.</b>"
SUCCESS_DEMOTED = "\u2705 <b>DEMOTED</b> {} <b>From Admin Role.</b>"

# Notification Messages
NOTIFICATION_AUTO_DEMOTE = """\u26a0\ufe0f <b>Admin Demoted</b>

<b>Reason:</b> Kicked member {}
<b>Admin ID:</b> {}
<b>In Chat:</b> {}"""
