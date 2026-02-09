"""
Bank Reconciliation Workflow

This workflow automates the bank reconciliation process:
1. Downloads bank statements via RPA bot
2. Extracts transactions using OCR
3. Matches with ERP system
4. Generates reconciliation report
5. Sends notifications
"""
from prefect import flow, task
from prefect.task_runners import ConcurrentTaskRunner
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import pandas as pd
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


@task(name="Download Bank Statement", retries=3, retry_delay_seconds=60)
def download_bank_statement(bank_name: str, start_date: datetime, end_date: datetime) -> str:
    """
    Download bank statement using RPA bot
    
    Args:
        bank_name: Name of the bank
        start_date: Statement start date
        end_date: Statement end date
    
    Returns:
        Path to downloaded statement file
    """
    logger.info(f"Downloading statement from {bank_name} for {start_date} to {end_date}")
    
    # Import the appropriate bot
    from bots.scrapers.bank_statement_bot import BankStatementBot
    
    bot = BankStatementBot(bank_name)
    try:
        statement_path = bot.download_statement(start_date, end_date)
        logger.info(f"Statement downloaded successfully: {statement_path}")
        return statement_path
    except Exception as e:
        logger.error(f"Failed to download statement: {e}")
        raise


@task(name="Extract Transactions from PDF", retries=2)
def extract_transactions(statement_file: str) -> pd.DataFrame:
    """
    Extract transactions from bank statement PDF using OCR
    
    Args:
        statement_file: Path to PDF statement
    
    Returns:
        DataFrame with extracted transactions
    """
    logger.info(f"Extracting transactions from {statement_file}")
    
    from bots.processors.pdf_extractor import PDFExtractor
    from bots.processors.ocr_processor import OCRProcessor
    
    # Extract text from PDF
    extractor = PDFExtractor()
    text_content = extractor.extract_text(statement_file)
    
    # If PDF is scanned, use OCR
    if not text_content or len(text_content.strip()) < 100:
        logger.info("PDF appears to be scanned, using OCR")
        ocr_processor = OCRProcessor()
        text_content = ocr_processor.process_pdf(statement_file)
    
    # Parse transactions
    transactions = extractor.parse_transactions(text_content)
    
    # Convert to DataFrame
    df = pd.DataFrame(transactions)
    logger.info(f"Extracted {len(df)} transactions")
    
    return df


@task(name="Clean and Validate Transactions")
def clean_and_validate(transactions: pd.DataFrame) -> pd.DataFrame:
    """
    Clean and validate extracted transactions
    
    Args:
        transactions: Raw transaction data
    
    Returns:
        Cleaned and validated DataFrame
    """
    logger.info("Cleaning and validating transactions")
    
    df = transactions.copy()
    
    # Standardize column names
    df.columns = df.columns.str.lower().str.strip()
    
    # Parse dates
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    
    # Parse amounts
    df['amount'] = df['amount'].replace(r'[\$,]', '', regex=True)
    df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
    
    # Classify transactions
    df['type'] = df.apply(lambda row: 'credit' if row['amount'] > 0 else 'debit', axis=1)
    
    # Remove invalid rows
    df = df.dropna(subset=['date', 'amount'])
    
    # Add validation flags
    df['is_valid'] = True
    df.loc[df['amount'] == 0, 'is_valid'] = False
    
    logger.info(f"Cleaned data: {len(df[df['is_valid']])} valid transactions")
    
    return df


@task(name="Fetch ERP Transactions")
async def fetch_erp_transactions(start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """
    Fetch transactions from ERP system
    
    Args:
        start_date: Start date
        end_date: End date
    
    Returns:
        DataFrame with ERP transactions
    """
    logger.info(f"Fetching ERP transactions from {start_date} to {end_date}")
    
    # This would connect to actual ERP system
    # For demonstration, using sample data
    
    from sqlalchemy import text
    from app.core.database import AsyncSessionLocal
    
    async with AsyncSessionLocal() as session:
        query = text("""
            SELECT 
                transaction_id,
                transaction_date as date,
                description,
                amount,
                transaction_type as type
            FROM transactions
            WHERE transaction_date BETWEEN :start_date AND :end_date
            ORDER BY transaction_date
        """)
        
        result = await session.execute(
            query,
            {"start_date": start_date, "end_date": end_date}
        )
        
        rows = result.fetchall()
        df = pd.DataFrame(rows, columns=result.keys())
        
    logger.info(f"Fetched {len(df)} ERP transactions")
    return df


@task(name="Match Transactions")
def match_transactions(bank_txns: pd.DataFrame, erp_txns: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Match bank transactions with ERP transactions
    
    Args:
        bank_txns: Bank transactions
        erp_txns: ERP transactions
    
    Returns:
        Tuple of (matched, unmatched_bank, unmatched_erp)
    """
    logger.info("Matching transactions")
    
    matched = []
    unmatched_bank = bank_txns.copy()
    unmatched_erp = erp_txns.copy()
    
    # Match by exact amount and date (±1 day tolerance)
    for idx, bank_row in bank_txns.iterrows():
        matches = erp_txns[
            (erp_txns['amount'].round(2) == bank_row['amount'].round(2)) &
            (abs((erp_txns['date'] - bank_row['date']).dt.days) <= 1)
        ]
        
        if len(matches) > 0:
            erp_match = matches.iloc[0]
            matched.append({
                'bank_transaction_id': idx,
                'erp_transaction_id': erp_match.name,
                'date': bank_row['date'],
                'amount': bank_row['amount'],
                'description': bank_row.get('description', ''),
                'match_confidence': 'high'
            })
            
            # Remove from unmatched
            unmatched_bank = unmatched_bank.drop(idx)
            unmatched_erp = unmatched_erp.drop(erp_match.name)
    
    matched_df = pd.DataFrame(matched)
    
    logger.info(f"Matched: {len(matched_df)}, Unmatched Bank: {len(unmatched_bank)}, Unmatched ERP: {len(unmatched_erp)}")
    
    return matched_df, unmatched_bank, unmatched_erp


@task(name="Generate Reconciliation Report")
def generate_report(
    matched: pd.DataFrame,
    unmatched_bank: pd.DataFrame,
    unmatched_erp: pd.DataFrame,
    output_path: str
) -> str:
    """
    Generate reconciliation report
    
    Args:
        matched: Matched transactions
        unmatched_bank: Unmatched bank transactions
        unmatched_erp: Unmatched ERP transactions
        output_path: Path to save report
    
    Returns:
        Path to generated report
    """
    logger.info("Generating reconciliation report")
    
    from datetime import datetime
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment
    
    wb = openpyxl.Workbook()
    
    # Summary sheet
    ws_summary = wb.active
    ws_summary.title = "Summary"
    
    summary_data = [
        ["Bank Reconciliation Report", ""],
        ["Generated on:", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        ["", ""],
        ["Metric", "Count"],
        ["Total Matched Transactions", len(matched)],
        ["Unmatched Bank Transactions", len(unmatched_bank)],
        ["Unmatched ERP Transactions", len(unmatched_erp)],
        ["", ""],
        ["Total Bank Amount", matched['amount'].sum() if len(matched) > 0 else 0],
        ["Total Discrepancy", (unmatched_bank['amount'].sum() - unmatched_erp['amount'].sum()) if len(unmatched_bank) > 0 else 0]
    ]
    
    for row in summary_data:
        ws_summary.append(row)
    
    # Style header
    ws_summary['A1'].font = Font(bold=True, size=14)
    
    # Matched transactions sheet
    if len(matched) > 0:
        ws_matched = wb.create_sheet("Matched Transactions")
        ws_matched.append(matched.columns.tolist())
        for _, row in matched.iterrows():
            ws_matched.append(row.tolist())
    
    # Unmatched bank transactions sheet
    if len(unmatched_bank) > 0:
        ws_unmatched_bank = wb.create_sheet("Unmatched Bank")
        ws_unmatched_bank.append(unmatched_bank.columns.tolist())
        for _, row in unmatched_bank.iterrows():
            ws_unmatched_bank.append(row.tolist())
    
    # Unmatched ERP transactions sheet
    if len(unmatched_erp) > 0:
        ws_unmatched_erp = wb.create_sheet("Unmatched ERP")
        ws_unmatched_erp.append(unmatched_erp.columns.tolist())
        for _, row in unmatched_erp.iterrows():
            ws_unmatched_erp.append(row.tolist())
    
    # Save workbook
    wb.save(output_path)
    logger.info(f"Report saved to {output_path}")
    
    return output_path


@task(name="Send Notification")
async def send_notification(report_path: str, summary: Dict):
    """
    Send notification about reconciliation results
    
    Args:
        report_path: Path to report file
        summary: Summary statistics
    """
    logger.info("Sending notification")
    
    from app.services.email_service import send_email
    from app.services.slack_service import send_slack_message
    
    message = f"""
    Bank Reconciliation Completed
    
    Matched: {summary['matched']}
    Unmatched Bank: {summary['unmatched_bank']}
    Unmatched ERP: {summary['unmatched_erp']}
    
    Report attached.
    """
    
    # Send email
    await send_email(
        to=["finance@company.com"],
        subject="Bank Reconciliation Report",
        body=message,
        attachments=[report_path]
    )
    
    # Send Slack notification
    await send_slack_message(
        channel="#finance",
        message=message
    )
    
    logger.info("Notifications sent")


@flow(
    name="Bank Reconciliation",
    description="Automated bank reconciliation workflow",
    task_runner=ConcurrentTaskRunner(),
    retries=1,
    retry_delay_seconds=300
)
async def bank_reconciliation_flow(
    bank_name: str = "Bank of America",
    reconciliation_date: datetime = None
):
    """
    Main bank reconciliation workflow
    
    Args:
        bank_name: Name of the bank
        reconciliation_date: Date to reconcile (defaults to yesterday)
    """
    if reconciliation_date is None:
        reconciliation_date = datetime.now() - timedelta(days=1)
    
    start_date = reconciliation_date.replace(day=1)
    end_date = reconciliation_date
    
    logger.info(f"Starting bank reconciliation for {bank_name} from {start_date} to {end_date}")
    
    try:
        # Step 1: Download bank statement
        statement_path = download_bank_statement(bank_name, start_date, end_date)
        
        # Step 2: Extract transactions
        bank_transactions = extract_transactions(statement_path)
        
        # Step 3: Clean and validate
        clean_bank_txns = clean_and_validate(bank_transactions)
        
        # Step 4: Fetch ERP transactions
        erp_transactions = await fetch_erp_transactions(start_date, end_date)
        
        # Step 5: Match transactions
        matched, unmatched_bank, unmatched_erp = match_transactions(
            clean_bank_txns,
            erp_transactions
        )
        
        # Step 6: Generate report
        output_path = f"/tmp/reconciliation_{reconciliation_date.strftime('%Y%m%d')}.xlsx"
        report_path = generate_report(matched, unmatched_bank, unmatched_erp, output_path)
        
        # Step 7: Send notifications
        summary = {
            'matched': len(matched),
            'unmatched_bank': len(unmatched_bank),
            'unmatched_erp': len(unmatched_erp)
        }
        
        await send_notification(report_path, summary)
        
        logger.info("Bank reconciliation completed successfully")
        
        return {
            'status': 'success',
            'report_path': report_path,
            'summary': summary
        }
        
    except Exception as e:
        logger.error(f"Bank reconciliation failed: {e}")
        raise


if __name__ == "__main__":
    # Test the workflow
    import asyncio
    asyncio.run(bank_reconciliation_flow())
