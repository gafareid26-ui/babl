# log.py مبسط
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

import store

class LogHandler:
    @staticmethod
    async def show_log_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض قائمة السجل"""
        query = update.callback_query
        await query.answer()
        
        message = """
📜 **سجلك الشخصي**

اختر نوع السجل الذي تريد عرضه:
        """
        
        keyboard = [
            [InlineKeyboardButton("💰 سجل الشحن", callback_data='log_deposits')],
            [InlineKeyboardButton("💸 سجل السحب", callback_data='log_withdrawals')],
            [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='back_to_menu')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    @staticmethod
    async def show_deposits(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض سجل الشحن"""
        query = update.callback_query
        await query.answer()
        
        user_id = str(query.from_user.id)
        
        # الحصول على معاملات الشحن الحقيقية
        transactions = store.get_user_transactions(user_id, 'deposit')
        
        if not transactions:
            message = "📭 **ليس لديك سجلات شحن بعد**"
        else:
            message = "💰 **سجل الشحن:**\n\n"
            for i, trans in enumerate(transactions[:10], 1):
                message += f"{i}. #{trans.get('id', 'N/A')}\n"
                message += f"   💰 {trans.get('value', 0):,} ليرة\n"
                message += f"   📅 {trans.get('created_at', 'غير معروف')}\n"
                if trans.get('provider_type'):
                    message += f"   🏦 {trans.get('provider_type')}\n"
                message += "\n"
        
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data='log')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    @staticmethod
    async def show_withdrawals(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض سجل السحب"""
        query = update.callback_query
        await query.answer()
        
        user_id = str(query.from_user.id)
        
        # الحصول على معاملات السحب الحقيقية
        transactions = store.get_user_transactions(user_id, 'withdrawal')
        
        if not transactions:
            message = "📭 **ليس لديك سجلات سحب بعد**"
        else:
            message = "💸 **سجل السحب:**\n\n"
            for i, trans in enumerate(transactions[:10], 1):
                message += f"{i}. #{trans.get('id', 'N/A')}\n"
                message += f"   💰 {trans.get('value', 0):,} ليرة\n"
                message += f"   📅 {trans.get('created_at', 'غير معروف')}\n"
                if trans.get('provider_type'):
                    message += f"   🏦 {trans.get('provider_type')}\n"
                message += "\n"
        
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data='log')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(message, reply_markup=reply_markup)
    
    @staticmethod
    async def handle_log_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """معالجة استدعاءات السجل"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == 'log':
            await LogHandler.show_log_menu(update, context)
        elif data == 'log_deposits':
            await LogHandler.show_deposits(update, context)
        elif data == 'log_withdrawals':
            await LogHandler.show_withdrawals(update, context)