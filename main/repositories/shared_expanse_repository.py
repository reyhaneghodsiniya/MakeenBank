from main.models.shared_expenses import SharedExpenses
from main.repositories.base_repositories import BaseRepositories

class SharedExpensesRepository(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool,SharedExpenses,'shared_expenses')
    async def add_shared_expense(self,data:dict,conn=None):
       await self.insert(data,conn)

    async def edit_total_amount(self,new_total_amount,expense_id,conn=None):
        data={'total_amount':new_total_amount}
        await self.update({'expense_id':expense_id},data,conn)
        
<<<<<<< HEAD
    async def delete_shared_expence(self,expense_id,conn=None):
        data={'expense_id':expense_id}
        await self.delete(data,conn)
        
    async def count_user_shared_expence(self,user_id,conn=None):
        return await self.count('creator_id',user_id,conn)
    # هر کی چندتا دنگ ثبت کرده 
    async def get_user_expense_by_id(self,user_id,expence_id,conn=None):
        conditions={'creator_id':user_id,'expense_id':expence_id}
        return await self.get_by_attribute(conditions,conn)
=======
    async def delete_shared_expense(self,data,conn=None):
            await self.delete(data,conn)

    async def count_user_shared_expense(self,user_id,conn=None):
        return await self.count('creator_id',user_id,conn)
    
>>>>>>> origin/master
    
    async def get_expense_by_id(self,expence_id,conn=None):
        conditions={'expense_id':expence_id}
        return await self.get_by_attribute(conditions,conn)