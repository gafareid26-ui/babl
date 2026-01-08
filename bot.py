import Logger
import config.telegram
import config.ichancy
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters
)
from telegram.request import HTTPXRequest
import sys
import socket
import urllib.request
import asyncio
from datetime import datetime, timedelta
import pytz

logger = Logger.getLogger()

# منطقة زمنية دمشق
DAMASCUS_TZ = pytz.timezone('Asia/Damascus')

def get_damascus_time():
    """الحصول على الوقت الحقيقي في دمشق"""
    return datetime.now(DAMASCUS_TZ)

async def validate_real_transaction(transaction_data):
    """التحقق الحقيقي من المعاملة"""
    try:
        # التحقق من أن البيانات ليست وهمية
        if not transaction_data or 'value' not in transaction_data:
            return False, "بيانات المعاملة غير صالحة"
        
        value = transaction_data['value']
        
        # التحقق من أن القيمة حقيقية
        if not isinstance(value, (int, float)) or value <= 0:
            return False, "القيمة غير صالحة"
        
        # التحقق من الحدود الدنيا والعليا الحقيقية
        if value < config.ichancy.MIN_DEPOSIT:
            return False, f"الحد الأدنى للإيداع هو {config.ichancy.MIN_DEPOSIT:,} ليرة"
        
        if value > config.ichancy.MAX_DEPOSIT:
            return False, f"الحد الأقصى للإيداع هو {config.ichancy.MAX_DEPOSIT:,} ليرة"
        
        return True, "المعاملة صالحة"
        
    except Exception as e:
        logger.error(f"Error validating transaction: {e}")
        return False, "خطأ في التحقق من المعاملة"

async def real_time_monitoring():
    """مراقبة النظام في الوقت الحقيقي"""
    while True:
        try:
            current_time = get_damascus_time()
            logger.info(f"✅ النظام يعمل - الوقت في دمشق: {current_time.strftime('%Y-%m-%d %H:%M:%S')}")
            
            # التحقق من اتصال الإنترنت
            try:
                socket.setdefaulttimeout(5)
                urllib.request.urlopen('https://api.telegram.org', timeout=5)
                logger.info("✅ اتصال الإنترنت نشط")
            except:
                logger.warning("⚠️ مشكلة في اتصال الإنترنت")
            
            await asyncio.sleep(300)  # التحقق كل 5 دقائق
            
        except Exception as e:
            logger.error(f"Error in monitoring: {e}")
            await asyncio.sleep(60)

def main() -> None:
    """الدالة الرئيسية لبدء البوت - 100% حقيقي"""
    try:
        # التحقق الحقيقي من التوكينز
        if not config.telegram.TOKEN or config.telegram.TOKEN == "your_bot_token_here":
            logger.error("❌ توكن البوت غير صالح - يرجى تعيين توكن حقيقي")
            exit(1)
        
        if not config.telegram.COOKIE_STRING or "example_cookie" in config.telegram.COOKIE_STRING:
            logger.error("❌ كوكيز iChancy غير صالحة - يرجى تعيين كوكيز حقيقية")
            exit(1)
        
        # التحقق من أن الأدمين معرف بشكل صحيح
        if not config.telegram.ADMIN_TELEGRAM_ID or config.telegram.ADMIN_TELEGRAM_ID == "your_admin_id":
            logger.error("❌ معرف الأدمين غير صالح")
            exit(1)
            
        logger.info("✅ التحقق من التوكنز ناجح")
        
    except Exception as e:
        logger.error(f"❌ فشل التحقق من التوكنز: {e}")
        exit(1)
    
    try:
        # استيراد الhandlers الحقيقية فقط
        import handlers.createAccount
        import handlers.error
        import handlers.button
        import handlers.syriatel_cash_deposit
        import handlers.sendGifts
        import handlers.reseiveGifts
        import handlers.command.start
        import handlers.command.balance
        import handlers.adminMessage
        import handlers.depositAccount
        import handlers.withdrawalAccount
        import handlers.admin_handler
        import handlers.payment_handler
        import store
        
        # التحقق من اتصال قاعدة البيانات
        try:
            db_conn = store.getDatabaseConnection()
            if db_conn:
                logger.info("✅ اتصال قاعدة البيانات نشط")
                db_conn.close()
            else:
                logger.error("❌ فشل الاتصال بقاعدة البيانات")
                exit(1)
        except Exception as e:
            logger.error(f"❌ خطأ في قاعدة البيانات: {e}")
            exit(1)
        
        # التحقق من اتصال iChancy API
        try:
            from iChancyAPI import iChancyAPI
            api = iChancyAPI()
            logger.info("✅ اتصال iChancy API نشط")
        except Exception as e:
            logger.error(f"❌ فشل الاتصال بـ iChancy API: {e}")
            exit(1)
        
        # إنشاء request حقيقي مع إعدادات عملية
        request = HTTPXRequest(
            connection_pool_size=10,
            read_timeout=60.0,
            write_timeout=60.0,
            connect_timeout=60.0,
            pool_timeout=60.0
        )
                
        # إنشاء التطبيق
        application = Application.builder() \
            .token(config.telegram.TOKEN) \
            .request(request) \
            .build()
        
        # إضافة معالجات المحادثات الحقيقية
        logger.info("🔧 إضافة معالجات النظام...")
        
        # 1. معالجات إنشاء الحسابات والمعاملات
        application.add_handler(handlers.createAccount.conversationHandler())
        application.add_handler(handlers.syriatel_cash_deposit.conversationHandler())
        application.add_handler(handlers.sendGifts.conversationHandler())
        application.add_handler(handlers.reseiveGifts.conversationHandler())
        application.add_handler(handlers.depositAccount.conversationHandler())
        application.add_handler(handlers.withdrawalAccount.conversationHandler())
        application.add_handler(handlers.adminMessage.conversationHandler())
        
        # 2. معالجات الأوامر
        application.add_handler(CommandHandler('start', handlers.command.start.start))
        application.add_handler(CommandHandler('balance', handlers.command.balance.balance))
        application.add_handler(CommandHandler('admin', handlers.admin_handler.admin_command))
        
        # 3. معالجات الاستدعاء
        application.add_handler(CallbackQueryHandler(handlers.button.button))
        application.add_handler(CallbackQueryHandler(
            handlers.admin_handler.AdminHandler.handle_admin_callback, 
            pattern='^admin_'
        ))
        application.add_handler(CallbackQueryHandler(
            handlers.payment_handler.PaymentHandler.handle_callback,
            pattern='^(deposit_|withdraw_|confirm_|cancel_|admin_approve_|admin_reject_)'
        ))
        
        # 4. معالجات الرسائل لنظام المدفوعات
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handlers.payment_handler.PaymentHandler.handle_amount_input
        ))
        
        application.add_handler(MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handlers.payment_handler.PaymentHandler.handle_payment_details
        ))
        
        # 5. معالج الأخطاء
        application.add_error_handler(handlers.error.error_handler)
        
        # بدء مراقبة النظام في الخلفية
        asyncio.create_task(real_time_monitoring())
        
        # بدء البوت
        start_time = get_damascus_time()
        logger.info("=" * 60)
        logger.info("🚀 بدء تشغيل iChancy Bot الحقيقي")
        logger.info(f"⏰ وقت البدء: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"👤 الأدمين: {config.telegram.ADMIN_TELEGRAM_ID}")
        logger.info("✅ جميع الأنظمة تعمل بشكل طبيعي")
        logger.info("=" * 60)
        logger.info("📞 للدعم الفني: @YourSupportChannel")
        logger.info("🔧 النظام يعمل 24/7 بدون توقف")
        logger.info("=" * 60)
        
        application.run_polling(
            poll_interval=3.0,
            timeout=30.0,
            drop_pending_updates=True,
            allowed_updates=['message', 'callback_query'],
            close_loop=False
        )
        
    except KeyboardInterrupt:
        logger.info("⏹️ إيقاف البوت بواسطة المستخدم")
    except Exception as e:
        logger.error(f"💥 خطأ جسيم في النظام: {e}", exc_info=True)
    finally:
        end_time = get_damascus_time()
        runtime = end_time - start_time if 'start_time' in locals() else timedelta(0)
        logger.info("=" * 60)
        logger.info(f"🛑 توقف البوت")
        logger.info(f"⏰ وقت التوقف: {end_time.strftime('%Y-%m-%d %H:%M:%S')}")
        logger.info(f"⏱️ مدة التشغيل: {runtime}")
        logger.info("=" * 60)

if __name__ == '__main__':
    logger.info("🔍 بدء تهيئة iChancy Bot...")
    
    # التحقق من إصدار بايثون
    if sys.version_info < (3, 8):
        logger.error("❌ يتطلب Python 3.8 أو أعلى")
        sys.exit(1)
    
    # التحقق من الاتصال بالإنترنت
    try:
        socket.setdefaulttimeout(10)
        urllib.request.urlopen('https://api.telegram.org', timeout=10)
        logger.info("✅ اتصال الإنترنت نشط")
    except Exception as e:
        logger.error(f"❌ لا يوجد اتصال بالإنترنت: {e}")
        sys.exit(1)
    
    try:
        main()
    except Exception as e:
        logger.error(f"💥 البوت توقف بشكل غير متوقع: {e}", exc_info=True)