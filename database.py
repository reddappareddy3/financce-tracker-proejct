import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="finance.db"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_table()
    
    def create_table(self):
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT CHECK(type IN ('income', 'expense')),
                category TEXT,
                amount REAL,
                date TEXT,
                description TEXT
            )
        """)
        self.conn.commit()
    
    def add_transaction(self, trans_type, category, amount, description=""):
        date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute("""
            INSERT INTO transactions (type, category, amount, date, description)
            VALUES (?, ?, ?, ?, ?)
        """, (trans_type, category, amount, date, description))
        self.conn.commit()
        return self.cursor.lastrowid
    
    def get_all_transactions(self):
        self.cursor.execute("SELECT * FROM transactions ORDER BY date DESC")
        return self.cursor.fetchall()
    
    def get_monthly_summary(self, month=None, year=None):
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        self.cursor.execute("""
            SELECT type, SUM(amount) 
            FROM transactions 
            WHERE strftime('%m', date) = ? AND strftime('%Y', date) = ?
            GROUP BY type
        """, (str(month).zfill(2), str(year)))
        return self.cursor.fetchall()
    
    def get_category_breakdown(self, month=None, year=None):
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        self.cursor.execute("""
            SELECT category, SUM(amount) 
            FROM transactions 
            WHERE type = 'expense' 
            AND strftime('%m', date) = ? AND strftime('%Y', date) = ?
            GROUP BY category
            ORDER BY SUM(amount) DESC
        """, (str(month).zfill(2), str(year)))
        return self.cursor.fetchall()
    
    def delete_transaction(self, transaction_id):
        self.cursor.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))
        self.conn.commit()
        return self.cursor.rowcount > 0
    
    def close(self):
        self.conn.close()