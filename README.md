# Instagram Account Creator Bot

An automated Instagram account creation tool that creates multiple Instagram accounts from a single Gmail address with automated profile setup, professional account conversion, and profile picture upload.

## 🤖 Features

- ✅ **Multiple Account Creation**: Create up to 5 Instagram accounts from 1 Gmail address
- ✅ **Automated Setup**: Fully automated account setup process
- ✅ **Professional Account Conversion**: Automatically converts accounts to Creator Professional accounts
- ✅ **Profile Picture Upload**: Automatically uploads profile pictures from local files
- ✅ **Name & Profile Setup**: Automatically sets profile name and picture
- ✅ **OTP Verification**: Telegram bot-based OTP verification system
- ✅ **Telegram Integration**: Real-time updates via Telegram bot
- ✅ **Selenium Automation**: Robust browser automation for reliable setup
- ✅ **High-Quality Usernames**: Generates realistic, non-spammy usernames
- ✅ **Random Photo Selection**: Randomly selects from available profile pictures

## 📋 Requirements

### Python Version
- Python 3.7 or higher

### Dependencies
Install required packages using pip:

```bash
pip install -r requirements.txt
```

### Required Packages
- `requests` - HTTP library for API calls
- `selenium` - Web automation framework
- `user-agent` - User agent generation

### Additional Requirements
- **Chrome Browser**: Google Chrome must be installed
- **ChromeDriver**: Selenium requires ChromeDriver (usually auto-installed)
- **Telegram Bot Token**: You need a Telegram bot token and chat ID
- **Profile Photos**: Two profile pictures required:
  - `photoq1.jpg`
  - `photoq2.png`

## 🚀 Installation

1. **Clone or Download** this repository

2. **Install Dependencies**:
   ```bash
   pip install requests selenium user-agent
   ```

3. **Prepare Profile Pictures**:
   - Place `photoq1.jpg` in the project directory
   - Place `photoq2.png` in the project directory
   - Update paths in `indomaking.py` if needed (currently set to):
     - `C:\Users\thema\OneDrive\Desktop\INDOMAKER01\photoq1.jpg`
     - `C:\Users\thema\OneDrive\Desktop\INDOMAKER01\photoq2.png`

4. **Configure Telegram Bot**:
   - Create a Telegram bot using [@BotFather](https://t.me/BotFather)
   - Get your bot token
   - Get your Telegram chat ID
   - Update in `indomaking.py`:
     ```python
     bot_token = "YOUR_BOT_TOKEN"
     chat_Id = "YOUR_CHAT_ID"
     ```

## 📖 Usage

### Step 1: Run the Script
```bash
python indomaking.py
```

### Step 2: Start the Bot
- The script will send a welcome message to your Telegram bot
- Click the "🚀 Start Creating Accounts" button

### Step 3: Provide Gmail Address
- The bot will request your Gmail address
- Send your Gmail address in the format: `yourname@gmail.com`
- The same email will be used for all 5 accounts

### Step 4: OTP Verification
- For each account, Instagram will send an OTP to your email
- Enter the OTP code in the Telegram bot when prompted
- The script will automatically verify and create the account

### Step 5: Automated Setup
For each account, the script will automatically:
1. Create the Instagram account
2. Login using Selenium
3. Update profile name
4. Upload profile picture (randomly selected)
5. Convert to Professional Creator account
6. Send account details to Telegram

### Step 6: Completion
- After all 5 accounts are created, you'll receive a summary
- Account details (username, password, email) are sent via Telegram

## ⚙️ Configuration

### Cooldown Between Accounts
Default: 45 seconds between each account creation (to respect rate limits)
- Configurable in `ig_create()` function

### Profile Picture Paths
Update these paths in `get_local_photo()` function if your photos are in a different location.

### Account Creation Settings
- Number of accounts: 5 (configurable in main loop)
- Username quality: Realistic, non-spammy usernames
- Profile names: Realistic first and last name combinations

## 📱 Telegram Bot Commands

The bot doesn't use traditional commands. Instead, it uses an interactive flow:

1. **Start Button**: Click to begin the account creation process
2. **Gmail Input**: Send your Gmail address when prompted
3. **OTP Input**: Send the OTP code when requested for each account

## 🔧 How It Works

### Account Creation Flow

1. **Session Initialization**: Creates a fresh session for each account
2. **OTP Request**: Sends OTP to the provided email
3. **OTP Verification**: Verifies OTP via Telegram bot input
4. **Account Creation**: Creates Instagram account with generated credentials
5. **Selenium Setup**:
   - Logs into the account
   - Updates profile name
   - Uploads profile picture
   - Converts to Professional Creator account
6. **Telegram Notification**: Sends account details to Telegram

### Selenium Automation

The script uses Selenium WebDriver in headless mode to:
- Automate login process
- Navigate to profile edit pages
- Upload files and fill forms
- Handle Instagram's dynamic UI elements
- Convert accounts to professional status

## ⚠️ Important Notes

- **Rate Limiting**: The script includes a 45-second cooldown between accounts to avoid rate limits
- **Challenge Pages**: Instagram may show security challenges for new accounts - the script will attempt to continue
- **Email Requirements**: All accounts use the same Gmail address (Instagram allows this)
- **Headless Mode**: Browser runs in headless mode (invisible) for automation
- **Account Quality**: Usernames and names are generated to look realistic and natural

## 🐛 Troubleshooting

### Selenium Not Found
```bash
pip install selenium
```

### ChromeDriver Issues
- Ensure Google Chrome is installed
- ChromeDriver should auto-download, or install manually

### Telegram Bot Not Responding
- Verify bot token is correct
- Verify chat ID is correct
- Check internet connection

### Challenge Pages
- If Instagram shows a challenge, the script will attempt to continue
- Some steps may fail if challenge isn't resolved
- This is normal for new accounts

### Photo Not Found
- Verify photo paths in code match your file locations
- Ensure photos exist at specified paths
- Check file permissions

## 📊 Output Format

Each successfully created account will show:
```
✅ Account #X/5 Created Successfully!

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 Account Details:
👤 Username: `username`
🔑 Password: `password`
📧 Email: `email@gmail.com`
👨‍💼 Name: `First Last`

⚙️ Setup Status:
✅ Name Updated
✅ Profile Picture
✅ Professional Account

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
~ DEV @curiositymind
```

## 👥 Contributions

### Main Developer
- **DEV @curiositymind** - Initial development and implementation

### Key Features Developed
- ✅ Automated Instagram account creation system
- ✅ Telegram bot integration for OTP verification
- ✅ Selenium-based profile setup automation
- ✅ Professional account conversion flow
- ✅ High-quality username and name generation
- ✅ Robust error handling and logging
- ✅ Challenge detection and handling
- ✅ Speed optimizations for faster account creation

### Technical Contributions
- Multi-step account creation workflow
- Session and CSRF token management
- Selenium WebDriver automation with multiple selector strategies
- JavaScript-based element interaction for reliability
- Professional account conversion with Continue/Done flow handling
- Random photo selection system
- Comprehensive logging and status updates
- Telegram bot message formatting and UI/UX improvements

## 📝 License

This project is developed by DEV @curiositymind. Please use responsibly and in accordance with Instagram's Terms of Service.

## ⚖️ Disclaimer

This tool is for educational purposes. Users are responsible for:
- Complying with Instagram's Terms of Service
- Using accounts responsibly
- Understanding that automated account creation may violate Instagram's policies
- Potential account restrictions or bans

Use at your own risk.

## 📞 Support

For issues or questions:
- Check the troubleshooting section above
- Review error messages in the terminal output
- Ensure all requirements are installed correctly

---

**Developed with ❤️ by DEV @curiositymind**

~ DEV @curiositymind

