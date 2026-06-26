#!/usr/bin/env python3
"""
Personal Finance Tracker - CLI Application
Usage:
    python tracker.py add --type income/expense --category CATEGORY --amount AMOUNT [--desc DESCRIPTION]
    python tracker.py list
    python tracker.py summary [--month MM] [--year YYYY]
    python tracker.py visualize [--month MM] [--year YYYY]
    python tracker.py report [--month MM] [--year YYYY]
    python tracker.py delete --id ID
"""

import argparse
import sys
from datetime import datetime
from prettytable import PrettyTable
from database import Database
from models import Category
from visualizer import Visualizer, PDFReport

class FinanceTracker:
    def __init__(self):
        self.db = Database()
    
    def add_transaction(self, trans_type, category, amount, description=""):
        """Add a new transaction"""
        if not Category.is_valid(trans_type, category):
            print(f"Invalid category '{category}' for type '{trans_type}'")
            print(f"Available categories for {trans_type}: {Category.get_all_income() if trans_type == 'income' else Category.get_all_expense()}")
            return False
        
        if amount <= 0:
            print("Amount must be greater than 0")
            return False
        
        transaction_id = self.db.add_transaction(trans_type, category, amount, description)
        print(f"✅ Transaction added successfully! (ID: {transaction_id})")
        return True
    
    def list_transactions(self, limit=20):
        """List recent transactions"""
        transactions = self.db.get_all_transactions()
        
        if not transactions:
            print("No transactions found")
            return
        
        table = PrettyTable()
        table.field_names = ["ID", "Type", "Category", "Amount ($)", "Date", "Description"]
        
        for t in transactions[:limit]:
            table.add_row([t[0], t[1].capitalize(), t[2], f"{t[3]:.2f}", t[4][:10], t[5] or "-"])
        
        print(table)
        print(f"\n📊 Total transactions: {len(transactions)}")
    
    def show_summary(self, month=None, year=None):
        """Show monthly summary"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        summary = self.db.get_monthly_summary(month, year)
        
        income = 0
        expense = 0
        
        for trans_type, amount in summary:
            if trans_type == 'income':
                income = amount
            else:
                expense = amount
        
        balance = income - expense
        
        print(f"\n📊 Summary for {datetime(year, month, 1).strftime('%B %Y')}")
        print("-" * 40)
        print(f"💰 Total Income:  ${income:.2f}")
        print(f"💸 Total Expense: ${expense:.2f}")
        print(f"📈 Net Balance:   ${balance:.2f}")
        print("-" * 40)
        
        # Show category breakdown for expenses
        categories = self.db.get_category_breakdown(month, year)
        if categories:
            print("\n📂 Expense Breakdown by Category:")
            table = PrettyTable()
            table.field_names = ["Category", "Amount ($)"]
            for cat, amt in categories:
                table.add_row([cat, f"{amt:.2f}"])
            print(table)
    
    def visualize(self, month=None, year=None):
        """Generate visualizations"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        categories = self.db.get_category_breakdown(month, year)
        
        if not categories:
            print("No expense data to visualize")
            return
        
        # Create pie chart
        pie_file = Visualizer.create_pie_chart(
            categories, 
            f"Expenses - {datetime(year, month, 1).strftime('%B %Y')}",
            "spending_pie.png"
        )
        
        print(f"📊 Pie chart saved as: {pie_file}")
        
        # Show the chart (if running interactively)
        try:
            import matplotlib.pyplot as plt
            plt.imshow(plt.imread(pie_file))
            plt.axis('off')
            plt.show()
        except:
            pass
    
    def generate_report(self, month=None, year=None):
        """Generate PDF report"""
        if not month:
            month = datetime.now().month
        if not year:
            year = datetime.now().year
        
        transactions = self.db.get_all_transactions()
        
        if not transactions:
            print("No transactions to generate report")
            return
        
        pdf = PDFReport()
        pdf.add_page()
        
        # Add summary
        summary = self.db.get_monthly_summary(month, year)
        income = 0
        expense = 0
        for trans_type, amount in summary:
            if trans_type == 'income':
                income = amount
            else:
                expense = amount
        
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, f"Report for {datetime(year, month, 1).strftime('%B %Y')}", 0, 1, 'L')
        pdf.cell(0, 10, f"Total Income: ${income:.2f}", 0, 1, 'L')
        pdf.cell(0, 10, f"Total Expense: ${expense:.2f}", 0, 1, 'L')
        pdf.cell(0, 10, f"Net Balance: ${income - expense:.2f}", 0, 1, 'L')
        pdf.ln(10)
        
        # Add transactions
        pdf.add_transactions(transactions)
        
        # Save PDF
        filename = f"finance_report_{year}_{month}.pdf"
        pdf.output(filename)
        print(f"📄 PDF report generated: {filename}")
    
    def delete_transaction(self, transaction_id):
        """Delete a transaction by ID"""
        if self.db.delete_transaction(transaction_id):
            print(f"✅ Transaction {transaction_id} deleted successfully")
        else:
            print(f"❌ Transaction {transaction_id} not found")
    
    def close(self):
        self.db.close()

def main():
    parser = argparse.ArgumentParser(description="Personal Finance Tracker")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")
    
    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new transaction")
    add_parser.add_argument("--type", required=True, choices=["income", "expense"], help="Transaction type")
    add_parser.add_argument("--category", required=True, help="Transaction category")
    add_parser.add_argument("--amount", required=True, type=float, help="Transaction amount")
    add_parser.add_argument("--desc", default="", help="Transaction description")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List recent transactions")
    
    # Summary command
    summary_parser = subparsers.add_parser("summary", help="Show monthly summary")
    summary_parser.add_argument("--month", type=int, help="Month (1-12)")
    summary_parser.add_argument("--year", type=int, help="Year (YYYY)")
    
    # Visualize command
    vis_parser = subparsers.add_parser("visualize", help="Generate visualizations")
    vis_parser.add_argument("--month", type=int, help="Month (1-12)")
    vis_parser.add_argument("--year", type=int, help="Year (YYYY)")
    
    # Report command
    report_parser = subparsers.add_parser("report", help="Generate PDF report")
    report_parser.add_argument("--month", type=int, help="Month (1-12)")
    report_parser.add_argument("--year", type=int, help="Year (YYYY)")
    
    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a transaction")
    delete_parser.add_argument("--id", required=True, type=int, help="Transaction ID to delete")
    
    args = parser.parse_args()
    
    tracker = FinanceTracker()
    
    try:
        if args.command == "add":
            tracker.add_transaction(args.type, args.category, args.amount, args.desc)
        elif args.command == "list":
            tracker.list_transactions()
        elif args.command == "summary":
            tracker.show_summary(args.month, args.year)
        elif args.command == "visualize":
            tracker.visualize(args.month, args.year)
        elif args.command == "report":
            tracker.generate_report(args.month, args.year)
        elif args.command == "delete":
            tracker.delete_transaction(args.id)
        else:
            parser.print_help()
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        tracker.close()

if __name__ == "__main__":
    main()