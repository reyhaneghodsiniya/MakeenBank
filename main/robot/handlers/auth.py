async def check_authentication(update, context):

    if not context.user_data.get("authenticated"):
        await update.message.reply_text(
            "لطفاً ابتدا وارد حساب خود شوید."
        )
        return False

    return True