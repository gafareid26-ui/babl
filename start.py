# start.py
from telegram import Update
from telegram.ext import ContextTypes
import store
import helpers
import handlers.referral_system


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id, username = await helpers.getInfo(update, context)
    
    # معالجة الإحالة إذا كانت موجودة
    await handlers.referral_system.ReferralSystem.handle_referral_start(update, context)
    
    await update.message.reply_text(
        helpers.getTextWelcome(username), 
        reply_markup=helpers.getReplyMarkup(user_id), 
        parse_mode='Markdown'
    )
