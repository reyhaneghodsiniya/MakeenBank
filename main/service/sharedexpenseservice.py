from main.service.baseservice import BaseServices
from decimal import Decimal

class ExpenseService(BaseServices):
    def __init__(self,pool, shared_expense_repository,expense_participant_repository,transaction_service,user_repository,email_service):
        super().__init__(pool)
        self.expense_repository = shared_expense_repository
        self.expense_participant_repository = expense_participant_repository
        self.transaction_service = transaction_service
        self.user_repository=user_repository
        self.email_service = email_service
        
    async def create_expense(self,creator_id,total_amount,users:list[dict]):
        if not any(user['user_id'] == creator_id for user in users):
            raise ValueError("Creator must be included in participants.")
        self.validate_expense_share(total_amount,users)
        async with self.get_connection_and_transaction() as conn:
            await self.transaction_service.withdraw(creator_id,total_amount,None,conn)
            data={'creator_id':creator_id,'total_amount':total_amount}
            expense_id=await self.expense_repository.add_shared_expense(data,conn)
            for user in users:
                participant = {**user, 'expense_id': expense_id} # اگه رول بک شد به هر دلیلی دیکشنری یوزر تغییر نکنه
                await self.expense_participant_repository.add_expense_participant(participant,conn)
            await self.expense_participant_repository.update_participant_paid_status(creator_id,expense_id,conn)
        for user in users:
            try:
                email = await self.user_repository.get_user_email(user['user_id'])

                if email:
                    await self.email_service.send_email(
                        email,
                        "Shared Expense Created",
                        f"A shared expense has been created. "
                        f"Your share is {user['amount']}."
                    )
            except Exception:
                pass
        return expense_id


    def validate_expense_share(self, total_amount, users: list[dict]):
        total_amount = Decimal(str(total_amount))
        if total_amount <= 0:
            raise ValueError("Total amount must be positive.")
        if not users:
            raise ValueError("At least one participant is required.")
        user_ids = set()
        total_shares = Decimal("0")
        for user in users:
            user_id = user['user_id']
            amount = Decimal(str(user['amount']))
            if user_id in user_ids:
                raise ValueError("A user cannot be added more than once.")
            user_ids.add(user_id)
            if amount <= 0:
                raise ValueError("Each participant's share must be positive.")
            total_shares += amount
        if total_shares != total_amount:
            raise ValueError(
                "The sum of participant shares must equal the total amount."
            )
    
    async def validate_expense_update(self, creator_id, expense_id, conn):
        data = {'creator_id': creator_id,'expense_id': expense_id}
        result = await self.expense_repository.attribute_exists(data,conn=conn)
        if not result:
            raise ValueError("Expense not found or creator is not authorized.")
        paid_users = await self.expense_participant_repository.get_paid_participants(creator_id,expense_id,conn)
        if paid_users:
            raise ValueError("Cannot update expense after participants have paid.")
    
    async def delete_expense(self, creator_id, expense_id):
        async with self.get_connection_and_transaction() as conn:
            await self.validate_expense_update(creator_id,expense_id,conn )
            expense = await self.expense_repository.get_expense_by_id(expense_id,conn)
            participants = await self.expense_participant_repository.get_participants_by_expense_id( expense_id, conn)
            await self.transaction_service.deposit(creator_id,expense.total_amount,conn=conn)
            data = {'creator_id': creator_id,'expense_id': expense_id}
            await self.expense_repository.delete_shared_expense(data,conn=conn)
        for user_id in participants:
            try:
                email = await self.user_repository.get_user_email(user_id)
                await self.email_service.send_email(
                    email,
                    "Shared Expense Deleted",
                    f"Shared expense {expense_id} has been deleted."
                )
            except Exception:
                pass
            
    async def validate_expense(self,expense_id, conn=None):
        expense=await self.expense_repository.get_expense_by_id(expense_id,conn)
        participants = await self.expense_participant_repository.get_participant_objects_by_expense_id(expense_id, conn)
        total_shares = sum(user.amount for user in participants)
        if total_shares != expense.total_amount:
            raise ValueError("Invalid expense shares.")

    async def update_expense(self,creator_id, expense_id, update: dict):
        async with self.get_connection_and_transaction() as conn:
            await self.validate_expense_update(creator_id,expense_id,conn)
            participant = await self.expense_participant_repository.get_participants_by_expense_id(expense_id, conn)
            old_participants = await self.expense_participant_repository.get_participant_objects_by_expense_id(expense_id, conn)
            difference = 0
            if 'total_amount' in update:
                expense = await self.expense_repository.get_expense_by_id(expense_id, conn)
                old_amount = expense.total_amount
                new_amount = update['total_amount']
                difference = new_amount - old_amount
                if difference > 0:
                    await self.transaction_service.withdraw(creator_id, difference,None,conn)
                elif difference < 0:
                    await self.transaction_service.deposit(creator_id, abs(difference),None, conn)
                await self.expense_repository.edit_total_amount(new_amount, expense_id, conn)
            
            if 'add_user' in update:
                for user in update['add_user']:
                    user_id, amount = next(iter(user.items()))
                    if amount <= 0:
                        raise ValueError("Participant amount must be greater than zero.")
                    result = await self.user_repository.user_exists(user_id,conn)
                    if not result:
                        raise ValueError("User does not exist in the bank.")
                    if user_id in participant:
                        raise ValueError("User is already a participant.")
                    new_user = {'user_id': user_id,'amount': amount,'expense_id': expense_id}
                    await self.expense_participant_repository.add_expense_participant( new_user, conn)
                    participant.append(user_id)
            if 'remove_user' in update:
                for user_id in update['remove_user']:
                    if user_id not in participant:
                        raise ValueError("User is not a participant.")
                    await self.expense_participant_repository.remove_expense_participant(user_id, expense_id, conn)
            
            participant = await self.expense_participant_repository.get_participants_by_expense_id(expense_id, conn)
            
            if 'update_users' in update:
                for user in update['update_users']:
                    user_id, amount = next(iter(user.items()))
                    if amount <= 0:
                        raise ValueError("Participant amount must be greater than zero.")
                    if user_id not in participant:
                        raise ValueError("User is not a participant.")
                    await self.expense_participant_repository.update_expense_participant_by_amount(user_id, expense_id, amount,conn)
            await self.validate_expense(expense_id, conn)
            new_participants = await self.expense_participant_repository.get_participant_objects_by_expense_id(expense_id, conn)
        await self.send_update_expense_emails(creator_id,expense_id,old_participants,new_participants,difference)

# {'add_user':[{12:3000},{13,14000}],"total_amount":20000,'remove_user':[2,3,0000]}

    async def send_update_expense_emails(self, creator_id, expense_id,old_participants, new_participants, difference):
        old_users = {user.user_id: user.amount for user in old_participants}
        new_users = {user.user_id: user.amount for user in new_participants}
        users_to_notify = set(old_users) | set(new_users)
        users_to_notify.add(creator_id)
        for user_id in users_to_notify:
            if user_id == creator_id:
                subject = "Shared Expense Updated"
                if difference > 0:
                    message = f"Shared expense {expense_id} updated. {difference} withdrawn from your account."
                elif difference < 0:
                    message = f"Shared expense {expense_id} updated. {abs(difference)} deposited to your account."
                else:
                    message = f"Shared expense {expense_id} updated."
            elif user_id not in old_users:
                subject = "Added to Shared Expense"
                message = f"You were added to expense {expense_id}. Your share: {new_users[user_id]}"
            elif user_id not in new_users:
                subject = "Removed from Shared Expense"
                message = f"You were removed from expense {expense_id}."
            else:
                subject = "Shared Expense Updated"
                message = f"Expense {expense_id} updated. Your new share: {new_users[user_id]}"
            try:
                email = await self.user_repository.get_user_email(user_id)
                await self.email_service.send_email(
                    email, subject, message
                )
            except Exception:
                pass

    async def show_participants_expense(self,user_id,expense_id):
            async with self.get_connection_and_transaction() as conn:
                data = {'user_id':user_id,'expense_id': expense_id}
                result = await self.expense_participant_repository.attribute_exists(data, conn)
                if not result:
                    raise ValueError("Expense not found.")
                return await self.expense_participant_repository.get_participant_objects_by_expense_id(expense_id,conn)
    
    async def show_user_expense_id(self,user_id,conn=None):
        results=await self.expense_participant_repository.get_expense_by_user_id(user_id,conn)
        expenses=[]
        for result in results:
            expense=await self.show_expense_by_id(result.expense_id,conn)
            expenses.append(expense)
        return expenses
    
    async def show_expense_by_id(self,expense_id,conn=None):
        return await self.expense_repository.get_expense_by_id(expense_id,conn) # اینستنس میده 

    async def participant_paid(self,expense_id,user_id):
        async with self.get_connection_and_transaction() as conn :
            expense_exists = await self.expense_repository.attribute_exists({'expense_id': expense_id},conn)# مهم
            if not expense_exists:
                raise ValueError("Expense not found.")
            data = {'user_id':user_id,'expense_id': expense_id}
            result = await self.expense_participant_repository.attribute_exists(data, conn) # for update
            if not result:
                raise ValueError("You are not a participant in this expense.")
            user=await self.expense_participant_repository.get_user_expense_by_id(user_id,expense_id,conn)
            if user.is_paid:
                raise ValueError("This expense has already been paid.")
            expense=await self.expense_repository.get_expense_by_id(expense_id,conn)
            creator= await self.user_repository.get_user_by_id(expense.creator_id,conn)
            await self.transaction_service.transfer(user_id,creator.account_number,user.amount,None,conn)
            await self.expense_participant_repository.update_participant_paid_status(user_id, expense_id,conn)
        try:
            email = await self.user_repository.get_user_email(user_id)
            await self.email_service.send_email(
                email,
                "Shared Expense Paid",
                f"Your share of {user.amount} for expense {expense_id} has been paid."
            )
        except Exception:
            pass
        try:
            email = await self.user_repository.get_user_email(expense.creator_id)
            await self.email_service.send_email(
                email,
                "Shared Expense Payment Received",
                f"User {user_id} paid {user.amount} for expense {expense_id}."
            )
        except Exception:
            pass

    async def show_user_debt(self, user_id):
        async with self.get_connection_and_transaction() as conn:
            #  await conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            rows = await self.expense_participant_repository.get_user_debt_rows(user_id, conn)
            total_debt = sum(row[2] for row in rows)
            result = f'total amount: {total_debt}\n'
            for expense_id, account_number, amount, created_at in rows:
                result += f'expense_id: {expense_id}\naccount_number: {account_number}\namount: {amount}\ndate: {created_at}\n'
            return result
    async def show_user_credit(self, user_id):
        async with self.get_connection_and_transaction() as conn:
            rows = await self.expense_participant_repository.get_user_credit_rows(user_id, conn)
            total_credit = sum(row[2] for row in rows)
            result = f'total amount: {total_credit}\n'
            for expense_id, account_number, amount, created_at in rows:
                result += f'expense_id: {expense_id}\naccount_number: {account_number}\namount: {amount}\ndate: {created_at}\n'
            return result
