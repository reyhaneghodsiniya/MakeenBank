class ExpenseParticipantsRepository(BaseRepository):
    def __init__(pool):
        super().__init__(pool,ExpenseParticipants,'expense_participants')
        \
    async def add_expense_participant(self,data:dict,conn=None):
        await self.insert(data,conn)
        
    async def remove_expense_participant(self,user_id,expense_id,conn=None):
        data={'user_id':user_id,'expense_id':expense_id}
        await self.delete(data,conn)
        
    async def update_expense_participant_by_amount(self,user_id,expense_id,new_amount,conn=None):
        data={'user_id':user_id,'expense_id':expense_id}
        await self.update('amount',new_amount,data,conn)
        
    async def get_participants_by_expense_id():
        return await 
    async def update_participant_paid_stutus():
        pass
    async def get_user_debt():
        pass
    async def get_user_credit():
        pass