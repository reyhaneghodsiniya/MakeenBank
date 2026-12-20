class User:
    def __init__(self,user_id,telegram_id,pin,account_number,created_at,balance,role,is_active,email=None):
        self.user_id = user_id
        self.telegram_id = telegram_id
        self.pin = pin
        self.account_number = account_number
        self.created_at = created_at
        self.balance = balance
        self.role = role
        self.is_active = is_active
        self.email = email