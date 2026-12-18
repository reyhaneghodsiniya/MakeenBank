from telegram import Update
from telegram.ext import ContextTypes

async def start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    telegram_id = update.effective_user.id
    await update.message.reply_text(
        "wellcome to MakeenBank"
    )
    user, status = await user_service.check_user_for_login(telegram_id)
    if status == "register":
        context.user_data["state"] = "waiting_for_register"
        await update.message.reply_text("You don't have an account yet. Let's register!")

    elif status == "inactive":
        await update.message.reply_text("your account is deactive ")

    elif status == "login":
        context.user_data["state"] = "waiting_for_pin"
        await update.message.reply_text(" inter your pin :")
