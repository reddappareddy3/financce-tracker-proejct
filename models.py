from datetime import datetime

class Transaction:
    def __init__(self, trans_id, trans_type, category, amount, date, description=""):
        self.id = trans_id
        self.type = trans_type
        self.category = category
        self.amount = amount
        self.date = date
        self.description = description
    
    def __str__(self):
        return f"{self.date} | {self.type.upper()} | {self.category} | ${self.amount:.2f} | {self.description}"
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'category': self.category,
            'amount': self.amount,
            'date': self.date,
            'description': self.description
        }

class Category:
    INCOME = ['Salary', 'Freelance', 'Investment', 'Gift', 'Other']
    EXPENSE = ['Food', 'Rent', 'Utilities', 'Transport', 'Entertainment', 'Shopping', 'Healthcare', 'Education', 'Other']
    
    @staticmethod
    def get_all_income():
        return Category.INCOME
    
    @staticmethod
    def get_all_expense():
        return Category.EXPENSE
    
    @staticmethod
    def is_valid(type_name, category):
        if type_name == 'income':
            return category in Category.INCOME
        elif type_name == 'expense':
            return category in Category.EXPENSE
        return False