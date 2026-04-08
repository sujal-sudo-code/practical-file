"""Constants and configuration messages."""

# Form field names and order
FORM_FIELDS = [
    "experiment_no",
    "student_name",
    "uid",
    "branch",
    "section",
    "semester",
    "date_of_performance",
    "subject_name",
    "subject_code",
    "aim",
    "objective",
    "code",
]

# User-friendly field labels
FIELD_LABELS = {
    "experiment_no": "Experiment No",
    "student_name": "Student Name",
    "uid": "UID",
    "branch": "Branch",
    "section": "Section/Group",
    "semester": "Semester",
    "date_of_performance": "Date of Performance",
    "subject_name": "Subject Name",
    "subject_code": "Subject Code",
    "aim": "Aim",
    "objective": "Objective",
    "code": "Code",
}

# Bot messages
BOT_MESSAGES = {
    "welcome": (
        "**Welcome to Practical File Generator!**\n\n"
        "I'll help you create a formatted practical report for your college submission.\n\n"
        "Let's start by collecting some information. Please provide the following details step by step:\n\n"
        "Type /cancel at any time to start over."
    ),
    "ask_experiment_no": "Please enter the **Experiment No**:",
    "ask_student_name": "Please enter your **Student Name**:",
    "ask_uid": "Please enter your **UID (University ID)**:",
    "ask_branch": "Please enter your **Branch** (e.g., Computer Science):",
    "ask_section": "Please enter your **Section/Group** (e.g., A, B, Group 1):",
    "ask_semester": "Please enter your **Semester** (e.g., 5, 6):",
    "ask_date": "Please enter the **Date of Performance** (e.g., DD/MM/YYYY):",
    "ask_subject_name": "Please enter the **Subject Name**:",
    "ask_subject_code": "Please enter the **Subject Code**:",
    "ask_aim": "Please enter the **Aim** of this experiment:",
    "ask_objective": "Please enter the **Objective** of this experiment:",
    "ask_more_objectives": (
        "Objective saved.\n\n"
        "Send another objective to add more, or type /done to continue to the code section."
    ),
    "objective_received": (
        "Objective added.\n\n"
        "Send another objective, or type /done to continue to the code section."
    ),
    "ask_code": "Please enter the **Code/Implementation** (you can paste Python code, SQL, etc.):",
    "ask_more_codes": (
        "Code block saved.\n\n"
        "Send another code block to add more, or type /done to continue to screenshots."
    ),
    "code_received": (
        "Code block added.\n\n"
        "Send another code block, or type /done to continue to screenshots."
    ),
    "ask_screenshots": (
        "Now, please upload **screenshots of the output**.\n\n"
        "Send one or more images showing the execution output.\n"
        "Type /skip if you don't have screenshots, or /done when finished uploading."
    ),
    "screenshot_received": "Screenshot received. Send more or type /done when finished.",
    "ready_to_generate": (
        "**All information collected!**\n\n"
        "Ready to generate your practical report? Type /generate to create the document."
    ),
    "generating": "Generating your practical report. Please wait.",
    "generated_success": "Your practical report has been generated successfully.",
    "error": "An error occurred: {error}",
    "invalid_input": "Invalid input. {hint}",
    "cancelled": "Session cancelled. Type /start to begin again.",
    "help": (
        "**Help & Commands**\n\n"
        "/start - Begin a new practical report\n"
        "/cancel - Cancel current session\n"
        "/status - Show current progress\n"
        "/help - Show this help message\n"
        "/generate - Generate the document (when all fields complete)\n"
        "/skip - Skip uploading screenshots\n"
        "/done - Finish adding objectives, code blocks, or screenshots"
    ),
}

# Document formatting constants
DOCUMENT_FONT = "Times New Roman"
DOCUMENT_FONT_SIZE = 12
DOCUMENT_TITLE = "DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING"
DOCUMENT_HEADING = "Experiment"

# File size limits
MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5 MB
MAX_IMAGES_PER_SESSION = 10

# Groq model settings
GROQ_MODEL = "llama-3.1-8b-instant"
GROQ_LEARNING_OUTCOMES_PROMPT = """Given the following experiment aim and implementation code, generate exactly 5 concise learning outcomes.

Aim: {aim}

Code/Implementation:
{code}

Format the response as a numbered list (1. 2. 3. 4. 5.) with each outcome on a new line.
Each outcome should be:
- Concise (1-2 sentences)
- Start with an action verb (e.g., Understand, Implement, Analyze)
- Focus on what the student will learn

Generate only the numbered list, no additional text."""
