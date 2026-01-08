import os
from dotenv import load_dotenv

load_dotenv()

PARENT_ID = "2613607"
EXCHANGE_RATE = 50000

# إعدادات API
API_TIMEOUT = 15  # تقليل التايم آوت إلى 15 ثانية
MAX_RETRIES = 2   # عدد المحاولات

# إعدادات نظام الإحالة
REFERRAL_PERCENTAGE = 4  # نسبة الربح من الإحالة (4%)
REFERRAL_BONUS = {
    5: 5000,    # مكافأة عند 5 إحالات
    10: 15000,  # مكافأة عند 10 إحالات
    20: 30000   # مكافأة عند 20 إحالة
}
MIN_DEPOSIT_FOR_REFERRAL = 10000  # الحد الأدنى للإيداع لاحتساب الإحالة

# إعدادات المدفوعات
REFERRAL_PERCENTAGE = 4  # نسبة الربح من الإحالة

# إعدادات المعاملات
MIN_DEPOSIT = 25000       # الحد الأدنى للإيداع
MAX_DEPOSIT = 10000000    # الحد الأقصى للإيداع
MIN_WITHDRAWAL = 10000    # الحد الأدنى للسحب
MAX_WITHDRAWAL = 5000000  # الحد الأقصى للسحب

# إعدادات نظام الألعاب
JACKPOT_CONTRIBUTION_RATE = 0.01  # 1% من كل رهان يذهب للجاكبوت
MIN_JACKPOT = 100000  # الحد الأدنى للجاكبوت
JACKPOT_DRAW_TIME = "00:00"  # وقت سحب الجاكبوت اليومي

# مستويات VIP
VIP_LEVELS = {
    "bronze": 5000,
    "silver": 20000,
    "gold": 50000,
    "diamond": 100000
}

# مكافآت VIP
VIP_BENEFITS = {
    "bronze": "5% كاش باك، مكافأة شهرية، دعم محسن",
    "silver": "10% كاش باك، مكافآت شهرية، دعم سريع",
    "gold": "15% كاش باك، مكافآت أسبوعية، دعم أولوية",
    "diamond": "مدير حساب شخصي، مكافآت يومية، حدود سحب عالية"
}

# إعدادات النسخ الاحتياطي
BACKUP_SCHEDULE = "02:00"  # 2 صباحاً
BACKUP_RETENTION_DAYS = 30
BACKUP_PATH = "backups/"

# إعدادات المراقبة
MONITORING_INTERVAL = 300  # 5 دقائق
ALERT_THRESHOLDS = {
    'memory': 80,  # 80%
    'cpu': 70,     # 70%
    'disk': 85     # 85%
}

# إعدادات الإشعارات
NOTIFICATION_TYPES = {
    'transaction': '💰 معاملة جديدة',
    'withdrawal': '💸 طلب سحب',
    'deposit': '📥 طلب إيداع',
    'system': '⚙️ نظام',
    'alert': '🚨 تنبيه'
}

# إعدادات التحليلات
ANALYTICS_REFRESH = 3600  # ساعة واحدة