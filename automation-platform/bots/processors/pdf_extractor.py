"""
PDF Extractor

Extracts text and structured data from PDF files
"""
import PyPDF2
import pdfplumber
import re
from typing import List, Dict, Optional
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extract text and data from PDF files"""
    
    def __init__(self):
        self.transaction_patterns = {
            # Common transaction patterns for bank statements
            'date': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'amount': r'\$?\d{1,3}(?:,\d{3})*(?:\.\d{2})?',
            'description': r'[A-Za-z0-9\s\-]+',
        }
    
    def extract_text(self, pdf_path: str) -> str:
        """
        Extract all text from PDF
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            Extracted text content
        """
        logger.info(f"Extracting text from {pdf_path}")
        
        text_content = ""
        
        try:
            # Try pdfplumber first (better for tables)
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_content += page_text + "\n"
            
            logger.info(f"Extracted {len(text_content)} characters using pdfplumber")
            
        except Exception as e:
            logger.warning(f"pdfplumber failed: {e}, trying PyPDF2")
            
            # Fallback to PyPDF2
            try:
                with open(pdf_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text_content += page_text + "\n"
                
                logger.info(f"Extracted {len(text_content)} characters using PyPDF2")
                
            except Exception as e2:
                logger.error(f"Both extraction methods failed: {e2}")
                raise
        
        return text_content
    
    def extract_tables(self, pdf_path: str) -> List[List[List[str]]]:
        """
        Extract tables from PDF
        
        Args:
            pdf_path: Path to PDF file
        
        Returns:
            List of tables (each table is a list of rows)
        """
        logger.info(f"Extracting tables from {pdf_path}")
        
        all_tables = []
        
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page_num, page in enumerate(pdf.pages):
                    tables = page.extract_tables()
                    if tables:
                        logger.info(f"Found {len(tables)} tables on page {page_num + 1}")
                        all_tables.extend(tables)
            
            logger.info(f"Total tables extracted: {len(all_tables)}")
            
        except Exception as e:
            logger.error(f"Failed to extract tables: {e}")
            raise
        
        return all_tables
    
    def parse_transactions(self, text: str) -> List[Dict]:
        """
        Parse bank transactions from extracted text
        
        Args:
            text: Extracted text from PDF
        
        Returns:
            List of transaction dictionaries
        """
        logger.info("Parsing transactions from text")
        
        transactions = []
        
        # Split into lines
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for lines that match transaction pattern
            # Date, Description, Amount
            
            # Extract date
            date_match = re.search(self.transaction_patterns['date'], line)
            if not date_match:
                continue
            
            date_str = date_match.group()
            
            # Extract amount (look for last occurrence)
            amount_matches = re.findall(self.transaction_patterns['amount'], line)
            if not amount_matches:
                continue
            
            amount_str = amount_matches[-1]  # Usually the last amount is the transaction amount
            
            # Extract description (text between date and amount)
            date_end = date_match.end()
            amount_start = line.rfind(amount_str)
            
            if amount_start > date_end:
                description = line[date_end:amount_start].strip()
            else:
                description = "Unknown"
            
            # Create transaction record
            transaction = {
                'date': date_str,
                'description': description,
                'amount': amount_str,
                'raw_line': line
            }
            
            transactions.append(transaction)
        
        logger.info(f"Parsed {len(transactions)} transactions")
        
        return transactions
    
    def parse_bank_statement_metadata(self, text: str) -> Dict:
        """
        Extract metadata from bank statement
        
        Args:
            text: Extracted text from PDF
        
        Returns:
            Dictionary with metadata
        """
        logger.info("Extracting statement metadata")
        
        metadata = {
            'bank_name': None,
            'account_number': None,
            'statement_period': None,
            'opening_balance': None,
            'closing_balance': None
        }
        
        lines = text.split('\n')
        
        for line in lines[:20]:  # Check first 20 lines for metadata
            line_upper = line.upper()
            
            # Bank name
            if 'BANK' in line_upper and not metadata['bank_name']:
                metadata['bank_name'] = line.strip()
            
            # Account number
            if 'ACCOUNT' in line_upper and 'NUMBER' in line_upper:
                # Extract account number (usually digits)
                account_match = re.search(r'\d{4,}', line)
                if account_match:
                    metadata['account_number'] = account_match.group()
            
            # Statement period
            if 'PERIOD' in line_upper or 'FROM' in line_upper:
                metadata['statement_period'] = line.strip()
            
            # Opening balance
            if 'OPENING' in line_upper or 'BEGINNING' in line_upper:
                amount_match = re.search(self.transaction_patterns['amount'], line)
                if amount_match:
                    metadata['opening_balance'] = amount_match.group()
            
            # Closing balance
            if 'CLOSING' in line_upper or 'ENDING' in line_upper:
                amount_match = re.search(self.transaction_patterns['amount'], line)
                if amount_match:
                    metadata['closing_balance'] = amount_match.group()
        
        logger.info(f"Extracted metadata: {metadata}")
        
        return metadata
    
    def extract_invoice_data(self, pdf_path: str) -> Dict:
        """
        Extract structured data from invoice PDF
        
        Args:
            pdf_path: Path to invoice PDF
        
        Returns:
            Dictionary with invoice data
        """
        logger.info(f"Extracting invoice data from {pdf_path}")
        
        text = self.extract_text(pdf_path)
        
        invoice_data = {
            'invoice_number': None,
            'invoice_date': None,
            'due_date': None,
            'vendor_name': None,
            'total_amount': None,
            'line_items': []
        }
        
        lines = text.split('\n')
        
        for line in lines:
            line_upper = line.upper()
            
            # Invoice number
            if 'INVOICE' in line_upper and 'NUMBER' in line_upper:
                invoice_match = re.search(r'#?\s*(\w+\d+)', line)
                if invoice_match:
                    invoice_data['invoice_number'] = invoice_match.group(1)
            
            # Invoice date
            if 'INVOICE DATE' in line_upper or 'DATE:' in line_upper:
                date_match = re.search(self.transaction_patterns['date'], line)
                if date_match:
                    invoice_data['invoice_date'] = date_match.group()
            
            # Due date
            if 'DUE DATE' in line_upper:
                date_match = re.search(self.transaction_patterns['date'], line)
                if date_match:
                    invoice_data['due_date'] = date_match.group()
            
            # Total amount
            if 'TOTAL' in line_upper or 'AMOUNT DUE' in line_upper:
                amount_match = re.search(self.transaction_patterns['amount'], line)
                if amount_match:
                    invoice_data['total_amount'] = amount_match.group()
        
        # Extract line items from tables
        tables = self.extract_tables(pdf_path)
        if tables:
            # Assume first table with >2 columns is line items
            for table in tables:
                if len(table) > 0 and len(table[0]) >= 3:
                    # Skip header row
                    for row in table[1:]:
                        if len(row) >= 3:
                            line_item = {
                                'description': row[0] if row[0] else '',
                                'quantity': row[1] if len(row) > 1 and row[1] else '',
                                'amount': row[-1] if row[-1] else ''  # Amount usually last column
                            }
                            invoice_data['line_items'].append(line_item)
                    break
        
        logger.info(f"Extracted invoice data: {invoice_data}")
        
        return invoice_data


# Example usage
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    extractor = PDFExtractor()
    
    # Example: Extract from bank statement
    pdf_path = "/path/to/bank_statement.pdf"
    
    if Path(pdf_path).exists():
        # Extract text
        text = extractor.extract_text(pdf_path)
        print(f"Extracted text length: {len(text)}")
        
        # Parse transactions
        transactions = extractor.parse_transactions(text)
        print(f"Found {len(transactions)} transactions")
        
        # Extract metadata
        metadata = extractor.parse_bank_statement_metadata(text)
        print(f"Metadata: {metadata}")
    else:
        print(f"PDF file not found: {pdf_path}")
