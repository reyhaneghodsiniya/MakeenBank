from main.service.baseservice import BaseServices
from decimal import Decimal

class ExpenseService(BaseServices):
    def __init__(self,pool, shared_expense_repository,expense_participant_repository,transaction_service,user_repository):
        super().__init__(pool)
        self.expense_repository = shared_expense_repository
        self.expense_participant_repository = expense_participant_repository
        self.transaction_service = transaction_service
        self.user_repository=user_repository
        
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
            await self.transaction_service.deposit(creator_id,expense.total_amount,conn=conn)
            data = {'creator_id': creator_id,'expense_id': expense_id}
            await self.expense_repository.delete_shared_expense(data,conn=conn)
    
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
                    result = await self.user_repository.user_exists(user_id,conn)
                    if not result:
                        raise ValueError("User does not exist in the bank.")
                    if user_id in participant:
                        raise ValueError("User is already a participant.")
                    new_user = {'user_id': user_id,'amount': amount,'expense_id': expense_id}
                    await self.expense_participant_repository.add_expense_participant( new_user, conn)
            if 'remove_user' in update:
                for user_id in update['remove_user']:
                    if user_id not in participant:
                        raise ValueError("User is not a participant.")
                    await self.expense_participant_repository.remove_expense_participant(user_id, expense_id, conn)
            
            participant = await self.expense_participant_repository.get_participants_by_expense_id(expense_id, conn)
            
            if 'update_users' in update:
                for user in update['update_users']:
                    user_id, amount = next(iter(user.items()))
                    if user_id not in participant:
                        raise ValueError("User is not a participant.")
                    await self.expense_participant_repository.update_expense_participant_by_amount(user_id, expense_id, amount,conn)
            await self.validate_expense(expense_id, conn)
# {'add_user':[{12:3000},{13,14000}],"total_amount":20000,'remove_user':[2,3,0000]}

    async def show_participants_expense(self,user_id,expense_id):
            async with self.get_connection_and_transaction() as conn:
                data = {'user_id':user_id,'expense_id': expense_id}
                result = await self.expense_participant_repository.attribute_exists(data, conn)
                if not result:
                    raise ValueError("Expense not found.")
                return await self.get_participants_by_expense_id(expense_id,conn)
    
    async def show_user_expense_id(self,user_id,conn=None):
        results=await self.expense_participant_repository.get_expense_by_user_id(user_id,conn)
        expenses=[]
        for result in results:
            expense=await self.show_expense_by_id(result.expense_id,conn)
            expenses.append(expense)
        return expenses
    
    async def show_expense_by_id(self,expense_id,conn=None):
        await self.expense_repository.get_expense_by_id(expense_id,conn) # اینستنس میده 

    async def participant_paid(self,expense_id,user_id):
        async with self.get_connection_and_transaction() as conn :
            expense_exists = await self.expense_repository.attribute_exists({'expense_id': expense_id},conn)# مهم
            data = {'user_id':user_id,'expense_id': expense_id}
            result = await self.expense_participant_repository.attribute_exists(data, conn) # for update
            if not result:
                raise ValueError("Expense not found.")
            user=await self.expense_participant_repository.get_user_expense_by_id(user_id,expense_id,conn)
            if user.is_paid:
                raise ValueError("This expense has already been paid.")
            expense=await self.expense_repository.get_expense_by_id(expense_id,conn)
            creator= await self.user_repository.get_user_by_id(expense.creator_id,conn)
            await self.transaction_service.transfer(user_id,creator.account_number,user.amount,conn)
            await self.expense_participant_repository.update_participant_paid_status(user_id, expense_id,conn)

    async def show_user_debt(self,user_id):
        async with self.get_connection_and_transaction() as conn:
            await conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            total_debt= await self.expense_participant_repository.get_total_user_debt(user_id,conn)
            details= await self.expense_participant_repository.get_user_debt_details(user_id,conn)
            result = f'{total_debt}\n'+'\n'.join(f'{user_id}:{amount}' for user_id, amount in details)
            return result

    async def show_user_credit(self,user_id):
        async with self.get_connection_and_transaction() as conn:
            await conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            total_debt= await self.expense_participant_repository.get_total_user_credit(user_id,conn)
            details= await self.expense_participant_repository.get_user_credit_details(user_id,conn)
            result = f'{total_debt}\n'+'\n'.join(f'{user_id}:{amount}' for user_id, amount in details)
            return result
    
