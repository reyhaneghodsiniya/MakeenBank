from main.models.expense_participants import ExpenseParticipants
from main.repositories.base_repositories import BaseRepositories
class ExpenseParticipantsRepository(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool,ExpenseParticipants,'expense_participants')

    async def add_expense_participant(self,data:dict,conn=None):
        await self.insert(data,None,conn)
        
    async def remove_expense_participant(self,user_id,expense_id,conn=None):
        data={'user_id':user_id,'expense_id':expense_id}
        await self.delete(data,conn)
        
    async def update_expense_participant_by_amount(self,user_id,expense_id,new_amount,conn=None):
        data={'user_id':user_id,'expense_id':expense_id}
        await self.update('amount',new_amount,data,conn)
    
    async def get_participants_by_expense_id(self,expense_id,conn=None):
        data={'expense_id':expense_id}
        result= await self.get_all_by_attribute(data,conn)
        users=[user.user_id for user in result]
        return users
    async def get_participant_objects_by_expense_id(self, expense_id, conn=None):
        data = {'expense_id': expense_id}
        return await self.get_all_by_attribute(data, conn)

    async def update_participant_paid_status(self,user_id,expense_id,conn=None):
        data={'user_id':user_id,'expense_id':expense_id}
        await self.update('is_paid',True,data,conn)
    
    async def get_paid_participants(self, creator_id, expense_id, conn=None):
        conditions = {'is_paid': True,'expense_id': expense_id}
        participants = await self.get_all_by_attribute(conditions, conn)
        return any(user.user_id != creator_id for user in participants)
    
    async def get_expense_by_user_id(self,user_id,conn=None):
        data={'user_id':user_id}
        return await self.get_all_by_attribute(data,conn)

    async def get_user_expense_by_id(self,user_id,expense_id,conn=None):
        conditions={'user_id':user_id,'expense_id':expense_id}
        return await self.get_by_attribute(conditions,conn)
    
    async def get_user_debt_rows(self, user_id, conn=None):
        return await self.fetchall(
            '''
                SELECT se.expense_id, u.account_number, ep.amount, se.created_at
                FROM expense_participants AS ep
                JOIN shared_expenses AS se ON ep.expense_id = se.expense_id
                JOIN users AS u ON u.user_id = se.creator_id
                WHERE ep.user_id = %s AND ep.is_paid = FALSE
                ORDER BY se.created_at DESC, se.expense_id DESC;
            ''',
            (user_id,),
            conn=conn
        )

    async def get_user_credit_rows(self, user_id, conn=None):
        return await self.fetchall(
            '''
                SELECT se.expense_id, u.account_number, ep.amount, se.created_at
                FROM shared_expenses AS se
                JOIN expense_participants AS ep ON se.expense_id = ep.expense_id
                JOIN users AS u ON u.user_id = ep.user_id
                WHERE se.creator_id = %s
                AND ep.user_id != se.creator_id
                AND ep.is_paid = FALSE
                ORDER BY se.created_at DESC, se.expense_id DESC, u.account_number;
            ''',
            (user_id,),
            conn=conn
        )
    
    
    # async def get_total_user_debt(self,user_id,conn=None):
    #     result= await self.fetchone(
    #         '''
    #             SELECT COALESCE(SUM(amount), 0) FROM expense_participants WHERE user_id= %s AND is_paid= %s
    #         ''',
    #         (user_id,False),
    #         conn=conn 
    #     )
    #     return result[0]
     
    # async def get_user_debt_details(self,user_id,conn=None):
    #     return await self.fetchall( # لیستی از تاپل هاست موثع نمایش حواست باشه
    #         '''
    #             SELECT se.creator_id, SUM(ep.amount) AS total_debt
    #             FROM expense_participants AS ep
    #             JOIN shared_expenses AS se ON ep.expense_id = se.expense_id
    #             WHERE ep.user_id = %s
    #             AND ep.is_paid = %s
    #             GROUP BY se.creator_id;
    #         ''',
    #         (user_id,False),
    #         conn=conn  
    #     )
    
    # async def get_total_user_credit(self,user_id,conn=None):
    #     result=await self.fetchone(
    #         '''
    #             SELECT COALESCE(SUM(ep.amount), 0) FROM expense_participants AS ep
    #             JOIN shared_expenses AS se on ep.expense_id=se.expense_id
    #             WHERE se.creator_id=%s AND ep.is_paid=%s
                
    #         ''',
    #         (user_id,False),
    #         conn=conn  
    #     )
    #     return result[0]
    
    # async def get_user_credit_details(self,user_id,conn=None):
    #         return await self.fetchall(# لیستی از تاپل هاست موثع نمایش حواست باش
    #         '''
    #             SELECT ep.user_id ,SUM(ep.amount) AS total_credit FROM shared_expenses AS se
    #             JOIN expense_participants AS ep ON se.expense_id = ep.expense_id
    #             WHERE se.creator_id = %s AND ep.user_id != se.creator_id AND ep.is_paid = FALSE
    #             GROUP BY ep.user_id;
    #         ''',
    #         (user_id,),
    #         conn=conn  
    #     )
