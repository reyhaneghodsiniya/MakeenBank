class TransactionRepositories(BaseRepositories):
    def __init__(self,pool):
        super().__init__(pool)
        
    async def add_transaction (self,user_id, transaction_type,transaction_category,amount):
     return await self.commit(
         '''
         INSERT INTO transaction (user_id, transaction_type,transaction_category,amount) VALUES (%s,%s,%s,%s)
         ''',
         (user_id, transaction_type,transaction_category,amount)
     )
    async def get_transacton_by_id(self,transaction_id):
     return await self.fetchone(
         '''
            SELECT * FROM transaction WHERE transaction_id=%s
         ''',
         (transaction_id,)
     )
    async def get_user_transction(self,user_id):
        return await self.fetchall(
            '''
                SELECT * FROM transactions
            ''',
            ()
        )
    async def get_all_transaction():
     pass
    async def get_user_recent_transaction():
      pass
    async def get_user_transaction_by_type():
     pass
    async def get_user_transaction_by_min_amount():
     pass
    async def get_user_transaction_count():
     pass
    async def get_transaction_by_date_range():
     pass
    async def get_user_transaction_by_date_range():
     pass


# هر کدوم از اینا که نیاز به منطق دارن وارد ترنزاکشنسرویس میشن