import cloudscraper
import config.telegram, config.ichancy, config.device
import Logger

logger = Logger.getLogger()

class iChancyAPI:
    BASE_URL = 'https://www.ichancy.com'
    
    def __init__(self):
        self.scraper = cloudscraper.create_scraper()
        
        self.scraper.headers.update({
            'User-Agent': config.device.USER_AGENT,
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'en-US,en;q=0.9',
            'Accept-Encoding': 'gzip, deflate, br',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'sec-ch-ua': '"Google Chrome";v="143", "Chromium";v="143", "Not A(Brand";v="24"',
            'sec-ch-ua-arch': '"x86"',
            'sec-ch-ua-bitness': '"64"',
            'sec-ch-ua-full-version': '"143.0.7499.109"',
            'sec-ch-ua-full-version-list': '"Google Chrome";v="143.0.7499.109", "Chromium";v="143.0.7499.109", "Not A(Brand";v="24.0.0.0"',
            'sec-ch-ua-mobile': '?0',
            'sec-ch-ua-model': '""',
            'sec-ch-ua-platform': '"Linux"',
            'sec-ch-ua-platform-version': '""',
            'X-Requested-With': 'XMLHttpRequest',
            'Origin': 'https://agents.ichancy.com',
            'Referer': 'https://agents.ichancy.com/'
        })
        
        cookies_dict = self.parse_cookie_string(config.telegram.COOKIE_STRING)
        for name, value in cookies_dict.items():
            self.scraper.cookies.set(name, value)
        
        self.COOKIES = self.scraper.cookies.get_dict()
        
        logger.info(f"Initialized iChancy API with {len(self.COOKIES)} cookies")
    
    @staticmethod
    def parse_cookie_string(cookie_string):
        cookies = {}
        if not cookie_string:
            return cookies
            
        cookie_pairs = cookie_string.split(';')
        for pair in cookie_pairs:
            pair = pair.strip()
            if '=' in pair:
                name, value = pair.split('=', 1)
                cookies[name.strip()] = value.strip()
        
        return cookies
    
    def register_account(self, username=None, password=None, email=None, parent_id=config.ichancy.PARENT_ID):
        logger.info("Starting account registration process")
        
        try:
            logger.info(f"Generated credentials - Username: {username}, Email: {email}")
            
            register_url = "https://agents.ichancy.com/global/api/Player/registerPlayer"
            
            payload = {
                "player": {
                    "login": username,
                    "email": email,
                    "password": password,
                    "parentId": parent_id
                }
            }
            
            logger.info(f"Making request to: {register_url}")
            logger.info(f"Payload: {payload}")
        
            logger.info("Submitting registration to API")
            try:
                response = self.scraper.post(
                    register_url, 
                    json=payload, 
                    timeout=30
                )
                
                logger.info(f"Response status: {response.status_code}")
                
                if response.status_code != 200:
                    return {'success': False, 'error': f'HTTP Error {response.status_code}'}
                
                response_data = response.json()
                logger.info(f"API Response: {response_data}")
                
                if not response_data.get("result"):
                    error_msg = response_data.get("notification", [{}])[0].get("content", "Unknown error")
                    return {'success': False, 'error': error_msg}
                
                logger.info(f"Registration successful for username: {username}")
                return {
                    'success': True,
                    'username': username,
                    'password': password,
                    'email': email,
                    'parent_id': parent_id,
                    'response': response_data
                }
                
            except Exception as e:
                logger.error(f"Registration submission failed: {e}")
                return {'success': False, 'error': f'Registration submission failed: {str(e)}'}
                
        except Exception as e:
            logger.error(f"Unexpected error during registration: {e}", exc_info=True)
            return {'success': False, 'error': f'Unexpected error: {str(e)}'}
    
    def getPlayerId(self , telegram_username = None):
        """الحصول على playerId للاعب - نسخة محسنة"""
        try:
            getPlayersUrl = "https://agents.ichancy.com/global/api/Statistics/getPlayersStatisticsPro"
            
            # بحث مباشر بالاسم لتقليل البيانات
            payload = {               
                "start": 0,
                "limit": 50,
                "filter": {
                    "username": {
                        "action": "=",
                        "value": telegram_username
                    }
                }      
            }
            
            logger.info(f"Searching for player: {telegram_username}")
            
            try:
                response = self.scraper.post(
                    getPlayersUrl, 
                    json=payload, 
                    timeout=15  # تقليل الوقت
                )
                
                if response.status_code == 200:
                    json_data = response.json()
                    records = json_data.get('result', {}).get('records', [])
                    
                    for row in records:
                        if row['username'] == telegram_username:
                            player_id = row['playerId']
                            logger.info(f"Found player {telegram_username} with ID: {player_id}")
                            return player_id
                    
                    logger.warning(f"Player {telegram_username} not found in results")
                    return None
                else:
                    logger.error(f"HTTP Error: {response.status_code}")
                    return None
                 
            except Exception as e:
                logger.error(f"Error in getPlayerId: {e}")
                return None
                
        except Exception as e:
            logger.error(f"getPlayerId failed: {e}", exc_info=True)
            return None

    def getPlayerIdFast(self, username):
        """طريقة سريعة للحصول على playerId (بدون البحث في القائمة)"""
        try:
            # محاولة الحصول من خلال API أخرى
            search_url = "https://agents.ichancy.com/global/api/Player/searchPlayers"
            
            payload = {
                "search": username,
                "limit": 10
            }
            
            response = self.scraper.post(search_url, json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get('result'):
                    for player in data['result']:
                        if player.get('username') == username:
                            return player.get('playerId')
            
            return None
            
        except Exception as e:
            logger.error(f"Fast player ID search failed: {e}")
            return None

    def getAdminstratorBalance(self):
        try:
            getAgentWalletByAgentId = "https://agents.ichancy.com/global/api/Agent/getAgentWalletByAgentId"

            payload = {               
                   'affiliateId': config.ichancy.PARENT_ID,
                   'currencyCode': "NSP"

            }
            
            logger.info(f"Making request to: {getAgentWalletByAgentId}")
            
            try:
                response = self.scraper.post(
                    getAgentWalletByAgentId, 
                    json=payload, 
                    timeout=15
                )
                json = response.json()
                
                return int(json.get('result').get('balance'))
            except Exception as e:
                 logger.error(f"HTTP Error: {e}",exc_info=True)
                 
        except Exception as e:
                logger.error(f"Registration submission failed: {e}",exc_info=True)
                return {'success': False, 'error': f'Registration submission failed: {str(e)}'}
        
    def getPlayerBalanceById(self , playerId):
        try:
            getPlayerBalanceById = "https://agents.ichancy.com/global/api/Player/getPlayerBalanceById"

            payload ={'playerId': playerId}

            logger.info(f"Making request to: {getPlayerBalanceById}")
        
            try:
                response = self.scraper.post(
                    getPlayerBalanceById, 
                    json=payload, 
                    timeout=15
                )
                json = response.json()
                balance = int(json.get('result')[0].get('balance'))
                return balance
            except Exception as e:
                 logger.error(f"HTTP Error: {e}",exc_info=True)
                 
        except Exception as e:
                logger.error(f"Registration submission failed: {e}",exc_info=True)
                return {'success': False, 'error': f'Registration submission failed: {str(e)}'}

    def transfeerMoney(self , player_id = "321405978" , currencyCode = "NSP" , ammount = 1 , comment = None , moneyStatus = 5):
        try:
            getTransfeerUrl = "https://agents.ichancy.com/global/api/Player/depositToPlayer"

            payload = {'amount': ammount,
                      'comment': comment,
                      'playerId': player_id, 
                      'currencyCode': currencyCode,
                      'moneyStatus': moneyStatus}

            logger.info(f"Making request to: {getTransfeerUrl}")
        
            try:
                response = self.scraper.post(
                    getTransfeerUrl, 
                    json=payload, 
                    timeout=15
                )
                if response.status_code == 200:
                    logger.info(f"Transfer successful: {ammount} to {player_id}")
                    return True
                else:
                    logger.error(f"Transfer failed: {response.status_code}")
                    return False
            
            except Exception as e:
                 logger.error(f"HTTP Error: {e}")
                 return False
                
        except Exception as e:
                logger.error(f"Transfeer Money Failed: {e}",exc_info=True)
                return False
        
    def WirhdrawMoney(self , player_id = "321405978" , currencyCode = "NSP" , ammount = 1 , comment = None , moneyStatus = 5):
        try:
            getWithdrawUrl = "https://agents.ichancy.com/global/api/Player/withdrawFromPlayer"

            payload = {'amount': -ammount,
                      'comment': comment,
                      'playerId': player_id, 
                      'currencyCode': currencyCode,
                      'moneyStatus': moneyStatus}

            logger.info(f"Making request to: {getWithdrawUrl}")
        
            try:
                response = self.scraper.post(
                    getWithdrawUrl, 
                    json=payload, 
                    timeout=15
                )
                if response.status_code == 200:
                    logger.info(f"Withdrawal successful: {ammount} from {player_id}")
                    return True
                else:
                    logger.error(f"Withdrawal failed: {response.status_code}")
                    return False
            
            except Exception as e:
                 logger.error(f"HTTP Error: {e}")
                 return False
                
        except Exception as e:
                logger.error(f"Transfeer Money Failed: {e}",exc_info=True)
                return False