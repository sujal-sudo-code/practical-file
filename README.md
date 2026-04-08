# 🎓 Practical File Generator - Telegram AI Bot

A powerful Telegram bot that helps college students generate formatted practical/experiment reports automatically using AI.

## ✨ Features

- **Interactive Step-by-Step Conversation**: Guides users through a 12-field form collection process
- **AI-Powered Learning Outcomes**: Generates exactly 5 concise learning outcomes using Groq API
- **Screenshot Support**: Upload multiple screenshots (images) for the output section
- **Professional Document Generation**: Creates formatted .docx files with Times New Roman, 12pt font
- **Session Management**: Handles multiple concurrent users with separate sessions
- **Error Handling**: Comprehensive validation and user-friendly error messages
- **Auto Cleanup**: Automatically removes temporary files after document generation

## 📋 Project Structure

```
practical-file-generator/
├── backend/
│   ├── app/
│   │   ├── models/           # Data models (StudentData, UserSession, FormStep)
│   │   ├── services/         # Business logic (AI service, document generator)
│   │   ├── telegram/         # Telegram bot implementation
│   │   └── utils/            # Utilities (config, validators, file manager, constants)
│   ├── templates/            # Word document template
│   ├── temp/                 # Temporary storage for uploaded images (auto-cleaned)
│   └── output/               # Generated .docx files
├── run.py                    # Entry point
├── requirements.txt          # Python dependencies
├── .env                      # Environment variables (API keys)
├── .env.example              # Template for .env
└── .gitignore               # Git ignore file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Telegram account with a bot created via [BotFather](https://t.me/botfather)
- Groq API key from [groq.com](https://groq.com/console)

### Installation

1. **Clone or download the project**
   ```bash
   cd practical-file-generator
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   # Copy the example file
   cp .env.example .env
   
   # Edit .env with your API keys
   # Open .env and add:
   # - BOT_TOKEN: Your Telegram bot token from BotFather
   # - GROQ_API_KEY: Your Groq API key
   ```

5. **Run the bot**
   ```bash
   python run.py
   ```

   You should see:
   ```
   ============================================================
   Starting Practical File Generator Telegram Bot
   ============================================================
   ✅ Configuration loaded successfully
   ✅ Bot initialized successfully
   🤖 Bot is running. Press Ctrl+C to stop.
   ```

## 🤖 How to Use the Bot

### Starting a Session
1. Open your bot in Telegram
2. Send `/start`
3. Bot will welcome you and ask for first field

### Form Fields (in order)
1. **Experiment No** - Experiment number
2. **Student Name** - Full name
3. **UID** - University ID
4. **Branch** - Department/branch (e.g., Computer Science)
5. **Section/Group** - Section or group letter (e.g., A, B)
6. **Semester** - Semester number (1-8)
7. **Date of Performance** - Experiment date (DD/MM/YYYY)
8. **Subject Name** - Subject/course name
9. **Subject Code** - Subject code
10. **Aim** - Aim of the experiment
11. **Objective** - Objective of the experiment
12. **Code** - Implementation code (Python, SQL, etc.)

### Uploading Screenshots
- After completing all fields, send one or more screenshots
- Each screenshot will be inserted into the document's "Output" section
- Send up to 10 images
- Type `/skip` to skip screenshots or `/done` when finished uploading

### Generating the Document
- Type `/generate` to create the .docx file
- Bot will generate learning outcomes using AI
- Document will be sent to you automatically
- Temporary files are cleaned up after generation

## 📝 Commands Reference

| Command | Description |
|---------|-------------|
| `/start` | Begin a new practical report |
| `/cancel` | Cancel current session and start over |
| `/status` | Show current progress (fields completed) |
| `/help` | Show help and available commands |
| `/generate` | Generate the document |
| `/skip` | Skip uploading screenshots |
| `/done` | Finish uploading screenshots |

## 📄 Generated Document Format

The generated .docx file includes:

```
DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING

Experiment

Student Name: [name]
UID: [id]
Branch: [branch]
Section/Group: [section]
Semester: [semester]
Date of Performance: [date]
Subject Name: [subject]
Subject Code: [code]

1. Aim:
   [aim text]

2. Objective:
   [objective text]

3. Implementation/Code:
   [code]

4. Output:
   [uploaded screenshots]

5. Learning Outcome:
   1. [AI-generated outcome 1]
   2. [AI-generated outcome 2]
   3. [AI-generated outcome 3]
   4. [AI-generated outcome 4]
   5. [AI-generated outcome 5]
```

- **Font**: Times New Roman, 12pt
- **Formatting**: Professional document layout
- **Images**: Properly scaled and positioned

## ⚙️ Configuration

### Environment Variables (.env)

```env
# Telegram Bot Token
BOT_TOKEN=your_telegram_bot_token

# Groq API Key for AI
GROQ_API_KEY=your_groq_api_key
```

### How to Get API Keys

#### 1. Telegram Bot Token
1. Open Telegram and search for "@BotFather"
2. Send `/newbot` command
3. Follow the instructions (provide bot name and username)
4. Copy the token provided
5. Paste in `.env` as `BOT_TOKEN`

#### 2. Groq API Key
1. Visit [groq.com/console](https://groq.com/console)
2. Sign up or log in
3. Go to API Keys section
4. Create a new API key
5. Copy and paste in `.env` as `GROQ_API_KEY`

## 📊 Validation Rules

### Text Fields
- **Names**: 2-100 characters, mostly letters
- **Codes/IDs**: 2-50 characters
- **Aim/Objective**: 10-500 characters minimum
- **Code**: 10-5000 characters
- **Semester**: 1-8 (numeric)
- **Date**: Flexible format (DD/MM/YYYY, YYYY-MM-DD, etc.)

### Images
- **Supported formats**: JPG, PNG, GIF, BMP, WebP
- **Max file size**: 5 MB per image
- **Max count**: 10 images per session

## 🔧 Troubleshooting

### "Missing environment variable: BOT_TOKEN"
- Solution: Make sure `.env` file exists in project root with `BOT_TOKEN=your_token`

### "Missing environment variable: GROQ_API_KEY"
- Solution: Add `GROQ_API_KEY=your_key` to `.env` file

### Bot doesn't respond to messages
- Check if bot is running (look for "Bot is running" message)
- Verify internet connection
- Check bot logs in `bot.log`

### Document generation fails
- Ensure Groq API key is valid
- Check internet connection
- Verify all form fields were filled correctly
- Check `bot.log` for detailed error messages

### Images not appearing in document
- Ensure images are in supported format (JPG, PNG, GIF, BMP, WebP)
- Check file size (max 5 MB)
- Try re-uploading the images

## 📚 Technical Stack

- **Python 3.8+**
- **telegram-bot**: `python-telegram-bot==22.7` - Telegram bot API
- **Document Generation**: `python-docx==1.2.0` - Create Word docs
- **AI**: `groq==1.1.2` - Groq API for learning outcomes
- **Environment**: `python-dotenv==1.2.2` - Environment variable management

## 📈 Performance & Scalability

- **In-Memory Sessions**: Supports multiple concurrent users (sessions stored in RAM)
- **Automatic Cleanup**: Temp files cleaned up after each generation
- **Error Resilience**: Graceful fallbacks and retry logic
- **Logging**: Comprehensive logging for debugging

### Future Improvements
- Database persistence for user sessions (SQLite/PostgreSQL)
- User history tracking
- Customizable templates
- Multi-language support
- Webhook deployment (instead of polling)

## 🤝 Contributing

Feel free to fork, modify, and improve this project!

## 📞 Support

For issues or questions:
1. Check `bot.log` for error messages
2. Review the Troubleshooting section
3. Verify all configuration is correct
4. Check that all dependencies are installed

## 📄 License

This project is open source and available for educational purposes.

---

**Happy document generating!** 🎓✨
