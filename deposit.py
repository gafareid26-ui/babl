import Logger
import store
from iChancyAPI import iChancyAPI
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import handlers.payment_handler
logger = Logger.getLogger()

async def handle_deposit(query, user_id) -> None:
    logger.info(f"User Click on Deposit Option")
    await query.answer()
    # استخدم PaymentHandler مباشرة
    await handlers.payment_handler.PaymentHandler.show_payment_methods(query, None, 'deposit')

def getKeyboard():
    keyboard = [
        [
            InlineKeyboardButton("Syriatel Cash 🟢", callback_data='syriatel_cash_deposit'),
            InlineKeyboardButton("Bemo", callback_data='bemo_deposit'),
        ],
        [
            InlineKeyboardButton("Payeer", callback_data='payeer_deposit'),
        ],
        [
            InlineKeyboardButton("عملات ومحافظ رقمية (USDT)", callback_data='crypto_deposit')
        ],
        [
            InlineKeyboardButton("Sham Cash Auto ⚡️ (USD, SYP)", callback_data='sham_cash_auto_deposit')
        ],
        [InlineKeyboardButton("القائمة الرئيسية", callback_data='back_to_menu')],
    ]
    return keyboard

def getReplyMarkup():
    keyboard = getKeyboard()
    reply_markup = InlineKeyboardMarkup(keyboard)
    return reply_markup

def getUserInfoText():
    user_info = 'اختر احد الطرق'
    return user_info

async def handle_deposit(query, user_id) -> None:
    logger.info(f"User Click on Deposit Option")
    await query.answer()
    
    # استيراد PaymentHandler
    from handlers.payment_handler import PaymentHandler
    
    # الحل الصحيح: استخدام query مباشرة
    try:
        # إرسال رسالة للاختيار بين الطرق المباشرة والحقيقية
        await query.edit_message_text(
            text="💳 **طرق شحن الرصيد**\n\n"
                 "اختر طريقة الشحن المناسبة لك:",
            reply_markup=getReplyMarkup(),
            parse_mode='Markdown'
        )
    except Exception as e:
        logger.error(f"Error in handle_deposit: {e}")
        # محاولة بديلة في حالة الخطأ
        try:
            await query.message.reply_text(
                text="💳 **طرق شحن الرصيد**\n\n"
                     "اختر طريقة الشحن المناسبة لك:",
                reply_markup=getReplyMarkup(),
                parse_mode='Markdown'
            )
        except Exception as e2:
            logger.error(f"Second error in handle_deposit: {e2}")
            await query.message.reply_text("⚠️ حدث خطأ في عرض طرق الشحن. يرجى المحاولة لاحقاً.")