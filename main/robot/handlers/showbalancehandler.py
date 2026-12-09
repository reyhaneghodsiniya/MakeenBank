from robot.handlers.auth import check_authentication


async def show_balance(update, context):

    if not await check_authentication(update, context):
        return

    user_id = context.user_data["user_id"]

    balance = await user_service.show_balance(user_id)

    await update.message.reply_text(f"Balance: {balance}")