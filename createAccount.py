from telegram.ext import filters , CallbackQueryHandler , ContextTypes , ConversationHandler ,MessageHandler ,CommandHandler
from telegram import Update , InlineKeyboardButton, InlineKeyboardMarkup ,ReplyKeyboardRemove
import store
from iChancyAPI import iChancyAPI
import random , string , asyncio
import config.ichancy
import Logger

logger = Logger.getLogger()

NAME,PASSWORD,EMAIL,AMOUNT = range(4)

def generateRandomString(length=5):
    return ''.join(random.choices(string.ascii_letters,k=length))

async def button_create_account_handler(update:Update , context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.callback_query.from_user.id
    user = store.getUserByTelegramId(telegram_id)
    if user.get('name') is not None:
        await update.callback_query.answer("لديك حساب مسجل مسبقا",show_alert=True)
        return ConversationHandler.END
    
    await update.callback_query.edit_message_text("ادخل اسم حساب الـ Ichancy الجديد")
    return NAME

async def get_name(update:Update , context: ContextTypes.DEFAULT_TYPE):
    name = update.message.text
    if len(name) < 4:
        await update.message.reply_text("الاسم يجب أن يكون على الأقل 4 أحرف")
        return NAME
    
    context.user_data['name'] = name
    await update.message.reply_text("ادخل كلمة سر للحساب الجديد (8 أحرف على الأقل)")
    return PASSWORD

async def get_password(update:Update , context: ContextTypes.DEFAULT_TYPE):
    password = update.message.text
    if len(password) < 8:
        await update.message.reply_text("كلمة السر يجب أن تكون 8 أحرف على الأقل")
        return PASSWORD
    
    context.user_data['password'] = password
    
    # توليد email فريد
    random_suffix = generateRandomString(4)
    base_name = context.user_data['name']
    email = f"{base_name}_{random_suffix}@gilbert.com"
    
    context.user_data['email'] = email
    
    await update.message.reply_text(f"تم توليد بريد إلكتروني: {email}")
    await update.message.reply_text("ادخل المبلغ الذي تريد شحنه للحساب الجديد (بالدولار $)")
    return AMOUNT

async def get_amount(update:Update , context: ContextTypes.DEFAULT_TYPE):
    try:
        amount = int(update.message.text)
        if amount < 1:
            await update.message.reply_text("الحد الأدنى هو 1 دولار")
            return AMOUNT
        
        context.user_data['amount'] = amount
        
        await update.message.reply_text("جاري إنشاء الحساب... ⏳")
        
        # استخدام task لتجنب التايم آوت
        asyncio.create_task(handle_create_account(update, context))
        
        return ConversationHandler.END
        
    except ValueError:
        await update.message.reply_text("يرجى إدخال رقم صحيح")
        return AMOUNT

async def handle_create_account(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة إنشاء الحساب بدون تايم آوت"""
    try:
        telegram_user_id = str(update.effective_user.id)
        name = context.user_data.get('name')
        password = context.user_data.get('password')
        email = context.user_data.get('email')
        amount = context.user_data.get('amount')
        
        logger.info(f"Creating account for user {telegram_user_id}: {name}")
        
        api = iChancyAPI()
        
        # محاولة إنشاء الحساب
        result = api.register_account(
            username=name,
            password=password,
            email=email,
            parent_id=config.ichancy.PARENT_ID
        )
        
        if result['success']:
            logger.info(f"Account created successfully: {name}")
            
            # محاولة الحصول على playerId (مع معالجة التايم آوت)
            player_id = None
            try:
                # أولاً: المحاولة السريعة
                player_id = api.getPlayerIdFast(name)
                if not player_id:
                    # ثانياً: البحث العادي (بوقت أقل)
                    player_id = api.getPlayerId(name)
                
                if player_id:
                    logger.info(f"Got player ID: {player_id}")
                    
                    # حفظ البيانات في قاعدة البيانات
                    store.insertUserDetailes(
                        telegram_id=telegram_user_id,
                        name=name,
                        password=password,
                        email=email,
                        player_id=player_id
                    )
                    
                    # شحن الرصيد إذا كان المبلغ > 0
                    if amount > 0:
                        try:
                            usd_amount = amount
                            syr_amount = usd_amount * config.ichancy.EXCHANGE_RATE
                            
                            success = api.transfeerMoney(
                                player_id=player_id,
                                ammount=usd_amount,
                                comment=f"Initial deposit for {name}"
                            )
                            
                            if success:
                                # تحديث رصيد المستخدم في البوت
                                user = store.getUserByTelegramId(telegram_user_id)
                                new_balance = user.get('balance', 0) + syr_amount
                                store.insertNewBalance(telegram_user_id, new_balance)
                                
                                success_message = (
                                    f"✅ **تم إنشاء الحساب بنجاح!**\n\n"
                                    f"👤 **الحساب:** {name}\n"
                                    f"🔒 **كلمة السر:** {password}\n"
                                    f"📧 **الإيميل:** {email}\n"
                                    f"💰 **المبلغ المشحون:** {amount}$\n"
                                    f"🆔 **رقم اللاعب:** {player_id}\n\n"
                                    f"رابط الدخول: https://www.ichancy.com/ar"
                                )
                            else:
                                success_message = (
                                    f"✅ **تم إنشاء الحساب بنجاح!**\n\n"
                                    f"👤 **الحساب:** {name}\n"
                                    f"🔒 **كلمة السر:** {password}\n"
                                    f"📧 **الإيميل:** {email}\n"
                                    f"🆔 **رقم اللاعب:** {player_id}\n\n"
                                    f"⚠️ **ملاحظة:** فشل شحن الرصيد\n"
                                    f"رابط الدخول: https://www.ichancy.com/ar"
                                )
                        except Exception as e:
                            logger.error(f"Deposit error: {e}")
                            success_message = (
                                f"✅ **تم إنشاء الحساب بنجاح!**\n\n"
                                f"👤 **الحساب:** {name}\n"
                                f"🔒 **كلمة السر:** {password}\n"
                                f"📧 **الإيميل:** {email}\n"
                                f"🆔 **رقم اللاعب:** {player_id}\n\n"
                                f"⚠️ **ملاحظة:** حدث خطأ في شحن الرصيد\n"
                                f"رابط الدخول: https://www.ichancy.com/ar"
                            )
                    else:
                        # بدون شحن
                        store.insertUserDetailes(
                            telegram_id=telegram_user_id,
                            name=name,
                            password=password,
                            email=email,
                            player_id=player_id
                        )
                        
                        success_message = (
                            f"✅ **تم إنشاء الحساب بنجاح!**\n\n"
                            f"👤 **الحساب:** {name}\n"
                            f"🔒 **كلمة السر:** {password}\n"
                            f"📧 **الإيميل:** {email}\n"
                            f"🆔 **رقم اللاعب:** {player_id}\n\n"
                            f"رابط الدخول: https://www.ichancy.com/ar"
                        )
                    
                    await update.message.reply_text(success_message, parse_mode='Markdown')
                    
                else:
                    error_message = (
                        "✅ **تم إنشاء الحساب!**\n\n"
                        f"👤 **الحساب:** {name}\n"
                        f"🔒 **كلمة السر:** {password}\n"
                        f"📧 **الإيميل:** {email}\n\n"
                        f"⚠️ **لم يتم العثور على رقم اللاعب تلقائياً**\n"
                        f"يمكنك الحصول عليه من إدارة الموقع"
                    )
                    await update.message.reply_text(error_message, parse_mode='Markdown')
                    
                    # حفظ البيانات بدون player_id مؤقتاً
                    store.insertUserDetailes(
                        telegram_id=telegram_user_id,
                        name=name,
                        password=password,
                        email=email,
                        player_id="0"
                    )
                    
            except Exception as e:
                logger.error(f"Error getting player ID: {e}")
                
                # حفظ البيانات على أي حال
                store.insertUserDetailes(
                    telegram_id=telegram_user_id,
                    name=name,
                    password=password,
                    email=email,
                    player_id="0"
                )
                
                warning_message = (
                    "✅ **تم إنشاء الحساب!**\n\n"
                    f"👤 **الحساب:** {name}\n"
                    f"🔒 **كلمة السر:** {password}\n"
                    f"📧 **الإيميل:** {email}\n\n"
                    f"⚠️ **لم يتم العثور على رقم اللاعب تلقائياً**\n"
                    f"يمكنك الحصول عليه لاحقاً من إعدادات الحساب"
                )
                await update.message.reply_text(warning_message, parse_mode='Markdown')
        
        else:
            error_msg = result.get('error', 'Unknown error')
            
            if 'Duplicate login' in error_msg:
                # الاسم مكرر، نحاول باسم جديد
                new_name = f"{name}_{generateRandomString(3)}"
                context.user_data['name'] = new_name
                
                # محاولة جديدة مع اسم مختلف
                result2 = api.register_account(
                    username=new_name,
                    password=password,
                    email=f"{new_name}_{generateRandomString(4)}@gilbert.com",
                    parent_id=config.ichancy.PARENT_ID
                )
                
                if result2['success']:
                    # إعادة العملية مع الاسم الجديد
                    asyncio.create_task(handle_create_account(update, context))
                    return
                else:
                    error_message = f"❌ فشل إنشاء الحساب مع الاسم البديل.\nالخطأ: {result2.get('error')}"
            else:
                error_message = f"❌ فشل إنشاء الحساب.\nالخطأ: {error_msg}"
            
            await update.message.reply_text(error_message)
            
    except Exception as e:
        logger.error(f"Error in handle_create_account: {e}", exc_info=True)
        error_message = "❌ حدث خطأ غير متوقع أثناء إنشاء الحساب. يرجى المحاولة مرة أخرى."
        await update.message.reply_text(error_message)

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        'تم إلغاء إنشاء الحساب',
        reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

def conversationHandler():
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_create_account_handler , pattern='^create_account$')],
        states={
            NAME : [MessageHandler(filters.TEXT & ~filters.COMMAND , get_name)],
            PASSWORD : [MessageHandler(filters.TEXT & ~filters.COMMAND , get_password)],
            AMOUNT : [MessageHandler(filters.TEXT & ~filters.COMMAND , get_amount)]
        },
        fallbacks=[CommandHandler('cancel', cancel)],
    )
    return conv_handler