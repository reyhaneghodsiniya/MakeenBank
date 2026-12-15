class ExpenseParticipants:
    def __init__(self, participant_id, expense_id, user_id, amount, is_paid):
        self.participant_id = participant_id
        self.expense_id = expense_id
        self.user_id = user_id
        self.amount = amount
        self.is_paid = is_paid