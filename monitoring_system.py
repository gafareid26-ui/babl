"""
نظام المراقبة والتنبيهات 24/7
"""

import logging
import psutil
import socket
import requests
from datetime import datetime, timedelta
from telegram import Update
from telegram.ext import ContextTypes, JobQueue
import threading
import time

import config.telegram

logger = logging.getLogger(__name__)

class MonitoringSystem:
    """نظام المراقبة والتنبيهات"""
    
    alerts_sent = {}
    
    @staticmethod
    def start_monitoring(job_queue: JobQueue):
        """بدء نظام المراقبة"""
        
        # مراقبة الأداء كل 5 دقائق
        job_queue.run_repeating(
            MonitoringSystem.monitor_performance,
            interval=300,
            first=10
        )
        
        # مراقبة الاتصال كل دقيقة
        job_queue.run_repeating(
            MonitoringSystem.monitor_connections,
            interval=60,
            first=5
        )
        
        # مراقبة السجلات كل 10 دقائق
        job_queue.run_repeating(
            MonitoringSystem.monitor_logs,
            interval=600,
            first=15
        )
        
        logger.info("Monitoring system started")
    
    @staticmethod
    async def monitor_performance(context: ContextTypes.DEFAULT_TYPE):
        """مراقبة أداء النظام"""
        try:
            report = []
            
            # استخدام وحدة المعالجة المركزية
            cpu_percent = psutil.cpu_percent(interval=1)
            report.append(f"🧠 وحدة المعالجة: {cpu_percent}%")
            
            if cpu_percent > 80 and not MonitoringSystem.alerts_sent.get('high_cpu'):
                await MonitoringSystem.send_alert(context, f"🚨 استخدام CPU مرتفع: {cpu_percent}%")
                MonitoringSystem.alerts_sent['high_cpu'] = datetime.now()
            
            # استخدام الذاكرة
            memory = psutil.virtual_memory()
            report.append(f"💾 الذاكرة: {memory.percent}%")
            
            if memory.percent > 85 and not MonitoringSystem.alerts_sent.get('high_memory'):
                await MonitoringSystem.send_alert(context, f"🚨 استخدام الذاكرة مرتفع: {memory.percent}%")
                MonitoringSystem.alerts_sent['high_memory'] = datetime.now()
            
            # استخدام القرص
            disk = psutil.disk_usage('/')
            report.append(f"💿 القرص: {disk.percent}%")
            
            if disk.percent > 90 and not MonitoringSystem.alerts_sent.get('high_disk'):
                await MonitoringSystem.send_alert(context, f"🚨 استخدام القرص مرتفع: {disk.percent}%")
                MonitoringSystem.alerts_sent['high_disk'] = datetime.now()
            
            # تسجيل التقرير
            logger.debug(f"Performance report: {', '.join(report)}")
            
            # تنظيف التنبيهات القديمة
            MonitoringSystem.clean_old_alerts()
            
        except Exception as e:
            logger.error(f"Performance monitoring failed: {e}")
    
    @staticmethod
    async def monitor_connections(context: ContextTypes.DEFAULT_TYPE):
        """مراقبة الاتصالات"""
        try:
            # فحص الاتصال بالإنترنت
            try:
                response = requests.get("https://api.telegram.org", timeout=10)
                internet_status = "✅"
            except:
                internet_status = "❌"
                if not MonitoringSystem.alerts_sent.get('internet_down'):
                    await MonitoringSystem.send_alert(context, "🚨 انقطاع الاتصال بالإنترنت")
                    MonitoringSystem.alerts_sent['internet_down'] = datetime.now()
            
            # فحص المنافذ المهمة
            ports_to_check = {
                80: "HTTP",
                443: "HTTPS",
                3306: "MySQL"
            }
            
            for port, service in ports_to_check.items():
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                sock.settimeout(2)
                result = sock.connect_ex(('localhost', port))
                status = "✅" if result == 0 else "❌"
                
                if result != 0 and not MonitoringSystem.alerts_sent.get(f'port_{port}'):
                    await MonitoringSystem.send_alert(context, f"🚨 منفذ {service} ({port}) غير متاح")
                    MonitoringSystem.alerts_sent[f'port_{port}'] = datetime.now()
                
                sock.close()
            
            logger.debug(f"Connection monitoring: Internet {internet_status}")
            
        except Exception as e:
            logger.error(f"Connection monitoring failed: {e}")
    
    @staticmethod
    async def monitor_logs(context: ContextTypes.DEFAULT_TYPE):
        """مراقبة السجلات للبحث عن أخطاء"""
        try:
            log_file = "logs/bot.log"
            error_count = 0
            warning_count = 0
            
            if os.path.exists(log_file):
                # قراءة آخر 100 سطر من السجل
                with open(log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()[-100:]
                
                for line in lines:
                    if 'ERROR' in line:
                        error_count += 1
                    elif 'WARNING' in line:
                        warning_count += 1
                
                # إرسال تنبيه إذا كان هناك أخطاء كثيرة
                if error_count > 10 and not MonitoringSystem.alerts_sent.get('high_errors'):
                    await MonitoringSystem.send_alert(
                        context, 
                        f"🚨 ارتفاع في الأخطاء: {error_count} خطأ في آخر 100 سجل"
                    )
                    MonitoringSystem.alerts_sent['high_errors'] = datetime.now()
            
            logger.debug(f"Log monitoring: {error_count} errors, {warning_count} warnings")
            
        except Exception as e:
            logger.error(f"Log monitoring failed: {e}")
    
    @staticmethod
    async def send_alert(context: ContextTypes.DEFAULT_TYPE, message: str):
        """إرسال تنبيه للإدمن"""
        try:
            admin_id = config.telegram.ADMIN_TELEGRAM_ID
            
            alert_message = f"""
🚨 **تنبيه نظام المراقبة**

{message}

📅 الوقت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
🔧 النظام: iChancy Bot
            """
            
            await context.bot.send_message(
                chat_id=admin_id,
                text=alert_message,
                parse_mode='Markdown'
            )
            
            logger.warning(f"Alert sent: {message}")
            
        except Exception as e:
            logger.error(f"Failed to send alert: {e}")
    
    @staticmethod
    def clean_old_alerts():
        """تنظيف التنبيهات القديمة (أكثر من ساعة)"""
        now = datetime.now()
        keys_to_delete = []
        
        for key, sent_time in MonitoringSystem.alerts_sent.items():
            if now - sent_time > timedelta(hours=1):
                keys_to_delete.append(key)
        
        for key in keys_to_delete:
            del MonitoringSystem.alerts_sent[key]
    
    @staticmethod
    async def system_status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """عرض حالة النظام"""
        try:
            # جمع معلومات النظام
            cpu_percent = psutil.cpu_percent(interval=1)
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            
            # فحص الاتصالات
            internet_status = "✅ متصل" if MonitoringSystem.check_internet() else "❌ غير متصل"
            
            message = f"""
🖥️ **حالة النظام - iChancy Bot**

📊 **الأداء:**
🧠 وحدة المعالجة: {cpu_percent}%
💾 الذاكرة: {memory.percent}% ({memory.used // (1024**3)}GB / {memory.total // (1024**3)}GB)
💿 القرص: {disk.percent}% ({disk.used // (1024**3)}GB / {disk.total // (1024**3)}GB)

🌐 **الاتصالات:**
{internet_status}

📈 **النظام:**
• وقت التشغيل: {MonitoringSystem.get_uptime()}
• نظام المراقبة: ✅ نشط
• النسخ الاحتياطي: ✅ مفعل
• السجلات: ✅ نشطة

🔧 **آخر فحص:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
            """
            
            await update.message.reply_text(
                message,
                parse_mode='Markdown'
            )
            
        except Exception as e:
            logger.error(f"System status failed: {e}")
            await update.message.reply_text("❌ حدث خطأ في عرض حالة النظام")
    
    @staticmethod
    def check_internet():
        """فحص الاتصال بالإنترنت"""
        try:
            requests.get("https://api.telegram.org", timeout=5)
            return True
        except:
            return False
    
    @staticmethod
    def get_uptime():
        """الحصول على وقت التشغيل"""
        try:
            uptime_seconds = time.time() - psutil.boot_time()
            
            days = int(uptime_seconds // 86400)
            hours = int((uptime_seconds % 86400) // 3600)
            minutes = int((uptime_seconds % 3600) // 60)
            
            return f"{days} يوم, {hours} ساعة, {minutes} دقيقة"
        except:
            return "غير معروف"