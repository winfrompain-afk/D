import requests, random, string, time, json, sys, uuid, os, threading
from user_agent import generate_user_agent

# Selenium imports for Method 2 (fallback)
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False
    print(f"{yellow}[WARNING] Selenium not installed. Method 2 (Selenium fallback) will not be available.{reset}") 

# --- Colors ---
yellow, reset, green, red, cyan = "\033[1;33m", "\033[0m", "\033[1;32m", "\033[1;31m", "\033[1;36m"

# --- Realistic Data Generators ---
def generate_good_username():
    """Generate realistic, high-quality usernames that don't look spammy"""
    # Realistic first name parts
    first_parts = ['alex', 'mike', 'jake', 'sam', 'tom', 'nick', 'chris', 'dave', 'john', 'james', 
                   'ryan', 'kyle', 'luke', 'noah', 'liam', 'ethan', 'matt', 'dan', 'ben', 'max',
                   'emma', 'sarah', 'lisa', 'anna', 'mia', 'sophia', 'olivia', 'ava', 'isabella', 'emily']
    
    # Realistic last name parts
    last_parts = ['smith', 'jones', 'brown', 'wilson', 'taylor', 'anderson', 'thomas', 'jackson', 
                  'white', 'harris', 'martin', 'thompson', 'garcia', 'martinez', 'robinson', 'clark',
                  'rodriguez', 'lewis', 'lee', 'walker', 'hall', 'allen', 'young', 'king', 'wright']
    
    # Common username patterns (realistic) - removed random string pattern
    patterns = [
        lambda: random.choice(first_parts) + random.choice(last_parts),  # alexsmith
        lambda: random.choice(first_parts) + str(random.randint(10, 999)),  # alex123
        lambda: random.choice(first_parts) + random.choice(['.', '_']) + random.choice(last_parts),  # alex.smith or alex_smith
        lambda: random.choice(last_parts) + random.choice(first_parts),  # smithalex
        lambda: random.choice(first_parts) + random.choice(['.', '_']) + random.choice(first_parts),  # alex.mike
        lambda: random.choice(first_parts) + str(random.randint(100, 9999)),  # alex1234
        lambda: random.choice(last_parts) + str(random.randint(10, 999)),  # smith123
    ]
    
    username = random.choice(patterns)()
    # Ensure username is lowercase and within Instagram limits (1-30 chars)
    username = username.lower()[:30]
    # Ensure minimum length
    if len(username) < 5:
        username = random.choice(first_parts) + str(random.randint(10, 99))
    
    return username

def generate_strong_password():
    chars = string.ascii_letters + string.digits + "!@#$"
    return ''.join(random.choices(chars, k=14))

def generate_random_name():
    """Generate a random realistic name with more variety"""
    first_names = [
        # Common male names
        'Alex', 'Michael', 'James', 'John', 'David', 'Daniel', 'Matthew', 'Christopher', 'Andrew', 'Joshua',
        'Joseph', 'Ryan', 'William', 'Robert', 'Thomas', 'Nathan', 'Benjamin', 'Samuel', 'Nicholas', 'Anthony',
        'Mark', 'Kevin', 'Steven', 'Jason', 'Brian', 'Justin', 'Jacob', 'Eric', 'Adam', 'Jonathan',
        # Common female names
        'Sarah', 'Emily', 'Jessica', 'Ashley', 'Jennifer', 'Amanda', 'Nicole', 'Michelle', 'Elizabeth', 'Stephanie',
        'Lauren', 'Rachel', 'Megan', 'Samantha', 'Hannah', 'Emma', 'Olivia', 'Sophia', 'Isabella', 'Ava',
        'Madison', 'Abigail', 'Chloe', 'Ella', 'Grace', 'Lily', 'Aria', 'Zoe', 'Riley', 'Layla',
        # Gender-neutral names
        'Jordan', 'Taylor', 'Morgan', 'Casey', 'Avery', 'Quinn', 'Riley', 'Cameron', 'Blake', 'River'
    ]
    
    last_names = [
        'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez',
        'Hernandez', 'Lopez', 'Wilson', 'Anderson', 'Thomas', 'Taylor', 'Moore', 'Jackson', 'Martin', 'Lee',
        'Thompson', 'White', 'Harris', 'Sanchez', 'Clark', 'Lewis', 'Robinson', 'Walker', 'Young', 'Hall',
        'Allen', 'King', 'Wright', 'Scott', 'Torres', 'Nguyen', 'Hill', 'Flores', 'Green', 'Adams',
        'Nelson', 'Baker', 'Gonzalez', 'Carter', 'Mitchell', 'Perez', 'Roberts', 'Turner', 'Phillips', 'Campbell'
    ]
    
    return f"{random.choice(first_names)} {random.choice(last_names)}"

def generate_random_bio():
    """Generate a random bio"""
    bios = [
        "✨ Living life to the fullest 🌟",
        "📸 Capturing moments, one click at a time",
        "🎨 Creative soul | Dreamer | Achiever",
        "🌍 Exploring the world, one adventure at a time",
        "💫 Spreading positivity and good vibes",
        "🎯 Focused on growth and self-improvement",
        "🌟 Making every moment count",
        "🌈 Life is beautiful, let's celebrate it",
        "🚀 Chasing dreams and making them reality",
        "💪 Stronger every day"
    ]
    return random.choice(bios)

# Track last message to prevent duplicates
_last_message = {"text": None, "time": 0}

def send_tg_message(token, cid, text, reply_markup=None, force=False):
    """Send Telegram message with duplicate prevention"""
    global _last_message
    try:
        # Prevent duplicate messages within 2 seconds
        current_time = time.time()
        if not force and _last_message["text"] == text and (current_time - _last_message["time"]) < 2:
            print(f"{yellow}[SKIP] Duplicate message prevented{reset}")
            return
        
        payload = {"chat_id": cid, "text": text, "parse_mode": "Markdown"}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        response = requests.post(f"https://api.telegram.org/bot{token}/sendMessage", json=payload, timeout=5)
        if response.status_code == 200:
            _last_message = {"text": text, "time": current_time}
    except Exception as e:
        print(f"{red}[ERROR] Failed to send Telegram message: {str(e)}{reset}")

def get_tg_updates(token, offset=0):
    """Get updates from Telegram bot"""
    try:
        response = requests.get(f"https://api.telegram.org/bot{token}/getUpdates",
                               params={"offset": offset, "timeout": 1})
        if response.status_code == 200:
            return response.json().get("result", [])
    except:
        pass
    return []

def handle_bot_commands(token, chat_id):
    """Handle bot commands like /start"""
    try:
        updates = get_tg_updates(token, 0)
        for update in updates:
            # Handle callback queries
            callback_query = update.get("callback_query")
            if callback_query:
                chat_id_check = callback_query.get("message", {}).get("chat", {}).get("id")
                if chat_id_check == int(chat_id) and callback_query.get("data") == "start_creation":
                    return True
            
            # Handle text messages
            message = update.get("message", {})
            if message.get("chat", {}).get("id") == int(chat_id):
                text = message.get("text", "").strip()
                if text == "/start":
                    send_intro_message(token, chat_id)
                    return False  # Don't start yet, wait for button
    except:
        pass
    return False

def wait_for_bot_input(token, chat_id, prompt_message, max_wait=600, validator=None, reply_markup=None, skip_prompt=False):
    """Wait for any input from Telegram bot (text or callback)"""
    print(f"{cyan}📱 Waiting for input in Telegram bot...{reset}")
    if not skip_prompt and prompt_message:
        send_tg_message(token, chat_id, prompt_message, reply_markup)
    
    # Get current update offset to avoid processing old messages
    try:
        initial_updates = get_tg_updates(token, 0)
        if initial_updates:
            last_update_id = max([u.get("update_id", 0) for u in initial_updates])
        else:
            last_update_id = 0
    except:
        last_update_id = 0
    
    print(f"{cyan}[DEBUG] Starting from update_id: {last_update_id}{reset}")
    
    start_time = time.time()
    processed_messages = set()  # Track processed message IDs to avoid duplicates
    
    while time.time() - start_time < max_wait:
        try:
            updates = get_tg_updates(token, last_update_id + 1)
            
            for update in updates:
                current_update_id = update.get("update_id", 0)
                if current_update_id > last_update_id:
                    last_update_id = current_update_id
                
                # Handle callback queries (button clicks)
                callback_query = update.get("callback_query")
                if callback_query:
                    chat_id_check = callback_query.get("message", {}).get("chat", {}).get("id")
                    if chat_id_check == int(chat_id):
                        data = callback_query.get("data", "")
                        # Answer callback to remove loading state
                        try:
                            requests.post(f"https://api.telegram.org/bot{token}/answerCallbackQuery",
                                        json={"callback_query_id": callback_query.get("id")}, timeout=5)
                        except:
                            pass
                        
                        if data:
                            if validator:
                                if validator(data):
                                    print(f"{green}✓ Input received: {data}{reset}")
                                    return data
                            else:
                                print(f"{green}✓ Input received: {data}{reset}")
                                return data
                    continue
                
                # Handle text messages
                message = update.get("message", {})
                if message:
                    message_id = message.get("message_id")
                    chat_id_check = message.get("chat", {}).get("id")
                    
                    # Only process messages from the correct chat
                    if chat_id_check == int(chat_id):
                        text = message.get("text", "").strip()
                        
                        # Skip if we've already processed this message
                        if message_id in processed_messages:
                            print(f"{yellow}[DEBUG] Skipping duplicate message ID: {message_id}{reset}")
                            continue
                        
                        # Handle /start command
                        if text == "/start":
                            send_intro_message(token, chat_id)
                            processed_messages.add(message_id)
                            continue
                        
                        if text:
                            # Mark as processed immediately to prevent duplicate processing
                            if message_id in processed_messages:
                                continue
                            processed_messages.add(message_id)
                            
                            # If validator function provided, use it
                            if validator:
                                if validator(text):
                                    print(f"{green}✓ Input received: {text}{reset}")
                                    return text
                                else:
                                    print(f"{yellow}[DEBUG] Input validation failed: {text[:50]}...{reset}")
                                    # Remove from processed if validation failed so it can be retried
                                    processed_messages.discard(message_id)
                            else:
                                print(f"{green}✓ Input received: {text}{reset}")
                                return text
        except Exception as e:
            print(f"{red}[ERROR] Error in wait_for_bot_input: {str(e)}{reset}")
            import traceback
            print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        
        time.sleep(1)  # Check every 1 second for faster response
    
    print(f"{red}[ERROR] Timeout waiting for input after {max_wait} seconds{reset}")
    return None

def send_intro_message(token, chat_id):
    """Send intro message with inline Start button"""
    intro_msg = (
        "🤖 *Instagram Account Creator Bot*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Welcome! This bot helps create Instagram accounts automatically.\n\n"
        "📋 *Features:*\n"
        "• Create 5 accounts from 1 Gmail\n"
        "• Auto Professional ID conversion\n"
        "• Auto Profile Picture upload\n"
        "• OTP verification via bot\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Click the button below to begin:\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "~ DEV @curiositymind"
    )
    
    keyboard = {
        "inline_keyboard": [[{"text": "🚀 Start Creating Accounts", "callback_data": "start_creation"}]]
    }
    
    send_tg_message(token, chat_id, intro_msg, keyboard)

# Track OTP requests to prevent duplicates
_otp_requests = {}

def wait_for_otp_from_bot(token, chat_id, email, account_num, max_wait=300):
    """Wait for OTP from Telegram bot - prevents duplicate requests"""
    global _otp_requests
    
    # Check if OTP was already requested for this account
    request_key = f"{account_num}_{email}"
    if request_key in _otp_requests:
        print(f"{yellow}[INFO] OTP already requested for account #{account_num}, waiting for input...{reset}")
    else:
        # Mark as requested
        _otp_requests[request_key] = True
        prompt = (
            f"🔐 *OTP Request - Account #{account_num}*\n\n"
            f"📧 *Email:* `{email}`\n\n"
            f"📨 OTP has been sent to your email.\n\n"
            f"Please check your inbox and send the OTP code here:\n\n"
            f"⏱️ *Timeout:* 5 minutes"
        )
        send_tg_message(token, chat_id, prompt, force=True)
    
    def is_otp(text):
        # Accept numeric codes (4-8 digits typically)
        return text.isdigit() and 4 <= len(text) <= 8
    
    return wait_for_bot_input(token, chat_id, "", max_wait, validator=is_otp, skip_prompt=True)

def get_local_photo():
    """Get a random local photo for profile picture - returns (photo_data, photo_format, photo_path)"""
    photo_paths = [
        (r"C:\Users\thema\OneDrive\Desktop\INDOMAKER01\photoq1.jpg", "jpg"),
        (r"C:\Users\thema\OneDrive\Desktop\INDOMAKER01\photoq2.png", "png")
    ]
    try:
        photo_path, photo_format = random.choice(photo_paths)
        print(f"{cyan}[DEBUG] Selected photo: {photo_path} (format: {photo_format}){reset}")
        if os.path.exists(photo_path):
            with open(photo_path, 'rb') as f:
                photo_data = f.read()
                print(f"{green}[SUCCESS] Loaded photo: {len(photo_data)} bytes{reset}")
                return (photo_data, photo_format, photo_path)
        else:
            print(f"{red}[ERROR] Photo not found: {photo_path}{reset}")
            return None
    except Exception as e:
        print(f"{red}[ERROR] Failed to read local photo: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return None

def upload_profile_picture(session, headers, photo_bytes, photo_format='jpg'):
    """Upload photo as profile picture using Instagram's API"""
    try:
        print(f"{cyan}[STEP] Uploading Profile Picture...{reset}")
        
        # Refresh CSRF token from logged-in session
        fresh_csrf = None
        try:
            # First try to get from session cookies
            fresh_csrf = session.cookies.get('csrftoken')
            if fresh_csrf:
                headers["x-csrftoken"] = fresh_csrf
                print(f"{green}[DEBUG] CSRF token from session cookies: {fresh_csrf[:20]}...{reset}")
            else:
                # Try visiting Instagram to get fresh token
                csrf_resp = session.get("https://www.instagram.com/", timeout=10, allow_redirects=True)
                fresh_csrf = csrf_resp.cookies.get('csrftoken')
                if fresh_csrf:
                    headers["x-csrftoken"] = fresh_csrf
                    print(f"{green}[DEBUG] CSRF token from home page: {fresh_csrf[:20]}...{reset}")
                else:
                    # Try extracting from HTML
                    try:
                        import re
                        html_content = csrf_resp.text
                        csrf_match = re.search(r'"csrf_token":"([^"]+)"', html_content)
                        if not csrf_match:
                            csrf_match = re.search(r'csrf_token["\']?\s*[:=]\s*["\']([^"\']+)["\']', html_content)
                        if csrf_match:
                            fresh_csrf = csrf_match.group(1)
                            headers["x-csrftoken"] = fresh_csrf
                            print(f"{green}[DEBUG] CSRF token extracted from HTML: {fresh_csrf[:20]}...{reset}")
                    except:
                        pass
            
            if not fresh_csrf:
                print(f"{red}[ERROR] No CSRF token found - cannot proceed{reset}")
                return False
        except Exception as e:
            print(f"{red}[ERROR] Could not refresh CSRF token: {str(e)}{reset}")
            # Try one more time with existing token
            if 'x-csrftoken' in headers and headers['x-csrftoken']:
                print(f"{yellow}[WARNING] Using existing CSRF token{reset}")
            else:
                return False
        
        # Verify we have session cookies
        if 'sessionid' not in session.cookies:
            print(f"{red}[ERROR] No session ID found - not logged in{reset}")
            return False
        
        # Instagram requires multipart form data for profile picture upload
        upload_headers = headers.copy()
        upload_headers.pop("content-type", None)  # Remove content-type for multipart
        upload_headers["referer"] = "https://www.instagram.com/"
        upload_headers["origin"] = "https://www.instagram.com"
        
        # Determine content type
        content_type = 'image/jpeg' if photo_format == 'jpg' else 'image/png'
        filename = f'profile_pic.{photo_format}'
        
        # Create a temporary file-like object
        files = {
            'profile_pic': (filename, photo_bytes, content_type)
        }
        
        # Use the correct endpoint
        upload_url = "https://i.instagram.com/api/v1/accounts/change_profile_picture/"
        
        print(f"{cyan}[DEBUG] Uploading profile picture to: {upload_url}{reset}")
        response = session.post(upload_url, headers=upload_headers, files=files, timeout=30)
        
        print(f"{cyan}[DEBUG] Profile picture upload response status: {response.status_code}{reset}")
        print(f"{cyan}[DEBUG] Profile picture upload response: {response.text[:300]}{reset}")
        
        if response.status_code == 200:
            try:
                response_data = response.json()
                if response_data.get("status") == "ok" or response_data.get("user"):
                    print(f"{green}[SUCCESS] Profile picture uploaded successfully{reset}")
                    return True
                else:
                    print(f"{yellow}[WARNING] Unexpected response: {response_data}{reset}")
            except json.JSONDecodeError:
                # Check for success in text
                if '"status":"ok"' in response.text or '"user":' in response.text:
                    print(f"{green}[SUCCESS] Profile picture uploaded successfully{reset}")
                    return True
                else:
                    print(f"{red}[ERROR] Failed to parse response{reset}")
        
        print(f"{red}[ERROR] Profile picture upload failed with status {response.status_code}{reset}")
        return False
        
    except Exception as e:
        print(f"{red}[ERROR] Error uploading profile picture: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return False

def upload_photo_as_post(session, headers, photo_bytes, photo_format='jpg', caption=""):
    """Upload photo as a post on Instagram"""
    try:
        print(f"{cyan}[STEP] Uploading photo as post...{reset}")
        
        upload_headers = headers.copy()
        upload_headers.pop("content-type", None)
        
        content_type = 'image/jpeg' if photo_format == 'jpg' else 'image/png'
        filename = f'photo.{photo_format}'
        
        # Step 1: Upload photo first
        upload_id = str(int(time.time() * 1000))
        files = {
            'photo': (filename, photo_bytes, content_type)
        }
        
        # Upload photo
        upload_url = "https://www.instagram.com/api/v1/media/upload/"
        upload_response = session.post(upload_url, headers=upload_headers, files=files, timeout=30)
        
        print(f"{cyan}[DEBUG] Photo upload response status: {upload_response.status_code}{reset}")
        print(f"{cyan}[DEBUG] Photo upload response: {upload_response.text[:200]}{reset}")
        
        if upload_response.status_code == 200:
            try:
                upload_data = upload_response.json()
                media_id = upload_data.get("media_id") or upload_data.get("upload_id") or upload_id
            except:
                media_id = upload_id
        else:
            # Try alternative upload method
            print(f"{yellow}[WARNING] Primary upload method failed, trying alternative...{reset}")
            media_id = upload_id
        
        # Step 2: Configure and publish the post
        configure_data = {
            'upload_id': media_id,
            'caption': caption,
            'source_type': 'library',
            'edits': json.dumps({}),
            'extra': json.dumps({}),
            'device': json.dumps({})
        }
        
        configure_url = "https://www.instagram.com/api/v1/media/configure/"
        configure_response = session.post(configure_url, headers=headers, data=configure_data, timeout=30)
        
        print(f"{cyan}[DEBUG] Post configure response status: {configure_response.status_code}{reset}")
        print(f"{cyan}[DEBUG] Post configure response: {configure_response.text[:200]}{reset}")
        
        if configure_response.status_code == 200:
            print(f"{green}[SUCCESS] Photo uploaded as post successfully{reset}")
            return True
        else:
            print(f"{yellow}[WARNING] Post configuration failed: {configure_response.status_code}{reset}")
            return False
    except Exception as e:
        print(f"{red}[ERROR] Error uploading photo as post: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return False

def selenium_setup_account(username, password, full_name, photo_path, account_num, bot_token, chat_Id):
    """Selenium method to login and setup account: profile picture, name, and professional account"""
    if not SELENIUM_AVAILABLE:
        print(f"{red}[ERROR] Selenium not available. Cannot setup account.{reset}")
        return {"success": False, "profile_pic": False, "professional": False, "name_updated": False}
    
    print(f"\n{cyan}{'='*60}{reset}")
    print(f"{cyan}━━━ Selenium Account Setup - Account #{account_num} ━━━{reset}")
    print(f"{cyan}{'='*60}{reset}\n")
    
    send_tg_message(bot_token, chat_Id, 
        f"🔄 *Account #{account_num} - Setting up account with Selenium...*\n\n"
        f"⏳ Logging in and configuring profile...", force=True)
    
    results = {
        "success": False,
        "profile_pic": False,
        "professional": False,
        "name_updated": False
    }
    
    driver = None
    try:
        # Setup Chrome in headless mode
        print(f"{cyan}[STEP] Setting up Selenium WebDriver (headless mode)...{reset}")
        chrome_options = Options()
        chrome_options.add_argument('--headless=new')
        chrome_options.add_argument('--no-sandbox')
        chrome_options.add_argument('--disable-dev-shm-usage')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--window-size=1920,1080')
        chrome_options.add_argument('--disable-blink-features=AutomationControlled')
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.implicitly_wait(10)
        wait = WebDriverWait(driver, 30)
        
        print(f"{green}[SUCCESS] WebDriver initialized{reset}\n")
        
        # ========== STEP 1: LOGIN ==========
        print(f"{cyan}[STEP 1] Logging into Instagram...{reset}")
        driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(3)  # Reduced from 5 to 3
        print(f"{cyan}[DEBUG] Current URL: {driver.current_url}{reset}")
        
        # Enter username
        username_selectors = [
            (By.NAME, "username"),
            (By.XPATH, "//input[@name='username']"),
            (By.XPATH, "//input[@aria-label='Phone number, username, or email']"),
            (By.XPATH, "//input[@type='text']"),
        ]
        
        username_entered = False
        for selector_type, selector_value in username_selectors:
            try:
                username_input = wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                username_input.clear()
                time.sleep(0.3)  # Reduced from 0.5 to 0.3
                username_input.send_keys(username)
                print(f"{green}[SUCCESS] Username entered{reset}")
                username_entered = True
                break
            except Exception as e:
                continue
        
        if not username_entered:
            print(f"{red}[ERROR] Could not enter username{reset}")
            return results
        
        time.sleep(0.5)  # Reduced from 1 to 0.5
        
        # Enter password
        password_selectors = [
            (By.NAME, "password"),
            (By.XPATH, "//input[@name='password']"),
            (By.XPATH, "//input[@aria-label='Password']"),
            (By.XPATH, "//input[@type='password']"),
        ]
        
        password_entered = False
        for selector_type, selector_value in password_selectors:
            try:
                password_input = wait.until(EC.presence_of_element_located((selector_type, selector_value)))
                password_input.clear()
                time.sleep(0.3)  # Reduced from 0.5 to 0.3
                password_input.send_keys(password)
                print(f"{green}[SUCCESS] Password entered{reset}")
                password_entered = True
                break
            except Exception as e:
                continue
        
        if not password_entered:
            print(f"{red}[ERROR] Could not enter password{reset}")
            return results
        
        time.sleep(0.5)  # Reduced from 1 to 0.5
        
        # Click login - Try JavaScript click first (more reliable)
        login_clicked = False
        login_selectors = [
            (By.XPATH, "//button[@type='submit']"),
            (By.XPATH, "//button[contains(text(), 'Log in')]"),
            (By.XPATH, "//button[contains(text(), 'Log In')]"),
            (By.XPATH, "//button[contains(., 'Log')]"),
        ]
        
        # Try JavaScript click first
        try:
            login_btn = driver.execute_script("""
                return Array.from(document.querySelectorAll('button[type="submit"], button')).find(btn => 
                    (btn.textContent.includes('Log in') || btn.textContent.includes('Log In')) 
                    && btn.offsetParent !== null && !btn.disabled
                );
            """)
            if login_btn:
                driver.execute_script("arguments[0].click();", login_btn)
                print(f"{green}[SUCCESS] Login button clicked via JavaScript{reset}")
                login_clicked = True
        except Exception as e:
            pass
        
        # Fallback to regular click
        if not login_clicked:
            for selector_type, selector_value in login_selectors:
                try:
                    login_button = wait.until(EC.element_to_be_clickable((selector_type, selector_value)))
                    driver.execute_script("arguments[0].click();", login_button)
                    print(f"{green}[SUCCESS] Login button clicked{reset}")
                    login_clicked = True
                    break
                except Exception as e:
                    continue
        
        if not login_clicked:
            print(f"{red}[ERROR] Could not click login button{reset}")
            return results
        
        # Wait for login and handle potential dialogs
        print(f"{cyan}[STEP] Waiting for login to complete...{reset}")
        
        # Wait for URL to change from login page (with timeout)
        max_wait_time = 15
        start_time = time.time()
        login_completed = False
        
        while time.time() - start_time < max_wait_time:
            try:
                current_url = driver.current_url.lower()
                
                # Check if we hit a challenge page (security check) - log but continue
                if "challenge" in current_url:
                    print(f"{yellow}[WARNING] Instagram challenge detected: {current_url[:100]}{reset}")
                    print(f"{yellow}[WARNING] Waiting for challenge to complete or timeout...{reset}")
                    # Wait a bit longer for challenge to potentially resolve
                    time.sleep(5)
                    current_url = driver.current_url.lower()
                    # Check again if challenge is still present
                    if "challenge" not in current_url:
                        print(f"{green}[SUCCESS] Challenge resolved, continuing...{reset}")
                        login_completed = True
                        break
                    # If still on challenge, try to continue anyway (user said don't skip)
                    print(f"{yellow}[WARNING] Still on challenge page, will attempt to continue...{reset}")
                    login_completed = True  # Mark as completed to continue with flow
                    break
                
                # If URL changed away from login page and not a challenge, login likely succeeded
                if "accounts/login" not in current_url and "challenge" not in current_url:
                    login_completed = True
                    print(f"{cyan}[DEBUG] URL changed from login page: {current_url}{reset}")
                    break
                
                # Check for error messages (login failed)
                try:
                    error_elements = driver.find_elements(By.XPATH, "//div[contains(text(), 'Sorry') or contains(text(), 'incorrect') or contains(text(), 'error') or contains(text(), 'password')]")
                    if error_elements:
                        error_text = error_elements[0].text[:100]
                        print(f"{red}[ERROR] Login failed with error: {error_text}{reset}")
                        return results
                except:
                    pass
                
                time.sleep(1)  # Check every second
            except Exception as e:
                time.sleep(1)
        
        if not login_completed:
            print(f"{yellow}[WARNING] Login taking longer than expected, continuing...{reset}")
        
        time.sleep(1)  # Reduced from 2 to 1 for faster processing
        
        # Handle "Save Your Login Info" or "Not Now" dialog
        try:
            not_now_selectors = [
                (By.XPATH, "//button[contains(text(), 'Not Now')]"),
                (By.XPATH, "//button[contains(text(), 'Not now')]"),
                (By.XPATH, "//button[contains(., 'Not Now')]"),
                (By.XPATH, "//button[contains(text(), 'Not')]"),
            ]
            for selector_type, selector_value in not_now_selectors:
                try:
                    not_now_btn = driver.find_element(selector_type, selector_value)
                    if not_now_btn.is_displayed():
                        driver.execute_script("arguments[0].click();", not_now_btn)
                        print(f"{green}[SUCCESS] Clicked 'Not Now' on save login dialog{reset}")
                        time.sleep(1)  # Reduced from 2 to 1
                        break
                except:
                    continue
        except:
            pass
        
        # Check if login was successful
        current_url = driver.current_url.lower()
        print(f"{cyan}[DEBUG] After login URL: {current_url}{reset}")
        
        # Check for challenge page - log warning but continue
        if "challenge" in current_url:
            print(f"{yellow}[WARNING] Instagram challenge detected - will attempt to continue{reset}")
            print(f"{yellow}[WARNING] Challenge URL: {current_url[:150]}{reset}")
            # Don't return - continue with Selenium setup as requested
        
        # Check for login page (failed)
        if "login" in current_url and "challenge" not in current_url:
            print(f"{red}[ERROR] Login failed - still on login page{reset}")
            return results
        
        # Check for successful login indicators
        login_success = False
        try:
            home_indicators = driver.find_elements(By.XPATH, "//svg[@aria-label='Home'] | //a[contains(@href, '/direct/')] | //a[contains(@href, '/explore/')]")
            if home_indicators:
                login_success = True
                print(f"{cyan}[DEBUG] Found home feed indicators{reset}")
        except:
            pass
        
        # If URL changed and not on login page, consider it success
        if not login_success and "accounts/login" not in current_url:
            login_success = True
        
        if not login_success:
            print(f"{red}[ERROR] Login verification failed{reset}")
            return results
        
        print(f"{green}[SUCCESS] Login successful!{reset}\n")
        time.sleep(1)  # Reduced from 2 to 1
        
        # ========== STEP 2: UPDATE NAME ==========
        print(f"\n{cyan}[STEP 2] Updating profile name...{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"🔄 *Account #{account_num} - Updating Name...*", force=True)
        try:
            driver.get(f"https://www.instagram.com/accounts/edit/")
            time.sleep(3)  # Reduced from 5 to 3
            print(f"{cyan}[DEBUG] On edit profile page{reset}")
            print(f"{cyan}[DEBUG] Current URL: {driver.current_url}{reset}")
            
            # Find name input field - Try multiple strategies
            name_updated = False
            name_input = None
            
            # Strategy 1: Try JavaScript to find name input
            try:
                name_input = driver.execute_script("""
                    // Try to find input by various attributes
                    var inputs = document.querySelectorAll('input[type="text"], input');
                    for (var i = 0; i < inputs.length; i++) {
                        var input = inputs[i];
                        var name = input.name || '';
                        var id = input.id || '';
                        var placeholder = input.placeholder || '';
                        var ariaLabel = input.getAttribute('aria-label') || '';
                        
                        if (name.includes('name') || name.includes('Name') || 
                            id.includes('name') || id.includes('Name') || id.includes('pepName') ||
                            placeholder.toLowerCase().includes('name') ||
                            ariaLabel.toLowerCase().includes('name')) {
                            return input;
                        }
                    }
                    // If not found, try first text input that's not username/email
                    for (var i = 0; i < inputs.length; i++) {
                        var input = inputs[i];
                        var name = input.name || '';
                        var id = input.id || '';
                        if (input.type === 'text' && 
                            !name.includes('username') && !name.includes('email') && 
                            !id.includes('username') && !id.includes('email') &&
                            input.offsetParent !== null) {
                            return input;
                        }
                    }
                    return null;
                """)
                if name_input:
                    print(f"{cyan}[DEBUG] Found name input via JavaScript{reset}")
            except Exception as e:
                print(f"{yellow}[DEBUG] JavaScript name finder failed: {str(e)[:50]}{reset}")
            
            # Strategy 2: Try XPath selectors if JavaScript didn't find it
            if not name_input:
                name_selectors = [
                    (By.XPATH, "//input[@name='first_name']"),
                    (By.XPATH, "//input[@id='pepName']"),
                    (By.XPATH, "//input[contains(@aria-label, 'Name')]"),
                    (By.XPATH, "//input[contains(@placeholder, 'Name')]"),
                    (By.XPATH, "//input[@type='text' and not(@name='username') and not(@name='email')]"),
                    (By.XPATH, "//input[contains(@name, 'name')]"),
                    (By.CSS_SELECTOR, "input[name='first_name']"),
                    (By.CSS_SELECTOR, "input#pepName"),
                ]
                
                for selector_type, selector_value in name_selectors:
                    try:
                        name_input = wait.until(EC.presence_of_element_located((selector_type, selector_value)), timeout=5)
                        print(f"{cyan}[DEBUG] Found name input using: {selector_value}{reset}")
                        break
                    except Exception as e:
                        continue
            
            # Strategy 3: Try to find by label text
            if not name_input:
                try:
                    labels = driver.find_elements(By.XPATH, "//label[contains(text(), 'Name') or contains(text(), 'name')]")
                    for label in labels:
                        try:
                            label_for = label.get_attribute('for')
                            if label_for:
                                name_input = driver.find_element(By.ID, label_for)
                                print(f"{cyan}[DEBUG] Found name input via label{reset}")
                                break
                        except:
                            continue
                except:
                    pass
            
            # Strategy 4: Get all inputs and find the first text input that's likely the name
            if not name_input:
                try:
                    all_inputs = driver.find_elements(By.XPATH, "//input[@type='text']")
                    for inp in all_inputs:
                        try:
                            inp_name = inp.get_attribute('name') or ''
                            inp_id = inp.get_attribute('id') or ''
                            if inp.is_displayed() and inp.is_enabled():
                                # Skip username/email fields
                                if 'username' not in inp_name.lower() and 'email' not in inp_name.lower() and \
                                   'username' not in inp_id.lower() and 'email' not in inp_id.lower():
                                    name_input = inp
                                    print(f"{cyan}[DEBUG] Found name input by filtering text inputs{reset}")
                                    break
                        except:
                            continue
                except:
                    pass
            
            # If we found the input, update it
            if name_input:
                try:
                    # Use JavaScript to set value (more reliable)
                    driver.execute_script("arguments[0].value = arguments[1];", name_input, full_name)
                    driver.execute_script("arguments[0].dispatchEvent(new Event('input', { bubbles: true }));", name_input)
                    driver.execute_script("arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", name_input)
                    print(f"{green}[SUCCESS] Name entered via JavaScript: {full_name}{reset}")
                    name_updated = True
                except:
                    # Fallback to send_keys
                    try:
                        name_input.clear()
                        time.sleep(0.3)  # Reduced from 0.5 to 0.3
                        name_input.send_keys(full_name)
                        print(f"{green}[SUCCESS] Name entered: {full_name}{reset}")
                        name_updated = True
                    except Exception as e:
                        print(f"{yellow}[WARNING] Could not enter name: {str(e)[:50]}{reset}")
            else:
                print(f"{yellow}[WARNING] Could not find name input field{reset}")
                # Debug: Print all inputs on page
                try:
                    all_inputs = driver.find_elements(By.XPATH, "//input")
                    print(f"{cyan}[DEBUG] Found {len(all_inputs)} input(s) on page{reset}")
                    for idx, inp in enumerate(all_inputs[:5]):  # Show first 5
                        try:
                            inp_name = inp.get_attribute('name') or 'N/A'
                            inp_id = inp.get_attribute('id') or 'N/A'
                            inp_type = inp.get_attribute('type') or 'N/A'
                            print(f"{cyan}[DEBUG] Input {idx+1}: name='{inp_name}', id='{inp_id}', type='{inp_type}'{reset}")
                        except:
                            pass
                except:
                    pass
            
            if name_updated:
                # Save changes
                save_selectors = [
                    (By.XPATH, "//button[contains(text(), 'Submit')]"),
                    (By.XPATH, "//button[contains(text(), 'Save')]"),
                    (By.XPATH, "//button[@type='submit']"),
                    (By.XPATH, "//div[@role='button' and contains(text(), 'Submit')]"),
                    (By.XPATH, "//button[contains(., 'Submit')]"),
                ]
                
                save_clicked = False
                # Try JavaScript first
                try:
                    save_button = driver.execute_script("""
                        return Array.from(document.querySelectorAll('button')).find(btn => 
                            (btn.textContent.includes('Submit') || btn.textContent.includes('Save')) 
                            && btn.offsetParent !== null && !btn.disabled
                        );
                    """)
                    if save_button:
                        driver.execute_script("arguments[0].click();", save_button)
                        print(f"{green}[SUCCESS] Save button clicked via JavaScript{reset}")
                        time.sleep(1)  # Reduced from 2 to 1
                        results["name_updated"] = True
                        save_clicked = True
                except:
                    pass
                
                # Fallback to XPath
                if not save_clicked:
                    for selector_type, selector_value in save_selectors:
                        try:
                            save_button = wait.until(EC.element_to_be_clickable((selector_type, selector_value)), timeout=5)
                            if save_button.is_displayed() and save_button.is_enabled():
                                driver.execute_script("arguments[0].click();", save_button)
                                print(f"{green}[SUCCESS] Name saved{reset}")
                                time.sleep(1)  # Reduced from 2 to 1
                                results["name_updated"] = True
                                save_clicked = True
                                break
                        except:
                            continue
                
                if not save_clicked:
                    print(f"{yellow}[WARNING] Could not find/save name button{reset}")
        except Exception as e:
            print(f"{yellow}[WARNING] Could not update name via Selenium: {str(e)}{reset}")
            import traceback
            print(f"{yellow}[DEBUG] {traceback.format_exc()[:200]}{reset}")
        
        # ========== STEP 3: UPLOAD PROFILE PICTURE ==========
        print(f"\n{cyan}[STEP 3] Uploading profile picture...{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"🔄 *Account #{account_num} - Uploading Profile Picture...*", force=True)
        try:
            driver.get(f"https://www.instagram.com/accounts/edit/")
            time.sleep(3)  # Reduced from 4 to 3
            print(f"{cyan}[DEBUG] On edit profile page{reset}")
            
            # Find file input for profile picture
            file_inputs = driver.find_elements(By.XPATH, "//input[@type='file']")
            print(f"{cyan}[DEBUG] Found {len(file_inputs)} file input(s){reset}")
            
            if file_inputs:
                try:
                    # Try first file input (usually profile picture)
                    file_inputs[0].send_keys(photo_path)
                    print(f"{green}[SUCCESS] File sent to input: {photo_path}{reset}")
                    time.sleep(4)  # Reduced from 6 to 4
                    print(f"{green}[SUCCESS] Profile picture upload initiated{reset}")
                    results["profile_pic"] = True
                except Exception as e:
                    print(f"{red}[ERROR] Could not upload profile picture: {str(e)}{reset}")
            else:
                print(f"{yellow}[WARNING] No file input found for profile picture{reset}")
        except Exception as e:
            print(f"{red}[ERROR] Profile picture upload failed: {str(e)}{reset}")
        
        # ========== STEP 4: CONVERT TO PROFESSIONAL ==========
        print(f"\n{cyan}[STEP 4] Converting to Professional Creator Account...{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"🔄 *Account #{account_num} - Converting to Professional Account...*", force=True)
        try:
            # Go directly to professional account conversion URL
            professional_url = "https://www.instagram.com/accounts/convert_to_professional_account/"
            print(f"{cyan}[STEP] Navigating to: {professional_url}{reset}")
            driver.get(professional_url)
            time.sleep(1.5)  # Reduced from 2 to 1.5
            print(f"{cyan}[DEBUG] Current URL: {driver.current_url}{reset}")
            
            # Step 1: Select Creator - Use JavaScript first for speed
            print(f"{cyan}[STEP] Selecting Creator option...{reset}")
            creator_selected = False
            
            # Try JavaScript first (faster)
            try:
                creator_btn = driver.execute_script("""
                    return Array.from(document.querySelectorAll('button, div[role="button"]')).find(btn => 
                        btn.textContent.includes('Creator') && btn.offsetParent !== null
                    );
                """)
                if creator_btn:
                    driver.execute_script("arguments[0].click();", creator_btn)
                    print(f"{green}[SUCCESS] Creator selected via JavaScript{reset}")
                    time.sleep(1.5)  # Reduced from 2 to 1.5
                    creator_selected = True
            except:
                pass
            
            # Fallback to XPath if JavaScript failed
            if not creator_selected:
                creator_selectors = [
                    (By.XPATH, "//button[contains(text(), 'Creator')]"),
                    (By.XPATH, "//div[@role='button' and contains(., 'Creator')]"),
                    (By.XPATH, "//button[contains(., 'Creator')]")
                ]
                
                for cs_type, cs_value in creator_selectors:
                    try:
                        creator_btn = wait.until(EC.element_to_be_clickable((cs_type, cs_value)))
                        if creator_btn.is_displayed():
                            creator_btn.click()
                            print(f"{green}[SUCCESS] Creator option selected{reset}")
                            time.sleep(1.5)  # Reduced from 2 to 1.5
                            creator_selected = True
                            break
                    except:
                        continue
            
            if not creator_selected:
                print(f"{red}[ERROR] Could not select Creator option{reset}")
            else:
                # Step 2: Click Next (first time) - Use JavaScript for speed
                print(f"{cyan}[STEP] Clicking Next (step 1)...{reset}")
                next_clicked = False
                
                try:
                    next_btn = driver.execute_script("""
                        return Array.from(document.querySelectorAll('button')).find(btn => 
                            btn.textContent.includes('Next') && btn.offsetParent !== null && !btn.disabled
                        );
                    """)
                    if next_btn:
                        driver.execute_script("arguments[0].click();", next_btn)
                        print(f"{green}[SUCCESS] First Next clicked via JavaScript{reset}")
                        time.sleep(1.5)  # Reduced from 2 to 1.5
                        next_clicked = True
                except:
                    pass
                
                if not next_clicked:
                    next_selectors = [
                        (By.XPATH, "//button[contains(text(), 'Next')]"),
                        (By.XPATH, "//button[contains(., 'Next')]")
                    ]
                    for next_selector_type, next_selector_value in next_selectors:
                        try:
                            next_btn = wait.until(EC.element_to_be_clickable((next_selector_type, next_selector_value)))
                            if next_btn.is_displayed() and next_btn.is_enabled():
                                next_btn.click()
                                print(f"{green}[SUCCESS] First Next button clicked{reset}")
                                time.sleep(1.5)  # Reduced from 2 to 1.5
                                next_clicked = True
                                break
                        except:
                            continue
                
                # Step 3: Click Next again (second time) - Use JavaScript for speed
                if next_clicked:
                    print(f"{cyan}[STEP] Clicking Next (step 2)...{reset}")
                    next2_clicked = False
                    
                    try:
                        next_btn2 = driver.execute_script("""
                            return Array.from(document.querySelectorAll('button')).find(btn => 
                                btn.textContent.includes('Next') && btn.offsetParent !== null && !btn.disabled
                            );
                        """)
                        if next_btn2:
                            driver.execute_script("arguments[0].click();", next_btn2)
                            print(f"{green}[SUCCESS] Second Next clicked via JavaScript{reset}")
                            time.sleep(1.5)  # Reduced from 2 to 1.5
                            next2_clicked = True
                    except:
                        pass
                    
                    if not next2_clicked:
                        for next_selector_type, next_selector_value in next_selectors:
                            try:
                                next_btn2 = wait.until(EC.element_to_be_clickable((next_selector_type, next_selector_value)))
                                if next_btn2.is_displayed() and next_btn2.is_enabled():
                                    next_btn2.click()
                                    print(f"{green}[SUCCESS] Second Next button clicked{reset}")
                                    time.sleep(1.5)  # Reduced from 2 to 1.5
                                    next2_clicked = True
                                    break
                            except:
                                continue
                    
                    # Step 4: Select Category - Use JavaScript for speed
                    if next2_clicked:
                        print(f"{cyan}[STEP] Selecting category...{reset}")
                        category_selected = False
                        
                        try:
                            category_btn = driver.execute_script("""
                                return Array.from(document.querySelectorAll('div[role="button"], button[role="button"]'))
                                    .find(btn => btn.offsetParent !== null);
                            """)
                            if category_btn:
                                driver.execute_script("arguments[0].click();", category_btn)
                                print(f"{green}[SUCCESS] Category selected via JavaScript{reset}")
                                time.sleep(1)
                                category_selected = True
                        except:
                            pass
                        
                        if not category_selected:
                            category_selectors = [
                                (By.XPATH, "//div[@role='button']"),
                                (By.XPATH, "//button[@role='button']")
                            ]
                            for cat_selector_type, cat_selector_value in category_selectors:
                                try:
                                    category_buttons = driver.find_elements(cat_selector_type, cat_selector_value)
                                    if category_buttons and len(category_buttons) > 0:
                                        category_buttons[0].click()
                                        print(f"{green}[SUCCESS] Category selected{reset}")
                                        time.sleep(1)
                                        category_selected = True
                                        break
                                except:
                                    continue
                        
                        # Step 5: Click Done (first time) - Use JavaScript for speed
                        if category_selected:
                            print(f"{cyan}[STEP] Clicking Done (first time)...{reset}")
                            done_clicked = False
                            
                            try:
                                done_btn = driver.execute_script("""
                                    return Array.from(document.querySelectorAll('button')).find(btn => 
                                        btn.textContent.includes('Done') && btn.offsetParent !== null && !btn.disabled
                                    );
                                """)
                                if done_btn:
                                    driver.execute_script("arguments[0].click();", done_btn)
                                    print(f"{green}[SUCCESS] Done clicked via JavaScript{reset}")
                                    time.sleep(1.5)  # Reduced from 2 to 1.5
                                    done_clicked = True
                            except:
                                pass
                            
                            if not done_clicked:
                                done_selectors = [
                                    (By.XPATH, "//button[contains(text(), 'Done')]"),
                                    (By.XPATH, "//button[contains(., 'Done')]")
                                ]
                                for done_selector_type, done_selector_value in done_selectors:
                                    try:
                                        done_btn = wait.until(EC.element_to_be_clickable((done_selector_type, done_selector_value)))
                                        if done_btn.is_displayed() and done_btn.is_enabled():
                                            done_btn.click()
                                            print(f"{green}[SUCCESS] Done button clicked{reset}")
                                            time.sleep(1.5)  # Reduced from 2 to 1.5
                                            done_clicked = True
                                            break
                                    except:
                                        continue
                            
                            # Step 6: Click Continue (after first Done)
                            if done_clicked:
                                print(f"{cyan}[STEP] Clicking Continue...{reset}")
                                continue_clicked = False
                                
                                try:
                                    continue_btn = driver.execute_script("""
                                        return Array.from(document.querySelectorAll('button')).find(btn => 
                                            (btn.textContent.includes('Continue') || btn.textContent.includes('continue')) 
                                            && btn.offsetParent !== null && !btn.disabled
                                        );
                                    """)
                                    if continue_btn:
                                        driver.execute_script("arguments[0].click();", continue_btn)
                                        print(f"{green}[SUCCESS] Continue clicked via JavaScript{reset}")
                                        time.sleep(1.5)  # Reduced from 2 to 1.5
                                        continue_clicked = True
                                except:
                                    pass
                                
                                if not continue_clicked:
                                    continue_selectors = [
                                        (By.XPATH, "//button[contains(text(), 'Continue')]"),
                                        (By.XPATH, "//button[contains(., 'Continue')]"),
                                        (By.XPATH, "//button[contains(., 'continue')]")
                                    ]
                                    for continue_selector_type, continue_selector_value in continue_selectors:
                                        try:
                                            continue_btn = wait.until(EC.element_to_be_clickable((continue_selector_type, continue_selector_value)))
                                            if continue_btn.is_displayed() and continue_btn.is_enabled():
                                                continue_btn.click()
                                                print(f"{green}[SUCCESS] Continue button clicked{reset}")
                                                time.sleep(1.5)  # Reduced from 2 to 1.5
                                                continue_clicked = True
                                                break
                                        except:
                                            continue
                                
                                # Step 7: Click Done (second time) - Use JavaScript for speed
                                if continue_clicked:
                                    print(f"{cyan}[STEP] Clicking Done (second time)...{reset}")
                                    done2_clicked = False
                                    
                                    try:
                                        done_btn2 = driver.execute_script("""
                                            return Array.from(document.querySelectorAll('button')).find(btn => 
                                                btn.textContent.includes('Done') && btn.offsetParent !== null && !btn.disabled
                                            );
                                        """)
                                        if done_btn2:
                                            driver.execute_script("arguments[0].click();", done_btn2)
                                            print(f"{green}[SUCCESS] Done (second time) clicked via JavaScript{reset}")
                                            time.sleep(1)
                                            done2_clicked = True
                                            results["professional"] = True
                                    except:
                                        pass
                                    
                                    if not done2_clicked:
                                        done2_selectors = [
                                            (By.XPATH, "//button[contains(text(), 'Done')]"),
                                            (By.XPATH, "//button[contains(., 'Done')]")
                                        ]
                                        for done2_selector_type, done2_selector_value in done2_selectors:
                                            try:
                                                done_btn2 = wait.until(EC.element_to_be_clickable((done2_selector_type, done2_selector_value)))
                                                if done_btn2.is_displayed() and done_btn2.is_enabled():
                                                    done_btn2.click()
                                                    print(f"{green}[SUCCESS] Done (second time) button clicked{reset}")
                                                    time.sleep(1)
                                                    results["professional"] = True
                                                    break
                                            except:
                                                continue
                                    
                                    if results["professional"]:
                                        print(f"{green}[SUCCESS] Professional conversion completed successfully!{reset}")
                                else:
                                    print(f"{yellow}[WARNING] Could not click Continue button{reset}")
                            else:
                                print(f"{yellow}[WARNING] Could not click first Done button{reset}")
                        else:
                            print(f"{yellow}[WARNING] Could not select category{reset}")
                    else:
                        print(f"{yellow}[WARNING] Could not click second Next button{reset}")
                else:
                    print(f"{yellow}[WARNING] Could not click first Next button{reset}")
        except Exception as e:
            print(f"{red}[ERROR] Professional conversion failed: {str(e)}{reset}")
            import traceback
            print(f"{red}[TRACEBACK]{reset}")
            print(traceback.format_exc()[:500])
        
        # Set overall success
        results["success"] = results["profile_pic"] and results["professional"] and results["name_updated"]
        
        if results["success"]:
            print(f"\n{green}[SUCCESS] Selenium account setup completed successfully!{reset}\n")
        else:
            print(f"\n{yellow}[WARNING] Some steps failed during Selenium setup{reset}\n")
        
        return results
        
    except Exception as e:
        print(f"{red}[ERROR] Selenium setup error: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return results
    finally:
        if driver:
            try:
                driver.quit()
                print(f"{green}[SUCCESS] WebDriver closed{reset}")
            except:
                pass

def convert_to_professional_id(session, headers, user_id):
    """Convert account to Creator Professional account with category selection"""
    try:
        print(f"{cyan}[STEP] Converting to Professional Creator Account...{reset}")
        
        # Wait a bit after account creation
        time.sleep(3)
        
        # Step 1: Get account info to extract user ID if not provided
        if not user_id:
            print(f"{cyan}[DEBUG] Getting user info...{reset}")
            try:
                user_info = session.get("https://www.instagram.com/api/v1/accounts/current_user/", headers=headers, timeout=15)
                if user_info.status_code == 200:
                    user_data = user_info.json()
                    user_id = user_data.get("user", {}).get("pk")
                    print(f"{green}[DEBUG] User ID extracted: {user_id}{reset}")
            except Exception as e:
                print(f"{yellow}[WARNING] Could not get user info: {str(e)}{reset}")
        
        if not user_id:
            print(f"{red}[ERROR] Could not extract user ID{reset}")
            return None
        
        # Refresh CSRF token from logged-in session
        fresh_csrf = None
        try:
            # First try to get from session cookies
            fresh_csrf = session.cookies.get('csrftoken')
            if fresh_csrf:
                headers["x-csrftoken"] = fresh_csrf
                print(f"{green}[DEBUG] CSRF token from session cookies: {fresh_csrf[:20]}...{reset}")
            else:
                # Try visiting Instagram to get fresh token
                csrf_resp = session.get("https://www.instagram.com/", timeout=10, allow_redirects=True)
                fresh_csrf = csrf_resp.cookies.get('csrftoken')
                if fresh_csrf:
                    headers["x-csrftoken"] = fresh_csrf
                    print(f"{green}[DEBUG] CSRF token from home page: {fresh_csrf[:20]}...{reset}")
                else:
                    # Try extracting from HTML
                    try:
                        import re
                        html_content = csrf_resp.text
                        csrf_match = re.search(r'"csrf_token":"([^"]+)"', html_content)
                        if not csrf_match:
                            csrf_match = re.search(r'csrf_token["\']?\s*[:=]\s*["\']([^"\']+)["\']', html_content)
                        if csrf_match:
                            fresh_csrf = csrf_match.group(1)
                            headers["x-csrftoken"] = fresh_csrf
                            print(f"{green}[DEBUG] CSRF token extracted from HTML: {fresh_csrf[:20]}...{reset}")
                    except:
                        pass
            
            if not fresh_csrf:
                print(f"{red}[ERROR] No CSRF token found - cannot proceed{reset}")
                return user_id
        except Exception as e:
            print(f"{red}[ERROR] Could not refresh CSRF token: {str(e)}{reset}")
            # Try one more time with existing token
            if 'x-csrftoken' in headers and headers['x-csrftoken']:
                print(f"{yellow}[WARNING] Using existing CSRF token{reset}")
            else:
                return user_id
        
        # Verify we have session cookies
        if 'sessionid' not in session.cookies:
            print(f"{red}[ERROR] No session ID found - not logged in{reset}")
            return user_id
        
        # Step 2: Convert to professional account (Creator type)
        print(f"{cyan}[DEBUG] Converting to Creator account...{reset}")
        
        # Instagram categories for Creator accounts
        categories = [
            "ARTIST", "CONTENT_CREATOR", "ENTERTAINER", "INFLUENCER", 
            "MUSICIAN", "PHOTOGRAPHER", "WRITER", "COMEDIAN", "FITNESS",
            "FOOD", "TRAVEL", "FASHION", "BEAUTY", "TECH", "GAMING"
        ]
        selected_category = random.choice(categories)
        print(f"{cyan}[DEBUG] Selected category: {selected_category}{reset}")
        
        # Try conversion - Instagram may require different endpoints or may not support API conversion
        # Note: Professional conversion might require manual setup or different API
        conversion_data = {
            "entry_point": "profile",
            "surface": "profile",
            "account_type": "CREATOR",
            "category": selected_category
        }
        
        # Use the internal API endpoint
        convert_url = "https://i.instagram.com/api/v1/accounts/set_contact_point_prefill/"
        
        # Alternative: Try to set business info directly
        try:
            print(f"{cyan}[DEBUG] Attempting professional conversion...{reset}")
            convert_res = session.post(
                convert_url,
                headers=headers,
                data=conversion_data,
                timeout=20
            )
            
            print(f"{cyan}[DEBUG] Convert response status: {convert_res.status_code}{reset}")
            print(f"{cyan}[DEBUG] Convert response: {convert_res.text[:400]}{reset}")
            
            # Note: Instagram may not allow API-based professional conversion
            # This might require manual setup through the app
            if convert_res.status_code == 200:
                try:
                    response_data = convert_res.json()
                    if response_data.get("status") == "ok":
                        print(f"{green}[SUCCESS] Professional conversion initiated{reset}")
                        return user_id
                except:
                    pass
            
            # If API conversion doesn't work, return user_id (account is created but not professional)
            print(f"{yellow}[WARNING] Professional conversion via API may not be supported{reset}")
            print(f"{yellow}[INFO] Account created successfully but professional setup may require manual configuration{reset}")
            return user_id
            
        except Exception as e:
            print(f"{yellow}[WARNING] Professional conversion error: {str(e)}{reset}")
            return user_id
        
        # Note: Instagram's professional account conversion via API is restricted
        # The account is created successfully, but professional conversion typically
        # requires manual setup through the Instagram app or may need special API access
        print(f"{yellow}[INFO] Professional conversion via API is limited by Instagram{reset}")
        print(f"{yellow}[INFO] Account created successfully. Professional setup may require manual configuration.{reset}")
        return user_id
        
    except Exception as e:
        print(f"{red}[ERROR] Error converting to professional: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return user_id

def update_profile_info(session, headers, full_name, bio):
    """Update profile name and bio"""
    try:
        print(f"{cyan}[STEP] Updating profile name and bio...{reset}")
        print(f"{cyan}[DEBUG] Name: {full_name}, Bio: {bio}{reset}")
        
        # Refresh CSRF token from logged-in session
        fresh_csrf = None
        try:
            # First try to get from session cookies
            fresh_csrf = session.cookies.get('csrftoken')
            if fresh_csrf:
                headers["x-csrftoken"] = fresh_csrf
                print(f"{green}[DEBUG] CSRF token from session cookies: {fresh_csrf[:20]}...{reset}")
            else:
                # Try visiting Instagram to get fresh token
                csrf_resp = session.get("https://www.instagram.com/", timeout=10, allow_redirects=True)
                fresh_csrf = csrf_resp.cookies.get('csrftoken')
                if fresh_csrf:
                    headers["x-csrftoken"] = fresh_csrf
                    print(f"{green}[DEBUG] CSRF token from home page: {fresh_csrf[:20]}...{reset}")
                else:
                    # Try extracting from HTML
                    try:
                        import re
                        html_content = csrf_resp.text
                        csrf_match = re.search(r'"csrf_token":"([^"]+)"', html_content)
                        if not csrf_match:
                            csrf_match = re.search(r'csrf_token["\']?\s*[:=]\s*["\']([^"\']+)["\']', html_content)
                        if csrf_match:
                            fresh_csrf = csrf_match.group(1)
                            headers["x-csrftoken"] = fresh_csrf
                            print(f"{green}[DEBUG] CSRF token extracted from HTML: {fresh_csrf[:20]}...{reset}")
                    except:
                        pass
            
            if not fresh_csrf:
                print(f"{red}[ERROR] No CSRF token found - cannot proceed{reset}")
                return False
        except Exception as e:
            print(f"{red}[ERROR] Could not refresh CSRF token: {str(e)}{reset}")
            # Try one more time with existing token
            if 'x-csrftoken' in headers and headers['x-csrftoken']:
                print(f"{yellow}[WARNING] Using existing CSRF token{reset}")
            else:
                return False
        
        # Verify we have session cookies
        if 'sessionid' not in session.cookies:
            print(f"{red}[ERROR] No session ID found - not logged in{reset}")
            return False
        
        # Use the correct endpoint for profile update
        update_url = "https://i.instagram.com/api/v1/accounts/edit_profile/"
        
        update_data = {
            "first_name": full_name,
            "biography": bio,
            "external_url": "",
            "phone_number": ""
        }
        
        # Ensure headers are correct
        update_headers = headers.copy()
        update_headers["referer"] = "https://www.instagram.com/"
        update_headers["origin"] = "https://www.instagram.com"
        
        print(f"{cyan}[DEBUG] Attempting profile update...{reset}")
        update_res = session.post(update_url, headers=update_headers, data=update_data, timeout=15)
        
        print(f"{cyan}[DEBUG] Profile update response status: {update_res.status_code}{reset}")
        print(f"{cyan}[DEBUG] Profile update response (first 500 chars): {update_res.text[:500]}{reset}")
        
        if update_res.status_code == 200:
            try:
                response_data = update_res.json()
                if response_data.get("status") == "ok" or response_data.get("user"):
                    print(f"{green}[SUCCESS] Profile name and bio updated successfully{reset}")
                    return True
                else:
                    print(f"{yellow}[WARNING] Profile update response: {response_data}{reset}")
            except json.JSONDecodeError:
                # Check if response is HTML (means not logged in)
                if "<!DOCTYPE html>" in update_res.text or "<html" in update_res.text:
                    print(f"{red}[ERROR] Received HTML response - session may have expired{reset}")
                    return False
                # Check for success in text
                if '"status":"ok"' in update_res.text or '"user":' in update_res.text:
                    print(f"{green}[SUCCESS] Profile name and bio updated{reset}")
                    return True
        
        print(f"{red}[ERROR] Profile update failed with status {update_res.status_code}{reset}")
        return False
        
    except Exception as e:
        print(f"{red}[ERROR] Error updating profile: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        return False

def create_single_account(session, bot_token, chat_Id, target_email, account_num):
    """Create a single Instagram account with all steps"""
    print(f"\n{cyan}{'='*60}{reset}")
    print(f"{cyan}━━━ Creating Account #{account_num}/5 ━━━{reset}")
    print(f"{cyan}{'='*60}{reset}\n")
    
    # Send status to bot (only once)
    status_msg = (
        f"🔄 *Account #{account_num}/5 - In Progress*\n\n"
        f"📧 *Email:* `{target_email}`\n"
        f"⏳ Initializing session..."
    )
    send_tg_message(bot_token, chat_Id, status_msg)
    
    ua = generate_user_agent(os='android')
    
    # Capture "Trust Cookies" - Fresh session for each account
    try:
        init = session.get("https://www.instagram.com/accounts/emailsignup/", timeout=15)
        csrf = init.cookies.get('csrftoken')
        mid = init.cookies.get('mid')
        
        if not csrf:
            print(f"{red}[ERROR] Failed to get CSRF token{reset}")
            send_tg_message(bot_token, chat_Id, f"❌ *Account #{account_num} Failed*\n\n⚠️ Session initialization failed.")
            return False
    except Exception as e:
        print(f"{red}[ERROR] Network Error: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        send_tg_message(bot_token, chat_Id, f"❌ *Account #{account_num} Failed*\n\n⚠️ Network error during initialization.")
        return False

    print(f"{green}[SUCCESS] Session initialized{reset}")
    
    username = generate_good_username()
    password = generate_strong_password()
    full_name = generate_random_name()
    bio = generate_random_bio()
    
    print(f"{cyan}[INFO] Generated credentials:{reset}")
    print(f"{cyan}  Username: {username}{reset}")
    print(f"{cyan}  Name: {full_name}{reset}")
    print(f"{cyan}  Bio: {bio}{reset}")
    
    heads = {
        "authority": "www.instagram.com",
        "accept": "*/*",
        "accept-language": "en-US,en;q=0.9",
        "content-type": "application/x-www-form-urlencoded",
        "origin": "https://www.instagram.com",
        "referer": "https://www.instagram.com/accounts/emailsignup/",
        "user-agent": ua,
        "x-csrftoken": csrf,
        "x-ig-app-id": "936619743392459",
        "x-requested-with": "XMLHttpRequest"
    }

    # Step 1: Age Check
    print(f"{cyan}[STEP] Performing age check...{reset}")
    try:
        age_res = session.post("https://www.instagram.com/api/v1/web/consent/check_age_eligibility/", 
                     headers=heads, data={"day": "12", "month": "8", "year": "1997"}, timeout=10)
        print(f"{green}[SUCCESS] Age check completed{reset}")
    except Exception as e:
        print(f"{yellow}[WARNING] Age check error: {str(e)}{reset}")

    # Step 2: Send OTP - Fresh request for each account
    print(f"{cyan}[STEP] Sending OTP to email...{reset}")
    device_id = str(uuid.uuid4())
    print(f"{cyan}[DEBUG] Device ID: {device_id}{reset}")
    
    try:
        res_v = session.post('https://www.instagram.com/api/v1/accounts/send_verify_email/', 
                             headers=heads, data={"device_id": device_id, "email": target_email}, timeout=15)
        
        print(f"{cyan}[DEBUG] OTP send response status: {res_v.status_code}{reset}")
        print(f"{cyan}[DEBUG] OTP send response: {res_v.text[:200]}{reset}")
        
        response_text = res_v.text.lower()
        
        if "email_sent" not in response_text and "ok" not in response_text:
            error_msg = res_v.text[:200] if len(res_v.text) > 200 else res_v.text
            print(f"{red}[ERROR] OTP Send Failed: {error_msg}{reset}")
            send_tg_message(bot_token, chat_Id, 
                f"❌ *Account #{account_num} Failed*\n\n"
                f"📧 Email: `{target_email}`\n\n"
                f"⚠️ Could not send OTP.\n"
                f"Error: `{error_msg[:100]}`")
            return False
    except Exception as e:
        print(f"{red}[ERROR] Error sending OTP: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        send_tg_message(bot_token, chat_Id, f"❌ *Account #{account_num} Failed*\n\n⚠️ Network error while sending OTP.")
        return False

    print(f"{green}[SUCCESS] OTP sent to {target_email}{reset}")
    
    # Step 3: Get OTP from Telegram Bot
    print(f"{cyan}[STEP] Waiting for OTP from Telegram bot...{reset}")
    otp = wait_for_otp_from_bot(bot_token, chat_Id, target_email, account_num)
    
    if not otp:
        print(f"{red}[ERROR] OTP not received. Skipping account...{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"❌ *Account #{account_num} Failed*\n\n"
            f"📧 Email: `{target_email}`\n\n"
            f"⚠️ OTP timeout (5 minutes)")
        return False

    # Step 4: Verify OTP - Use the OTP immediately after receiving
    print(f"{cyan}[STEP] Verifying OTP: {otp}{reset}")
    signup_code = None
    
    try:
        # Verify OTP
        verify_data = {
            "code": otp,
            "device_id": device_id,
            "email": target_email
        }
        
        res_c = session.post("https://www.instagram.com/api/v1/accounts/check_confirmation_code/", 
                             headers=heads, data=verify_data, timeout=15)
        
        # Update CSRF token from response cookies
        new_csrf = res_c.cookies.get('csrftoken')
        if new_csrf:
            csrf = new_csrf
            heads["x-csrftoken"] = csrf
        
        # Parse response
        response_text = res_c.text
        print(f"{cyan}[DEBUG] OTP Verification Response Status: {res_c.status_code}{reset}")
        print(f"{cyan}[DEBUG] OTP Verification Response: {response_text[:200]}{reset}")
        
        try:
            res_json = res_c.json()
            status = res_json.get("status", "")
            
            # Check for errors first
            errors = res_json.get("errors", {})
            if errors:
                # Check for confirmation_code errors
                error_details = errors.get("confirmation_code", [])
                if error_details:
                    error_msg = error_details[0].get("message", "Invalid OTP code")
                    print(f"{red}[ERROR] OTP Verification Failed: {error_msg}{reset}")
                    send_tg_message(bot_token, chat_Id, 
                        f"❌ *Account #{account_num} Failed*\n\n"
                        f"📧 Email: `{target_email}`\n\n"
                        f"⚠️ OTP verification failed.\n"
                        f"Error: `{error_msg}`\n\n"
                        f"💡 *Tip:* Make sure you entered the correct OTP code.")
                    return False
                # Check for other errors
                error_msg = str(errors)
                print(f"{red}[ERROR] OTP Verification Failed: {error_msg}{reset}")
                send_tg_message(bot_token, chat_Id, 
                    f"❌ *Account #{account_num} Failed*\n\n"
                    f"📧 Email: `{target_email}`\n\n"
                    f"⚠️ OTP verification failed.\n"
                    f"Error: `{error_msg[:150]}`")
                return False
            
            # Get signup_code
            signup_code = res_json.get("signup_code")
            
            if not signup_code:
                # Check if status indicates failure
                if status != "ok":
                    error_msg = f"Status: {status}"
                    print(f"{red}[ERROR] OTP Verification Failed: {error_msg}{reset}")
                    send_tg_message(bot_token, chat_Id, 
                        f"❌ *Account #{account_num} Failed*\n\n"
                        f"📧 Email: `{target_email}`\n\n"
                        f"⚠️ OTP verification failed.\n"
                        f"Status: `{status}`")
                    return False
                else:
                    # Try alternative response format
                    signup_code = res_json.get("signup_code") or res_json.get("code")
                    if not signup_code:
                        print(f"{red}[ERROR] No signup_code in response: {res_json}{reset}")
                        send_tg_message(bot_token, chat_Id, 
                            f"❌ *Account #{account_num} Failed*\n\n"
                            f"📧 Email: `{target_email}`\n\n"
                            f"⚠️ No signup code received from Instagram.\n"
                            f"Response: `{str(res_json)[:200]}`")
                        return False
            
            print(f"{green}[SUCCESS] OTP verified successfully, signup_code: {signup_code[:20]}...{reset}")
            
        except json.JSONDecodeError:
            # Response is not JSON, check if it's an error
            if "error" in response_text.lower() or "invalid" in response_text.lower():
                print(f"{red}[ERROR] OTP Verification Failed: {response_text[:200]}{reset}")
                send_tg_message(bot_token, chat_Id, 
                    f"❌ *Account #{account_num} Failed*\n\n"
                    f"📧 Email: `{target_email}`\n\n"
                    f"⚠️ OTP verification failed.\n"
                    f"Response: `{response_text[:150]}`")
                return False
            else:
                print(f"{red}[ERROR] Failed to parse OTP verification response: {response_text[:200]}{reset}")
                send_tg_message(bot_token, chat_Id, 
                    f"❌ *Account #{account_num} Failed*\n\n"
                    f"⚠️ Invalid OTP response format.\n"
                    f"Response: `{response_text[:150]}`")
                return False
                
    except Exception as e:
        print(f"{red}[ERROR] Error verifying OTP: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"❌ *Account #{account_num} Failed*\n\n"
            f"⚠️ Network error during OTP verification.\n"
            f"Error: `{str(e)[:100]}`")
        return False
    
    # Make sure we have signup_code before proceeding
    if not signup_code:
        print(f"{red}Signup code is missing after OTP verification{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"❌ *Account #{account_num} Failed*\n\n"
            f"⚠️ Signup code not received after OTP verification.")
        return False
    
    print(f"{green}[SUCCESS] Signup code obtained: {signup_code[:30]}...{reset}")
    
    # Small delay to ensure signup_code is ready
    print(f"{cyan}[STEP] Waiting 1 second before account creation...{reset}")
    time.sleep(1)

    # Step 5: Account Creation - Use signup_code immediately
    print(f"{cyan}[STEP] Creating account with signup_code...{reset}")
    send_tg_message(bot_token, chat_Id, 
        f"⏳ *Account #{account_num} - Creating Account...*\n\n"
        f"📧 Email: `{target_email}`\n"
        f"👤 Username: `{username}`")
    
    # Refresh CSRF token one more time before account creation
    try:
        refresh_resp = session.get("https://www.instagram.com/accounts/emailsignup/", timeout=10)
        fresh_csrf = refresh_resp.cookies.get('csrftoken')
        if fresh_csrf:
            csrf = fresh_csrf
            heads["x-csrftoken"] = csrf
            print(f"{green}✓ CSRF token refreshed{reset}")
    except:
        print(f"{yellow}⚠ Could not refresh CSRF token, using existing{reset}")
    
    # Prepare account creation data
    f_data = {
        "enc_password": f"#PWD_INSTAGRAM_BROWSER:0:{int(time.time())}:{password}",
        "email": target_email,
        "first_name": full_name,
        "username": username,
        "client_id": device_id,
        "seamless_login_enabled": "1",
        "force_sign_up_code": signup_code,
        "day": "12", 
        "month": "8", 
        "year": "1998"
    }
    
    print(f"{cyan}[DEBUG] Account creation data prepared{reset}")
    print(f"{cyan}[DEBUG] Username: {username}, Name: {full_name}{reset}")
    print(f"{cyan}[DEBUG] Using signup_code: {signup_code[:30]}...{reset}")
    
    try:
        res_f = session.post("https://www.instagram.com/api/v1/web/accounts/web_create_ajax/", 
                            headers=heads, data=f_data, timeout=20)
        response_text = res_f.text
        print(f"{cyan}[DEBUG] Account creation response status: {res_f.status_code}{reset}")
        print(f"{cyan}[DEBUG] Account creation response: {response_text[:300]}{reset}")
        
        # Check for successful account creation
        account_created = False
        try:
            account_data = res_f.json()
            account_created = account_data.get("account_created", False) == True
            if account_created:
                user_id = account_data.get("user_id") or account_data.get("created_user", {}).get("pk")
                print(f"{green}[SUCCESS] Account created successfully! User ID: {user_id}{reset}")
            else:
                # Check for errors in response
                errors = account_data.get("errors", {})
                if errors:
                    error_msg = str(errors)
                    print(f"{red}Account creation failed: {error_msg}{reset}")
        except:
            # Fallback to string check
            if '"account_created":true' in response_text or '"account_created": true' in response_text:
                account_created = True
                try:
                    account_data = res_f.json()
                    user_id = account_data.get("user_id") or account_data.get("created_user", {}).get("pk")
                except:
                    user_id = None
                print(f"{green}[SUCCESS] Account created successfully{reset}")
            else:
                account_created = False
        
        if account_created:
            # CRITICAL: After account creation, extract CSRF token from response cookies
            print(f"{cyan}[STEP] Establishing authenticated session...{reset}")
            
            # Step 1: Extract CSRF token from account creation response cookies
            fresh_csrf = res_f.cookies.get('csrftoken')
            if fresh_csrf:
                csrf = fresh_csrf
                heads["x-csrftoken"] = csrf
                print(f"{green}[SUCCESS] CSRF token from account creation: {csrf[:20]}...{reset}")
            else:
                # Try to get from session cookies
                fresh_csrf = session.cookies.get('csrftoken')
                if fresh_csrf:
                    csrf = fresh_csrf
                    heads["x-csrftoken"] = csrf
                    print(f"{green}[SUCCESS] CSRF token from session cookies: {csrf[:20]}...{reset}")
            
            # Step 2: Visit the main Instagram page to establish logged-in session
            time.sleep(1)  # Reduced from 2 to 1
            try:
                print(f"{cyan}[DEBUG] Visiting Instagram home to establish session...{reset}")
                home_resp = session.get("https://www.instagram.com/", timeout=15, allow_redirects=True)
                
                # Try to extract CSRF from home page cookies
                home_csrf = home_resp.cookies.get('csrftoken')
                if home_csrf:
                    csrf = home_csrf
                    heads["x-csrftoken"] = csrf
                    print(f"{green}[SUCCESS] CSRF token from home page: {csrf[:20]}...{reset}")
                elif not fresh_csrf:
                    # If we still don't have CSRF, try to extract from HTML
                    try:
                        import re
                        html_content = home_resp.text
                        # Look for CSRF token in script tags or meta tags
                        csrf_match = re.search(r'"csrf_token":"([^"]+)"', html_content)
                        if not csrf_match:
                            csrf_match = re.search(r'csrf_token["\']?\s*[:=]\s*["\']([^"\']+)["\']', html_content)
                        if csrf_match:
                            csrf = csrf_match.group(1)
                            heads["x-csrftoken"] = csrf
                            print(f"{green}[SUCCESS] CSRF token extracted from HTML: {csrf[:20]}...{reset}")
                        else:
                            print(f"{yellow}[WARNING] Could not extract CSRF token from HTML{reset}")
                    except Exception as e:
                        print(f"{yellow}[WARNING] Error extracting CSRF from HTML: {str(e)}{reset}")
                
                # Verify session
                if 'sessionid' in session.cookies:
                    print(f"{green}[SUCCESS] Session ID found in cookies{reset}")
                else:
                    print(f"{yellow}[WARNING] No session ID found - checking account creation cookies...{reset}")
                    # Check if sessionid was set in account creation response
                    if 'sessionid' in res_f.cookies:
                        print(f"{green}[SUCCESS] Session ID found in account creation response{reset}")
                    else:
                        print(f"{red}[ERROR] No session ID found anywhere{reset}")
            except Exception as e:
                print(f"{yellow}[WARNING] Error establishing session: {str(e)}{reset}")
                import traceback
                print(f"{yellow}[TRACEBACK] {traceback.format_exc()}{reset}")
            
            # Final check - ensure we have CSRF token
            if 'x-csrftoken' not in heads or not heads.get('x-csrftoken'):
                print(f"{red}[ERROR] CRITICAL: No CSRF token available for subsequent operations{reset}")
                print(f"{yellow}[WARNING] Attempting to continue with existing token...{reset}")
            
            # Wait a bit more for session to stabilize
            time.sleep(1)  # Reduced from 2 to 1
            
            # Get random photo for Selenium setup
            print(f"{cyan}[STEP] Getting random photo for account setup...{reset}")
            photo_result = get_local_photo()
            if not photo_result:
                print(f"{red}[ERROR] Could not load local photo{reset}")
                send_tg_message(bot_token, chat_Id, 
                    f"❌ *Account #{account_num} Failed*\n\n"
                    f"⚠️ Could not load photo for setup.")
                return False
            
            local_photo, photo_format, photo_path = photo_result
            print(f"{green}[SUCCESS] Selected photo: {photo_path} (format: {photo_format}){reset}")
            
            # Setup account using Selenium (login, upload pic, update name, convert to professional)
            print(f"\n{cyan}{'='*60}{reset}")
            print(f"{cyan}[STEP] Setting up account with Selenium...{reset}")
            print(f"{cyan}{'='*60}{reset}\n")
            
            if not SELENIUM_AVAILABLE:
                print(f"{red}[ERROR] Selenium not available. Cannot setup account.{reset}")
                send_tg_message(bot_token, chat_Id, 
                    f"❌ *Account #{account_num} Failed*\n\n"
                    f"⚠️ Selenium not available. Install: pip install selenium")
                return False
            
            selenium_results = selenium_setup_account(
                username, password, full_name, photo_path, account_num, bot_token, chat_Id
            )
            
            # Send success message to Telegram with improved formatting
            profile_pic_status = "✅ Uploaded" if selenium_results.get("profile_pic") else "❌ Failed"
            professional_status = "✅ Converted" if selenium_results.get("professional") else "❌ Failed"
            name_status = "✅ Updated" if selenium_results.get("name_updated") else "❌ Failed"
            
            msg = (
                f"✅ *Account #{account_num}/5 Created Successfully!*\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"📋 *Account Details:*\n"
                f"👤 Username: `{username}`\n"
                f"🔑 Password: `{password}`\n"
                f"📧 Email: `{target_email}`\n"
                f"👨‍💼 Name: `{full_name}`\n\n"
                f"⚙️ *Setup Status:*\n"
                f"{name_status} Name Updated\n"
                f"{profile_pic_status} Profile Picture\n"
                f"{professional_status} Professional Account\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"~ DEV @curiositymind"
            )
            print(f"\n{green}{'='*60}{reset}")
            print(f"{green}{msg}{reset}")
            print(f"{green}{'='*60}{reset}\n")
            send_tg_message(bot_token, chat_Id, msg, force=True)
            return True
        else:
            # Parse error from response
            error_msg = "Unknown error"
            try:
                error_data = res_f.json()
                errors = error_data.get("errors", {})
                
                # Check for specific error types
                if "force_sign_up_code" in errors:
                    code_error = errors["force_sign_up_code"]
                    if isinstance(code_error, list) and len(code_error) > 0:
                        error_msg = code_error[0].get("message", "Invalid signup code")
                    else:
                        error_msg = str(code_error)
                elif "username" in errors:
                    username_error = errors["username"]
                    if isinstance(username_error, list) and len(username_error) > 0:
                        error_msg = username_error[0].get("message", "Username error")
                    else:
                        error_msg = str(username_error)
                elif "email" in errors:
                    email_error = errors["email"]
                    if isinstance(email_error, list) and len(email_error) > 0:
                        error_msg = email_error[0].get("message", "Email error")
                    else:
                        error_msg = str(email_error)
                else:
                    error_msg = str(errors) if errors else response_text[:200]
                    
            except:
                error_msg = response_text[:200]
            
            print(f"{red}[ERROR] Account creation failed: {error_msg}{reset}")
            print(f"{red}[DEBUG] Full response: {response_text[:500]}{reset}")
            
            # Provide helpful error message
            if "code" in error_msg.lower() or "signup" in error_msg.lower():
                help_text = "\n\n💡 *Tip:* The OTP code may have expired. Please try creating the account again."
            else:
                help_text = ""
            
            send_tg_message(bot_token, chat_Id, 
                f"❌ *Account #{account_num} Failed*\n\n"
                f"📧 Email: `{target_email}`\n"
                f"👤 Username: `{username}`\n\n"
                f"⚠️ Account creation failed.\n"
                f"Error: `{error_msg[:200]}`{help_text}")
            return False
    except Exception as e:
        print(f"{red}[ERROR] Error creating account: {str(e)}{reset}")
        import traceback
        print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
        send_tg_message(bot_token, chat_Id, 
            f"❌ *Account #{account_num} Failed*\n\n"
            f"📧 Email: `{target_email}`\n\n"
            f"⚠️ Network error during account creation.")
        return False


def monitor_bot_commands(token, chat_id):
    """Continuously monitor for bot commands in background"""
    def monitor():
        last_update_id = 0
        while True:
            try:
                updates = get_tg_updates(token, last_update_id + 1)
                for update in updates:
                    last_update_id = update.get("update_id", 0)
                    
                    # Handle callback queries
                    callback_query = update.get("callback_query")
                    if callback_query:
                        chat_id_check = callback_query.get("message", {}).get("chat", {}).get("id")
                        if chat_id_check == int(chat_id):
                            # Already handled in main flow
                            continue
                    
                    # Handle text messages
                    message = update.get("message", {})
                    if message.get("chat", {}).get("id") == int(chat_id):
                        text = message.get("text", "").strip()
                        if text == "/start":
                            send_intro_message(token, chat_id)
            except:
                pass
            time.sleep(1)
    
    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    return thread

def ig_create():
    print(f"{cyan}--- IG Creator: 5 Accounts from 1 Gmail ---{reset}")
    bot_token = "8268390714:AAF9KusHGo9ljznk5F71360zv0evv6yv4qc"
    chat_Id = "8010048859"
    
    # Step 1: Send intro message with Start button
    print(f"{green}🤖 Bot is ready! Sending intro message...{reset}")
    send_intro_message(bot_token, chat_Id)
    
    # Start monitoring for commands
    monitor_bot_commands(bot_token, chat_Id)
    time.sleep(1)
    
    # Step 2: Wait for Start button click
    print(f"{cyan}⏳ Waiting for Start button click...{reset}")
    
    def is_start_button(data):
        # Accept callback data
        return data == "start_creation"
    
    # Wait for button click without sending another message
    last_update_id = 0
    start_time = time.time()
    start_clicked = False
    
    while time.time() - start_time < 600 and not start_clicked:
        updates = get_tg_updates(bot_token, last_update_id + 1)
        
        for update in updates:
            last_update_id = update.get("update_id", 0)
            callback_query = update.get("callback_query")
            
            if callback_query:
                chat_id_check = callback_query.get("message", {}).get("chat", {}).get("id")
                if chat_id_check == int(chat_Id):
                    data = callback_query.get("data", "")
                    if data == "start_creation":
                        # Answer callback
                        try:
                            requests.post(f"https://api.telegram.org/bot{bot_token}/answerCallbackQuery",
                                        json={"callback_query_id": callback_query.get("id")})
                        except:
                            pass
                        start_clicked = True
                        break
        
        time.sleep(2)
    
    if not start_clicked:
        print(f"{red}[ERROR] Start button not clicked. Exiting...{reset}")
        send_tg_message(bot_token, chat_Id, "❌ *Timeout*\n\nStart button was not clicked. Please restart the script.")
        return
    
    print(f"{green}✓ Start button clicked!{reset}")
    send_tg_message(bot_token, chat_Id, "✅ *Starting Account Creation Process*\n\n⏳ Please wait...")
    time.sleep(1)
    
    # Step 3: Request Gmail address from Telegram bot
    print(f"{cyan}📱 Requesting Gmail address from Telegram bot...{reset}")
    prompt = (
        "📧 *Gmail Address Request*\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "Please send your Gmail address:\n\n"
        "📝 *Example:* `yourname@gmail.com`\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        "⏱️ *Timeout:* 5 minutes\n\n"
        "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        "~ DEV @curiositymind"
    )
    
    def is_email(text):
        return '@' in text and '.' in text.split('@')[-1]
    
    print(f"{cyan}[STEP] Waiting for email input...{reset}")
    base_email = wait_for_bot_input(bot_token, chat_Id, prompt, max_wait=300, validator=is_email)
    
    if not base_email:
        print(f"{red}[ERROR] No email provided via bot.{reset}")
        send_tg_message(bot_token, chat_Id, "❌ *Error*\n\nNo email received. Please restart the script.")
        return
    
    base_email = base_email.strip()
    print(f"{green}[SUCCESS] Gmail address received: {base_email}{reset}")
    
    # Use same email for all 5 accounts
    print(f"\n{green}[INFO] Using same email for all 5 accounts: {base_email}{reset}")
    
    # Send confirmation to Telegram
    start_msg = (
        f"🚀 *Starting Account Creation*\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"📧 *Email:* `{base_email}`\n"
        f"📋 *Accounts to Create:* 5\n\n"
        f"⏳ Processing accounts one by one...\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
        f"~ DEV @curiositymind"
    )
    send_tg_message(bot_token, chat_Id, start_msg, force=True)
    time.sleep(1)  # Small delay before starting
    
    successful = 0
    failed = 0
    
    print(f"\n{cyan}{'='*60}{reset}")
    print(f"{cyan}Starting account creation process...{reset}")
    print(f"{cyan}{'='*60}{reset}\n")
    
    # Create 5 accounts using the same email
    for i in range(1, 6):
        try:
            print(f"\n{cyan}[INFO] Starting account creation for Account #{i}/5{reset}")
            session = requests.Session()
            
            if create_single_account(session, bot_token, chat_Id, base_email, i):
                successful += 1
                print(f"{green}[SUCCESS] Account #{i} created successfully{reset}")
                
                # Account info already sent in create_single_account success message
                # Small delay before next account
                time.sleep(2)
            else:
                failed += 1
                print(f"{red}[FAILED] Account #{i} creation failed{reset}")
        except Exception as e:
            failed += 1
            print(f"{red}[ERROR] Exception during account #{i} creation: {str(e)}{reset}")
            import traceback
            print(f"{red}[TRACEBACK] {traceback.format_exc()}{reset}")
            send_tg_message(bot_token, chat_Id, 
                f"❌ *Account #{i} Failed*\n\n"
                f"⚠️ Exception occurred: `{str(e)[:100]}`")
        
        # Cool down between accounts (except after last one) - Increased to 45 seconds for rate limiting
        if i < 5:
            cooldown_time = 45
            print(f"{yellow}[COOLDOWN] Cooling down for {cooldown_time} seconds before next account...{reset}\n")
            send_tg_message(bot_token, chat_Id, f"⏸️ *Cooling down for {cooldown_time} seconds before Account #{i+1}...*", force=True)
            
            # Show countdown
            for remaining in range(cooldown_time, 0, -5):
                print(f"{yellow}[COOLDOWN] {remaining} seconds remaining...{reset}")
                time.sleep(5)
            print(f"{green}[COOLDOWN] Cooldown complete, starting next account...{reset}\n")
    
    # Final summary
    summary = (
        f"📊 *Account Creation Complete!*\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
        f"✅ *Successful:* {successful}/5\n"
        f"❌ *Failed:* {failed}/5\n"
        f"📧 *Email Used:* `{base_email}`\n\n"
        f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
    )
    if successful == 5:
        summary += "🎉 *All accounts created successfully!*"
    elif successful > 0:
        summary += f"⚠️ *Partial success: {successful} out of 5 accounts created.*"
    else:
        summary += "❌ *No accounts were created. Please check the errors above.*"
    
    summary += f"\n\n━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    summary += f"~ DEV @curiositymind"
    
    print(f"\n{cyan}{summary}{reset}")
    send_tg_message(bot_token, chat_Id, summary)

if __name__ == "__main__":
    ig_create()
