import handlers.checkStatus, handlers.ichancy 
import handlers.backToMenu, handlers.help, handlers.withdrawal, handlers.deposit, handlers.conditions, handlers.problemInBot, handlers.problemInWebsite
import handlers.contactUs
import handlers.guidesHandlers.guides, handlers.guidesHandlers.guidesWhatIchancy
import handlers.guidesHandlers.guidesHowToCreateNewAccount
import handlers.guidesHandlers.guidesHowDepositTelegramAccount
import handlers.guidesHandlers.guidesHowWithdrawTelegramAccount
import handlers.guidesHandlers.guidesHowDepositIchancyAccount
import handlers.guidesHandlers.guidesHowWithdrawIchancyAccount
import handlers.syriatel_cash_deposit
import handlers.transactions
import handlers.admin_handler
import handlers.referral_handler
import handlers.payment_handler
import handlers.referral_system
import handlers.gaming_handler
import handlers.support_system
import handlers.analytics_handler
import handlers.backup_system
import handlers.maintenance_scheduler
import handlers.monitoring_system
import handlers.notification_system
import handlers.log 
from telegram import Update
from telegram.ext import ContextTypes

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle inline keyboard button presses"""
    query = update.callback_query
    await query.answer() 
    user_id = str(update.effective_user.id)
    username = update.effective_user.username or "مستخدم"
    data = query.data
    
    # معالجة الأدلة
    if 'guide' in data:
        await guidesButton(update, context, query)
    
    # نظام الإحالة
    elif data == 'referral' or data.startswith('referral_'):
        await handlers.referral_handler.ReferralHandler.handle_referral_callback(update, context)
    
    # نظام المدفوعات (الإيداع والسحب)
    elif data in ['deposit', 'withdrawal']:
        transaction_type = 'deposit' if data == 'deposit' else 'withdraw'
        await handlers.payment_handler.PaymentHandler.show_payment_methods(update, context, transaction_type)
    
    # استدعاءات المدفوعات
    elif data.startswith('deposit_') or data.startswith('withdraw_') or \
         data.startswith('confirm_') or data.startswith('cancel_') or \
         data.startswith('admin_approve_') or data.startswith('admin_reject_'):
        
        await handlers.payment_handler.PaymentHandler.handle_callback(update, context)
    
    # نظام الألعاب
    elif data in ['jackpot', 'casino_games', 'sports_betting', 'betting_history', 
                  'promotions', 'vip_program', 'live_support', 'open_ichancy'] or \
         data.startswith(('jackpot_', 'casino_', 'sports_', 'vip_', 'gaming_')):
        
        await handlers.gaming_handler.GamingHandler.handle_gaming_menu_callback(update, context)
    
    # نظام السجلات
    elif data == 'log' or data.startswith('log_'):
        await handlers.log.LogHandler.handle_log_callback(update, context)
    
    # نظام الدعم
    elif data in ['support_info', 'faq', 'message_admin', 'contact']:
        await handlers.support_system.SupportSystem.handle_support_callback(update, context, data)
    
    # نظام التحليلات
    elif data.startswith('analytics_'):
        await handlers.analytics_handler.AnalyticsHandler.handle_analytics_callback(update, context)
    
    # الأوامر الأساسية
    elif data == 'check_status':
        await handlers.checkStatus.handle_check_status(query, user_id)
    
    elif data == 'help':
        await handlers.help.handle_help(query)
    
    elif data == 'back_to_menu':
        await handlers.backToMenu.handle_back_to_menu(query, username)
    
    elif data == 'ichancy':
        await handlers.ichancy.handle_ichancy(query, user_id)
    
    # استخدام الأنظمة القديمة للإيداع والسحب (للتوافق)
    elif data == 'withdrawal_old':
        await handlers.withdrawal.handle_withdrawal(query, user_id)
    
    elif data == 'deposit_old':
        await handlers.deposit.handle_deposit(query, user_id)
    
    elif data == 'terms_and_conditions':
        await handlers.conditions.handle_terms_and_conditions(query)
    
    elif data == 'contact_us':
        await handlers.contactUs.handle_contact_us(query)
    
    elif data == 'problem_in_bot':
        await handlers.problemInBot.handle_problem_in_bot(query)
    
    elif data == 'problem_in_website':
        await handlers.problemInWebsite.handle_problem_in_website(query)
    
    elif data == 'confirm_syriatel_cash_deposit':
        await handlers.syriatel_cash_deposit.confirm_deposit(update, context)
    
    # معالجة المعاملات
    elif data.startswith('approve_'):
        parts = data.split('_')
        if len(parts) >= 3:
            transaction_type = parts[1]
            transaction_id = '_'.join(parts[2:])
            await handlers.transactions.approve_transaction(query, transaction_id, transaction_type)
    
    elif data.startswith('reject_'):
        parts = data.split('_')
        if len(parts) >= 3:
            transaction_type = parts[1]
            transaction_id = '_'.join(parts[2:])
            await handlers.transactions.reject_transaction(query, transaction_id, transaction_type)
    
    # لوحة الإدمن
    elif data == 'admin_panel' or data.startswith('admin_'):
        # استثناء استدعاءات المعاملات التي تمت معالجتها سابقاً
        if not (data.startswith('admin_approve_') or data.startswith('admin_reject_') or 
                data.startswith('admin_analytics_')):
            await handlers.admin_handler.AdminHandler.handle_admin_callback(update, context)
    
    # أنظمة الخلفية (الصيانة، المراقبة، النسخ الاحتياطي)
    elif data.startswith('maintenance_'):
        await handlers.maintenance_scheduler.MaintenanceScheduler.handle_maintenance_callback(update, context)
    
    elif data.startswith('monitor_'):
        await handlers.monitoring_system.MonitoringSystem.handle_monitoring_callback(update, context)
    
    elif data.startswith('backup_'):
        await handlers.backup_system.BackupSystem.handle_backup_callback(update, context)
    
    elif data.startswith('notification_'):
        await handlers.notification_system.NotificationSystem.handle_notification_callback(update, context)
    
    # إذا لم يتطابق مع أي شيء
    else:
        await query.answer(f"زر غير معروف: {data}", show_alert=True)

async def guidesButton(update: Update, context: ContextTypes.DEFAULT_TYPE, query):
    """معالجة أزرار الأدلة"""
    data = query.data
    if data == "guides":
        await handlers.guidesHandlers.guides.handle_guides(query)
    elif data == "guides_what_is_ichancy":
        await handlers.guidesHandlers.guidesWhatIchancy.handle_guides_what_is_ichancy(query)
    elif data == "guides_how_deposit_telegram_account":
        await handlers.guidesHandlers.guidesHowDepositTelegramAccount.handle_guides_how_deposit_telegram_account(query)
    elif data == "guides_how_to_create_new_account":
        await handlers.guidesHandlers.guidesHowToCreateNewAccount.handle_guides_how_to_create_new_account(query)
    elif data == "guides_how_withdraw_telegram_account":
        await handlers.guidesHandlers.guidesHowWithdrawTelegramAccount.handle_guides_how_withdraw_telegram_account(query)
    elif data == "guides_how_deposit_ichancy_account":
        await handlers.guidesHandlers.guidesHowDepositIchancyAccount.handle_guides_how_deposit_ichancy_account(query)
    elif data == "guides_how_withdraw_ichancy_account":
        await handlers.guidesHandlers.guidesHowWithdrawIchancyAccount.handle_guides_how_withdraw_ichancy_account(query)