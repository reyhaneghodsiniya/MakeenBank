class TransactionRepositories(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool,Transactions)
        
    async def add_transaction (self,user_id, transaction_type,transaction_category,amount,conn=None):
     return await self.commit(
         '''
         INSERT INTO transactions (user_id, transaction_type,transaction_category,amount) VALUES (%s,%s,%s,%s)
         ''',
         (user_id, transaction_type,transaction_category,amount),
         conn=conn
     )
    async def get_transacton_by_id(self,transaction_id):
     return await self.fetchone(
         '''
            SELECT * FROM transactions WHERE transaction_id=%s
         ''',
         (transaction_id,)
     )
    async def get_user_transacton_by_id(self,transaction_id,user_id):
        return await self.fetchone(
         '''
            SELECT * FROM transactions WHERE transaction_id=%s AND user_id=%s
         ''',
         (transaction_id,user_id)
     )
    async def get_user_transactions(self,user_id):
        return await self.fetchall(
            '''
                SELECT * FROM transactions WHERE user_id=%s
            ''',
            (user_id,)
        )
    async def get_all_transactions(self):
        return await self.fetchall(
            '''
                SELECT * FROM transactions
            ''',
        )
    async def get_recent_transactions(self, user_id):
        return await self.fetchall(
            """
                SELECT * FROM transactions WHERE user_id = %s
                AND created_at >= NOW() - INTERVAL '1 month'
                ORDER BY created_at DESC
            """,
            (user_id,)
        )
    async def recent_transactions(self):
        return await self.fetchall(
            '''
                SELECT * FROM transaction WHERE created_at>= NOW()-INTERVAL '1 month'
                ORDER BY created_at DESC
            '''
            
        )
    async def get_user_transactions_by_type(self,user_id,transaction_type):
        return await self.fetchall(
           '''
                SELECT * FROM transactions
                WHERE user_id=%s
                AND transaction_type=%s
           ''',
           (user_id,transaction_type)
        )
    async def get_user_transaction_count(self,user_id):
        return await self.fetchone(
            '''
                SELECT COUNT(*) FROM transactions WHERE user_id=%s
            ''',
            (user_id,)
        )
    async def get_transaction_by_date_range(self,start_date,end_date):
        return await self.fetchall(
            '''
                SELECT * FROM transactions WHERE created_at=>%s
                AND created_at=< %s
            ''',
            (start_date,end_date)
            
        )
    async def get_user_transaction_by_date_range(self,user_id,start_date,end_date):
        return await self.fetchall(
            '''
                SELECT * FROM transactions WHERE user_id=%s
                AND created_at=> %s
                AND created_at=< %s
            ''',
            (user_id,start_date,end_date)
            
        )


# هر کدوم از اینا که نیاز به منطق دارن وارد ترنزاکشنسرویس میشن