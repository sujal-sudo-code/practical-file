# Quick Start Guide

## Prerequisites

1. **Python 3.8+** - Make sure you have it installed
2. **Telegram Account** - You'll need a Telegram account
3. **API Keys** - Get both from:
   - Telegram Bot Token: From @BotFather on Telegram
   - Groq API Key: From https://groq.com/console

---

## Step 1: Create Your Telegram Bot

1. Open Telegram and search for **@BotFather**
2. Send `/newbot`
3. Follow the prompts:
   - Give your bot a name (e.g., "Practical Report Generator")
   - Give your bot a username (e.g., "practical_report_bot")
4. Copy the **token** provided

---

## Step 2: Get Groq API Key

1. Visit https://groq.com/console
2. Sign up or log in
3. Navigate to API Keys section
4. Create a new API key
5. Copy the key

---

## Step 3: Configure Environment Variables

1. Open `.env` file in the project root
2. Add your API keys:
   ```
   BOT_TOKEN=your_telegram_token_here
   GROQ_API_KEY=your_groq_api_key_here
   ```
3. Save the file

---

## Step 4: Run the Bot

### Using PowerShell (Windows):

```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Run the bot
python run.py
```

### Using Command Prompt (Windows):

```cmd
# Activate virtual environment
venv\Scripts\activate.bat

# Run the bot
python run.py
```

### Using Terminal (Mac/Linux):

```bash
# Activate virtual environment
source venv/bin/activate

# Run the bot
python run.py
```

---

## Step 5: Test in Telegram

1. Open Telegram
2. Search for your bot's username
3. Start the conversation
4. Send `/start`
5. Follow the bot's instructions to fill in the form

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'telegram'"
→ Install dependencies: `pip install -r requirements.txt`

### "Missing environment variable: BOT_TOKEN"
→ Check that `.env` file exists and has `BOT_TOKEN=your_token`

### "Missing environment variable: GROQ_API_KEY"
→ Check that `.env` file has `GROQ_API_KEY=your_key`

### Bot is not responding
→ Make sure:
- Bot is running in terminal (shows "🤖 Bot is running")
- Internet connection is active
- Bot token is correct
- You've sent `/start` command

### "Document generation failed"
→ Check:
- Groq API key is valid
- All form fields are filled correctly
- You have internet connection
- Check `bot.log` for detailed error

---

## Commands Reference

Send these commands in Telegram to control the bot:

- `/start` - Begin new report
- `/cancel` - Clear current session
- `/status` - Show progress
- `/help` - Show help menu
- `/generate` - Create the document
- `/skip` - Skip uploading images
- `/done` - Finish uploading images

---

## File Organization After First Run

After the bot starts generating documents:

```
practical-file-generator/
├── backend/
│   ├── temp/                     # Uploaded images (auto-cleaned)
│   │   └── 12345/               # Per-user folders
│   │       ├── image1.jpg
│   │       └── image2.jpg
│   └── output/                   # Generated documents
│       ├── Practical_John.docx
│       └── Practical_Jane.docx
└── bot.log                       # Bot activity logs
```

---

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Customize constants.py** to modify bot messages
3. **Backup your .env file** (keep API keys safe!)
4. **Monitor bot.log** for any issues

---

## Support

If you encounter issues:
1. Check `bot.log` for error messages
2. Review the Troubleshooting section in README.md
3. Verify all dependencies are installed: `pip list`
4. Ensure .env file has correct API keys

**Happy document generating!** 🎓✨
