import matplotlib.pyplot as plt
from fpdf import FPDF
import os

class Visualizer:
    @staticmethod
    def create_pie_chart(data, title="Spending by Category", filename="spending_pie.png"):
        """Create a pie chart from category data"""
        if not data:
            print("No data to visualize")
            return None
        
        categories = [item[0] for item in data]
        amounts = [item[1] for item in data]
        
        plt.figure(figsize=(10, 7))
        plt.pie(amounts, labels=categories, autopct='%1.1f%%', startangle=90)
        plt.title(title)
        plt.axis('equal')
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        return filename
    
    @staticmethod
    def create_bar_chart(data, title="Monthly Comparison", filename="monthly_bar.png"):
        """Create a bar chart from monthly data"""
        if not data:
            print("No data to visualize")
            return None
        
        categories = [item[0] for item in data]
        amounts = [item[1] for item in data]
        
        plt.figure(figsize=(10, 6))
        plt.bar(categories, amounts, color='skyblue', edgecolor='navy')
        plt.title(title)
        plt.xlabel('Category')
        plt.ylabel('Amount ($)')
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()
        return filename

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Finance Tracker Report', 0, 1, 'C')
        self.ln(10)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')
    
    def add_transactions(self, transactions):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'Transaction History', 0, 1, 'L')
        self.ln(5)
        
        self.set_font('Arial', 'B', 10)
        col_widths = [20, 30, 30, 30, 40]
        headers = ['ID', 'Type', 'Category', 'Amount', 'Description']
        for i, header in enumerate(headers):
            self.cell(col_widths[i], 10, header, 1, 0, 'C')
        self.ln()
        
        self.set_font('Arial', '', 9)
        for t in transactions[:20]:  # Limit to 20 for PDF
            self.cell(col_widths[0], 8, str(t[0]), 1, 0, 'C')
            self.cell(col_widths[1], 8, t[1], 1, 0, 'C')
            self.cell(col_widths[2], 8, t[2], 1, 0, 'C')
            self.cell(col_widths[3], 8, f"${t[3]:.2f}", 1, 0, 'R')
            desc = t[5][:20] if t[5] else ""
            self.cell(col_widths[4], 8, desc, 1, 0, 'L')
            self.ln()