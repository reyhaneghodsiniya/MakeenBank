class ExpenseService(BaseService):
    def __init__(self,pool, shared_expense_repository,expense_participant_repository,transaction_service):
        super().__init__(pool)
        self.expense_repository = shared_expense_repository
        self.expense_participant_repository = expense_participant_repository
        self.transaction_service = transaction_service

    async def create_expense(self,creator_id,total_amount,users:list[dict]):
        self.validate_expense_share(total_amount,users)
        async with self.get_connection_and_transaction() as conn:
            await self.transaction_service.withdraw(creator_id,total_amount,conn)
            data={'creator_id':creator_id,'total_amount':total_amount}
            expense_id=await self.expense_repository.add_shared_expense(data,conn)
            if not any(user['user_id'] == creator_id for user in users):
                raise ValueError("Creator must be included in participants.")
            for user in users:
                participant = {**user, 'expense_id': expense_id} # اگه رول بک شد به هر دلیلی دیکشنری یوزر تغییر نکنه
                await self.expense_participant_repository.add_expense_participant(participant,conn)
            await self.expense_participant_repository.update_participant_paid_status(creator_id,expense_id,conn)
    
    def validate_expense_share(self, total_amount, users: list[dict]):
        result = 0
        for user in users:
            result += user['amount']
        if result != total_amount:
            raise ValueError("Total expense amount must equal the sum of user shares.")
        
    async def delete_expense(self, creator_id, expense_id):
        data = {'creator_id': creator_id,'expense_id': expense_id}
        async with self.get_connection_and_transaction() as conn:
            result = await self.expense_repository.attribute_exists(data, conn=conn)
            if not result:
                raise ValueError("Expense not found or creator is not authorized.")

            await self.expense_repository.delete_shared_expense(data,conn=conn)
    
    async def update_expense(self):
        pass
    