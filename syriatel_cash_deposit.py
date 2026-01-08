from iChancyAPI import iChancyAPI
import asyncio
import Logger, store
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update, ReplyKeyboardRemove
from telegram.ext import (
    ContextTypes,
    ConversationHandler,
    CallbackContext,
    MessageHandler,
    filters,
    CommandHandler,
    CallbackQueryHandler,
)
from services.transaction_notification_service import transaction_notification_service

logger = Logger.getLogger()

transfer_num, value = range(2)

async def button_handler(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    await query.answer()

    if query.data == 'syriatel_cash_deposit':
        await query.edit_message_text(
            text=(
                "ارسل الى احد الارقام التالية بطريقة التحويل اليدوي\n"
                "83935571\n"
                "00229271\n\n"
                "اقل قيمة للشحن هي 25,000\n"
                "وأي قيمة أقل من 25,000 لا يمكن شحنها او استرجاعها\n"
                "ثم ادخل رقم عملية التحويل  👇\n"
            )
        )
        return transfer_num

    return ConversationHandler.END

async def get_transfer_num(update: Update, context: CallbackContext) -> int:
    user = update.message.from_user
    telegram_user_id = str(update.effective_user.id)
    transfer_num = update.message.text
    context.user_data['transfer_num'] = transfer_num
    logger.info("User %s entered transfer number: %s", user.first_name, transfer_num)
    await update.message.reply_text(
        f"ادخل المبلغ الذي ارسلته بالليرة السورية"
    )
    return value

async def get_value(update: Update, context: CallbackContext) -> int:
    user = update.message.from_user
    value = update.message.text
    context.user_data['value'] = value
    logger.info("User %s set value: %s", user.first_name, value)
    asyncio.create_task(handle_create_transaction(update, context=context))
    return ConversationHandler.END

async def cancel(update: Update, context: CallbackContext) -> int:
    await update.message.reply_text(
        'تم إلغاء عملية الشحن.',
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

def conversationHandler():
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern='^syriatel_cash_deposit$')],
        states={
            transfer_num: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_transfer_num)],
            value: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_value)],
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    return conv_handler

def getConfirmMarkup():
    keyboard = [
        [InlineKeyboardButton("تأكيد", callback_data='confirm_syriatel_cash_deposit')],
    ]
    return InlineKeyboardMarkup(keyboard)

async def confirm_deposit(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    query = update.callback_query
    await query.answer()
    
    syriatelCashTransactionId = context.user_data.get('syriatelCashTransactionId')
    
    if syriatelCashTransactionId:
        await transaction_notification_service.notify_admin_new_transaction(syriatelCashTransactionId, 'syriatel')

    current_text = query.message.text
    success_text = current_text + "\n✅ تم إرسال طلبك للمراجعة. سيتم إشعارك عند الموافقة أو الرفض."
    
    await query.edit_message_text(
        text=success_text,
        reply_markup=None,
        parse_mode='Markdown'
    )
    
    return ConversationHandler.END

async def handle_create_transaction(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle account creation"""
    try:
        telegram_user_id = str(update.effective_user.id)
        transfer_num = context.user_data.get('transfer_num')
        value = context.user_data.get('value')
        api = iChancyAPI()
        
        # فقط سجل نجاح التهيئة
        logger.info("API initialized successfully")

        syriatelCashTransactionId = store.insertTransaction(
            telegram_id = telegram_user_id,
            value=int(value),
            action_type='deposit',
            provider_type='syriatel',
            transfer_num=transfer_num
        )

        context.user_data['syriatelCashTransactionId'] = syriatelCashTransactionId

        success_text = (
            "طلب شحن\n"
            "Syriatel Cash 🟢\n"
            "رقم العملية او العنوان: " + str(transfer_num) + "\n\n"
            "المبلغ بالليرة:  " + str(value) + "\n"
            "قيمة الطلب: " + str(value) + "\n"
            "رقم الطلب: #" + str(syriatelCashTransactionId) + "\n\n"
        )
        
        await update.message.reply_text(success_text, reply_markup=getConfirmMarkup(), parse_mode='Markdown')

        # معالجة أرباح الإحالة إذا كانت متوفرة
        try:
            import handlers.referral_system
            transaction_successful = True  # نفترض نجاح المعاملة
            
            if transaction_successful and int(value) >= 25000:  # الحد الأدنى للإحالة
                await handlers.referral_system.ReferralSystem.process_referral_earnings(
                    update, context, int(value), telegram_user_id
                )
        except ImportError:
            logger.warning("Referral system not available")
        except Exception as e:
            logger.error(f"Error processing referral earnings: {e}")

    except Exception as e:
        logger.error(f"Error in handle_create_transaction: {e}")
        await update.message.reply_text("❌ حدث خطأ أثناء إنشاء الطلب. يرجى المحاولة مرة أخرى.")
    
    finally:
        # تنظيف البيانات المؤقتة
        context.user_data.pop('transfer_num', None)
        context.user_data.pop('value', None)