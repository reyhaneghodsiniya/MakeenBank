class User():
    def __init__(self,user_id,telegram_id,pin,account_number,balance,created_at,role='user'):
        self.user_id=user_id
        self.telegram_id=telegram_id
        self.pin=pin  
        self.account_number=account_number
        self.balance=balance
        self.created_at=created_at
        self.role=role  
