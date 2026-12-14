class Transaction:
    def __init__(self,transaction_id,user_id,transaction_type,amount,transaction_category,created_at):
        self.transaction_id = transaction_id
        self.user_id = user_id
        self.transaction_type = transaction_type
        self.amount = amount
        self.transaction_category = transaction_category
        self.created_at = created_at      
