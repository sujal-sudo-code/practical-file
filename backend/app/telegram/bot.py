"""Telegram bot for practical file generation."""

import logging
import tempfile
from pathlib import Path

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from .session_manager import SessionManager
from ..models.user_session import FormStep
from ..services.ai_service import GroqClient
from ..services.generator import DocumentGenerator
from ..utils.config import Config
from ..utils.constants import BOT_MESSAGES
from ..utils.file_manager import FileManager
from ..utils.validators import FieldValidator


logger = logging.getLogger(__name__)


class TelegramBot:
    """Telegram bot for practical report generation."""

    def __init__(self, config: Config):
        """Initialize the bot."""
        self.config = config
        self.session_manager = SessionManager()
        self.ai_service = GroqClient(config.groq_api_key)
        self.doc_generator = DocumentGenerator(self.ai_service)
        self.application: Application = None
        
        import asyncio
        self._generate_semaphore = asyncio.Semaphore(5)

        FileManager.ensure_directories()

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /start command."""
        user_id = update.message.from_user.id
        user_name = update.message.from_user.first_name or "Friend"

        self.session_manager.create_session(user_id)

        await update.message.reply_text(BOT_MESSAGES["welcome"], parse_mode="Markdown")

        session = self.session_manager.get_session(user_id)
        session.current_step = FormStep.EXPERIMENT_NO
        self.session_manager.update_session(user_id, session)

        await update.message.reply_text(BOT_MESSAGES["ask_experiment_no"], parse_mode="Markdown")
        logger.info(f"Started session for user {user_id} ({user_name})")

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /cancel command."""
        user_id = update.message.from_user.id

        FileManager.cleanup_user_files(user_id)
        self.session_manager.clear_session(user_id)

        await update.message.reply_text(BOT_MESSAGES["cancelled"], parse_mode="Markdown")
        logger.info(f"Cancelled session for user {user_id}")

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /status command."""
        user_id = update.message.from_user.id
        session = self.session_manager.get_session(user_id)

        if not session:
            await update.message.reply_text("No active session. Type /start to begin.")
            return

        completed, total = session.get_progress()
        percentage = (completed / total) * 100
        progress_bar = "#" * completed + "-" * (total - completed)

        message = (
            f"**Progress**: {completed}/{total} fields completed\n\n"
            f"[{progress_bar}] {percentage:.0f}%\n\n"
            f"Current step: {session.current_step.value}"
        )
        await update.message.reply_text(message, parse_mode="Markdown")

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /help command."""
        await update.message.reply_text(BOT_MESSAGES["help"], parse_mode="Markdown")

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle text and image messages."""
        user_id = update.message.from_user.id
        session = self.session_manager.get_session(user_id)

        if not session:
            await update.message.reply_text("No active session. Type /start to begin.")
            return

        if update.message.text:
            await self._handle_text_input(update, context, user_id, session)
            return

        if update.message.photo:
            await self._handle_image_upload(update, context, user_id, session)

    async def _handle_text_input(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        user_id: int,
        session,
    ) -> None:
        """Handle text input based on current step."""
        text = update.message.text.strip()
        
        if len(text) > 10000:
            await update.message.reply_text("Input exceeded absolute server limits (10k chars). Request dropped.")
            return
            
        command = text.lower()
        current_step = session.current_step

        if current_step == FormStep.MORE_OBJECTIVES:
            await self._handle_additional_objectives(update, user_id, session, text, command)
            return

        if current_step == FormStep.MORE_CODES:
            await self._handle_additional_codes(update, user_id, session, text, command)
            return

        if current_step in {FormStep.SCREENSHOTS, FormStep.READY_TO_GENERATE}:
            await self._handle_screenshot_commands(update, user_id, session, command)
            return

        step_to_field = {
            FormStep.EXPERIMENT_NO: "experiment_no",
            FormStep.STUDENT_NAME: "student_name",
            FormStep.UID: "uid",
            FormStep.BRANCH: "branch",
            FormStep.SECTION: "section",
            FormStep.SEMESTER: "semester",
            FormStep.DATE_OF_PERFORMANCE: "date_of_performance",
            FormStep.SUBJECT_NAME: "subject_name",
            FormStep.SUBJECT_CODE: "subject_code",
            FormStep.AIM: "aim",
            FormStep.OBJECTIVE: "objective",
            FormStep.CODE: "code",
        }

        field_name = step_to_field.get(current_step)
        if not field_name:
            return

        is_valid, result = FieldValidator.validate_field(field_name, text)
        if not is_valid:
            await update.message.reply_text(
                BOT_MESSAGES["invalid_input"].format(hint=result),
                parse_mode="Markdown",
            )
            return

        setattr(session.student_data, field_name, result)
        next_step = session.next_step()
        session.current_step = next_step
        self.session_manager.update_session(user_id, session)

        if next_step == FormStep.MORE_OBJECTIVES:
            await update.message.reply_text(BOT_MESSAGES["ask_more_objectives"], parse_mode="Markdown")
        elif next_step == FormStep.MORE_CODES:
            await update.message.reply_text(BOT_MESSAGES["ask_more_codes"], parse_mode="Markdown")
        elif next_step == FormStep.SCREENSHOTS:
            await update.message.reply_text(BOT_MESSAGES["ask_screenshots"], parse_mode="Markdown")
        elif next_step == FormStep.READY_TO_GENERATE:
            await self._show_ready_to_generate(update)
        else:
            await self._send_field_question(update, next_step)

    async def _handle_additional_objectives(
        self,
        update: Update,
        user_id: int,
        session,
        text: str,
        command: str,
    ) -> None:
        """Handle additional objectives after the first objective is collected."""
        if command == "/done":
            session.current_step = FormStep.CODE
            self.session_manager.update_session(user_id, session)
            await update.message.reply_text(BOT_MESSAGES["ask_code"], parse_mode="Markdown")
            return

        is_valid, result = FieldValidator.validate_field("objective", text)
        if not is_valid:
            await update.message.reply_text(
                BOT_MESSAGES["invalid_input"].format(hint=result),
                parse_mode="Markdown",
            )
            return

        session.student_data.extra_objectives.append(result)
        self.session_manager.update_session(user_id, session)
        await update.message.reply_text(BOT_MESSAGES["objective_received"], parse_mode="Markdown")

    async def _handle_additional_codes(
        self,
        update: Update,
        user_id: int,
        session,
        text: str,
        command: str,
    ) -> None:
        """Handle additional code blocks after the first code section is collected."""
        if command == "/done":
            session.current_step = FormStep.SCREENSHOTS
            self.session_manager.update_session(user_id, session)
            await update.message.reply_text(BOT_MESSAGES["ask_screenshots"], parse_mode="Markdown")
            return

        is_valid, result = FieldValidator.validate_field("code", text)
        if not is_valid:
            await update.message.reply_text(
                BOT_MESSAGES["invalid_input"].format(hint=result),
                parse_mode="Markdown",
            )
            return

        session.student_data.extra_codes.append(result)
        self.session_manager.update_session(user_id, session)
        await update.message.reply_text(BOT_MESSAGES["code_received"], parse_mode="Markdown")

    async def _handle_screenshot_commands(
        self,
        update: Update,
        user_id: int,
        session,
        command: str,
    ) -> None:
        """Handle text commands while in the screenshot stage."""
        if command in {"/skip", "/done"}:
            session.current_step = FormStep.READY_TO_GENERATE
            self.session_manager.update_session(user_id, session)
            await self._show_ready_to_generate(update)
            return

        await update.message.reply_text(
            "Please upload screenshots now, or type /done to continue without adding more.",
        )

    async def _handle_image_upload(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE,
        user_id: int,
        session,
    ) -> None:
        """Handle image upload."""
        if session.current_step not in {FormStep.SCREENSHOTS, FormStep.READY_TO_GENERATE}:
            await update.message.reply_text(
                "Please complete all text fields first before uploading images."
            )
            return

        if len(session.screenshots) >= 10:
            await update.message.reply_text("Maximum 10 images allowed. Type /done to proceed.")
            return

        try:
            photo = update.message.photo[-1]
            file = await context.bot.get_file(photo.file_id)

            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
                await file.download_to_memory(tmp)
                tmp_path = tmp.name

            saved_path = FileManager.save_image(user_id, tmp_path)
            session.screenshots.append(saved_path)
            session.current_step = FormStep.SCREENSHOTS
            self.session_manager.update_session(user_id, session)

            screenshot_count = len(session.screenshots)
            await update.message.reply_text(
                f"{BOT_MESSAGES['screenshot_received']}\n({screenshot_count}/10 uploaded)",
                parse_mode="Markdown",
            )
            logger.info(f"Saved image for user {user_id}")

        except Exception as e:
            logger.error(f"Failed to save image: {e}")
            await update.message.reply_text(f"Failed to save image: {str(e)}")

    async def _send_field_question(self, update: Update, step: FormStep) -> None:
        """Send question for a specific field."""
        questions = {
            FormStep.EXPERIMENT_NO: BOT_MESSAGES["ask_experiment_no"],
            FormStep.STUDENT_NAME: BOT_MESSAGES["ask_student_name"],
            FormStep.UID: BOT_MESSAGES["ask_uid"],
            FormStep.BRANCH: BOT_MESSAGES["ask_branch"],
            FormStep.SECTION: BOT_MESSAGES["ask_section"],
            FormStep.SEMESTER: BOT_MESSAGES["ask_semester"],
            FormStep.DATE_OF_PERFORMANCE: BOT_MESSAGES["ask_date"],
            FormStep.SUBJECT_NAME: BOT_MESSAGES["ask_subject_name"],
            FormStep.SUBJECT_CODE: BOT_MESSAGES["ask_subject_code"],
            FormStep.AIM: BOT_MESSAGES["ask_aim"],
            FormStep.OBJECTIVE: BOT_MESSAGES["ask_objective"],
            FormStep.CODE: BOT_MESSAGES["ask_code"],
        }

        question = questions.get(step, "Please provide the required information:")
        await update.message.reply_text(question, parse_mode="Markdown")

    async def _show_ready_to_generate(self, update: Update) -> None:
        """Show ready to generate message."""
        await update.message.reply_text(BOT_MESSAGES["ready_to_generate"], parse_mode="Markdown")

    async def generate(self, update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Handle /generate command."""
        user_id = update.message.from_user.id
        session = self.session_manager.get_session(user_id)

        if not session or not session.student_data.is_complete():
            await update.message.reply_text(
                "Please complete all required fields first.\nType /start to begin."
            )
            return

        await update.message.reply_text(BOT_MESSAGES["generating"], parse_mode="Markdown")

        try:
            import uuid
            
            async with self._generate_semaphore:
                doc_bytes = self.doc_generator.generate_document(
                    session.student_data,
                    session.screenshots,
                )

            filename = f"Practical_{uuid.uuid4().hex}"
            file_path = FileManager.save_document(user_id, doc_bytes, filename)

            # Send DOCX
            with open(file_path, "rb") as doc_file:
                await update.message.reply_document(
                    document=doc_file,
                    filename=Path(file_path).name,
                    caption=BOT_MESSAGES["generated_success"],
                )

            # Generate and Send PDF (Windows only — docx2pdf requires MS Word or LibreOffice)
            import platform
            import os

            pdf_path = file_path.replace(".docx", ".pdf")
            if platform.system() == "Windows":
                import asyncio as _asyncio
                import subprocess
                import sys
                try:
                    process = await _asyncio.create_subprocess_exec(
                        sys.executable, "-m", "docx2pdf", file_path, pdf_path,
                        stdout=subprocess.PIPE,
                        stderr=subprocess.PIPE,
                    )
                    await process.communicate()

                    if Path(pdf_path).exists():
                        with open(pdf_path, "rb") as pdf_file:
                            await update.message.reply_document(
                                document=pdf_file,
                                filename=Path(pdf_path).name,
                                caption="Here is the PDF version. 📄",
                            )
                    else:
                        logger.error(f"PDF generation failed, file not found: {pdf_path}")
                        await update.message.reply_text(
                            "⚠️ PDF conversion failed. The DOCX file above is your report."
                        )
                except Exception as pdf_err:
                    logger.error(f"PDF conversion error: {pdf_err}")
                    await update.message.reply_text(
                        "⚠️ PDF conversion failed. The DOCX file above is your report."
                    )
            else:
                # Linux/cloud environment — docx2pdf not available without LibreOffice
                logger.info("PDF generation skipped: not supported on this platform (Linux)")
                await update.message.reply_text(
                    "ℹ️ PDF export is not available on this server. "
                    "You can convert the DOCX to PDF using Word, LibreOffice, or any free online converter."
                )

            # Cleanup output files
            try:
                if Path(file_path).exists():
                    os.remove(file_path)
                if Path(pdf_path).exists():
                    os.remove(pdf_path)
            except Exception as cleanup_err:
                logger.error(f"Failed to cleanup output files: {cleanup_err}")

            logger.info(f"Generated and sent document for user {user_id}")

            FileManager.cleanup_user_files(user_id)
            self.session_manager.clear_session(user_id)

            await update.message.reply_text(
                "You can now type /start to generate another report."
            )

        except Exception as e:
            logger.error(f"Document generation failed for user {user_id}: {e}")
            await update.message.reply_text(BOT_MESSAGES["error"].format(error=str(e)))

    def create_app(self) -> Application:
        """Create and configure the Telegram application."""
        self.application = Application.builder().token(self.config.bot_token).build()

        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("cancel", self.cancel))
        self.application.add_handler(CommandHandler("status", self.status))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("generate", self.generate))
        self.application.add_handler(
            MessageHandler(filters.TEXT | filters.PHOTO, self.handle_message)
        )

        logger.info("Telegram bot application created successfully")
        return self.application

    async def run(self) -> None:
        """Run the bot."""
        if not self.application:
            self.create_app()

        logger.info("Starting Telegram bot...")
        await self.application.run_polling()


def create_bot(config: Config) -> TelegramBot:
    """Create a TelegramBot instance."""
    return TelegramBot(config)
