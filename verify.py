"""
Verification script to check if the project is properly set up.
Run this before starting the bot to ensure everything is configured correctly.
"""

import sys
import os
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent / "backend"))

def check_python_version():
    """Check if Python version is compatible."""
    print("1️⃣  Checking Python version...")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 8:
        print(f"   ✅ Python {version.major}.{version.minor}.{version.micro} is compatible")
        return True
    else:
        print(f"   ❌ Python {version.major}.{version.minor} is not compatible (need 3.8+)")
        return False

def check_dependencies():
    """Check if all required dependencies are installed."""
    print("\n2️⃣  Checking dependencies...")
    required = {
        'telegram': 'python-telegram-bot',
        'docx': 'python-docx',
        'groq': 'groq',
        'dotenv': 'python-dotenv',
    }
    
    all_installed = True
    for module_name, package_name in required.items():
        try:
            __import__(module_name)
            print(f"   ✅ {package_name} is installed")
        except ImportError:
            print(f"   ❌ {package_name} is NOT installed")
            print(f"      Run: pip install {package_name}")
            all_installed = False
    
    return all_installed

def check_directories():
    """Check if required directories exist."""
    print("\n3️⃣  Checking directories...")
    required_dirs = [
        "backend/app/models",
        "backend/app/services",
        "backend/app/telegram",
        "backend/app/utils",
        "backend/templates",
        "backend/temp",
        "backend/output",
    ]
    
    all_exist = True
    for dir_path in required_dirs:
        if Path(dir_path).is_dir():
            print(f"   ✅ {dir_path}/ exists")
        else:
            print(f"   ❌ {dir_path}/ does NOT exist")
            all_exist = False
    
    return all_exist

def check_files():
    """Check if required Python files exist."""
    print("\n4️⃣  Checking Python files...")
    required_files = [
        "run.py",
        "requirements.txt",
        ".env",
        ".env.example",
        "README.md",
        "backend/app/__init__.py",
        "backend/app/models/user_session.py",
        "backend/app/services/ai_service.py",
        "backend/app/services/generator.py",
        "backend/app/telegram/bot.py",
        "backend/app/telegram/session_manager.py",
        "backend/app/utils/config.py",
        "backend/app/utils/validators.py",
        "backend/app/utils/constants.py",
        "backend/app/utils/file_manager.py",
    ]
    
    all_exist = True
    for file_path in required_files:
        if Path(file_path).is_file():
            print(f"   ✅ {file_path} exists")
        else:
            print(f"   ❌ {file_path} does NOT exist")
            all_exist = False
    
    return all_exist

def check_imports():
    """Check if all modules can be imported."""
    print("\n5️⃣  Checking module imports...")
    
    modules_to_import = [
        ("backend.app.models.user_session", "Models"),
        ("backend.app.utils.config", "Configuration"),
        ("backend.app.utils.validators", "Validators"),
        ("backend.app.utils.constants", "Constants"),
        ("backend.app.utils.file_manager", "File Manager"),
        ("backend.app.services.ai_service", "AI Service"),
        ("backend.app.services.generator", "Document Generator"),
        ("backend.app.telegram.session_manager", "Session Manager"),
        ("backend.app.telegram.bot", "Telegram Bot"),
    ]
    
    all_imported = True
    for module_name, display_name in modules_to_import:
        try:
            __import__(module_name)
            print(f"   ✅ {display_name} module imported successfully")
        except Exception as e:
            print(f"   ❌ {display_name} module import FAILED: {e}")
            all_imported = False
    
    return all_imported

def check_environment():
    """Check if environment variables are set."""
    print("\n6️⃣  Checking environment variables...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print(f"   ❌ .env file does NOT exist")
        print(f"      Run: cp .env.example .env")
        print(f"      Then edit .env with your API keys")
        return False
    
    print(f"   ✅ .env file exists")
    
    # Check for required variables
    try:
        from backend.app.utils.config import Config
        config = Config()
        print(f"   ✅ BOT_TOKEN is set")
        print(f"   ✅ GROQ_API_KEY is set")
        return True
    except Exception as e:
        print(f"   ❌ Configuration check failed: {e}")
        print(f"      Make sure .env has both BOT_TOKEN and GROQ_API_KEY")
        return False

def print_summary(results):
    """Print summary of checks."""
    print("\n" + "=" * 60)
    print("📋 VERIFICATION SUMMARY")
    print("=" * 60)
    
    all_passed = all(results.values())
    
    for check_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{check_name}: {status}")
    
    print("=" * 60)
    
    if all_passed:
        print("\n🎉 All checks passed! Your project is ready.")
        print("\nTo start the bot, run:")
        print("   python run.py")
        return 0
    else:
        print("\n⚠️  Some checks failed. Please fix the issues above.")
        print("\nTo install dependencies:")
        print("   pip install -r requirements.txt")
        print("\nTo configure environment:")
        print("   cp .env.example .env")
        print("   # Edit .env with your API keys")
        return 1

def main():
    """Run all verification checks."""
    print("=" * 60)
    print("🔍 PRACTICAL FILE GENERATOR - Project Verification")
    print("=" * 60)
    
    results = {
        "Python Version": check_python_version(),
        "Dependencies": check_dependencies(),
        "Directories": check_directories(),
        "Files": check_files(),
        "Imports": check_imports(),
        "Environment": check_environment(),
    }
    
    exit_code = print_summary(results)
    return exit_code

if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\nVerification cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
