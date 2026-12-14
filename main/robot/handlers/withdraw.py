async def withdraw_handler(update, context):

    if context.user_data.get("state") != "withdraw_amount":
        return

    amount = update.message.text

    try:
        await transaction_service.withdraw(
            context.user_data["user_id"],
            float(amount)
        )

        await update.message.reply_text("برداشت با موفقیت انجام شد.")

        context.user_data.pop("state", None)

    except ValueError as e:
        if str(e) == "Insufficient balance. Please enter a valid amount.":
            await update.message.reply_text(
                "موجودی کافی نیست. لطفاً مبلغ دیگری وارد کنید."
            )
            return
        
        
# ---