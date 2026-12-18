async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = context.user_data.get("state")
    text = update.message.text
    if state == "waiting_for_pin":
        await login_handler(update, context)
    elif state == "waiting_for_register":
        await register_handler(update, context)

    elif text == "show balance":
        if not context.user_data.get("authenticated"):
            await update.message.reply_text("first login")
            await show_balance_handler(update, context)

    elif text == "transfer":
        await transfer_handler(update, context)

    else:
        await update.message.reply_text("لطفاً یک گزینه معتبر انتخاب کنید.")