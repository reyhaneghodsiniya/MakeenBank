class Transaction():
    def __init__(self,user_id,transaction_id,transaction_type,amount, created_at):
        self.transaction_id=transaction_id
        self.user_id=user_id
        self.transaction_type=transaction_type
        self.amount=amount
        self.created_at=created_at