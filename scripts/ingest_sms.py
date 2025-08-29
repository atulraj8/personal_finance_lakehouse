# scripts/ingest_sms.py
import xml.etree.ElementTree as ET
import pandas as pd
import duckdb
import re
from datetime import datetime

def parse_sms_xml(xml_file_path):
    """Parses an SMS XML file and extracts relevant messages."""
    tree = ET.parse(xml_file_path)
    root = tree.getroot()
    # The root is <smses>, and each SMS is a child <sms> element
    sms_list = []
    for sms in root.findall('sms'):
        body = sms.get('body')
        check_list = ['debited', 'spent', 'credited', 'sent', 'deducted', 'withdrawn', 'transferred', 'paid']
        # Check if the body contains any of the keywords
        if body and any(keyword in body.lower() for keyword in check_list):
            sms_data = {
                'timestamp_ms': int(sms.get('date')),
                'readable_date': sms.get('readable_date'),
                'address': sms.get('address'),
                'body': body
            }
            sms_list.append(sms_data)
    print(f"Extracted {len(sms_list)} financial SMS messages.")    
    return pd.DataFrame(sms_list)


def preprocess_sms_df(df):
    """Cleans and extracts transaction details from the SMS DataFrame."""
    print("Preprocessing SMS DataFrame...")
    print(df.head())
    # Regex to find amount (e.g., Rs. 500.00, Rs 500, INR 500)
    df['amount'] = df['body'].str.extract(r'(?:Rs\.?|INR)\s*([\d,]+\.?\d*)').iloc[:, 0].str.replace(',', '').astype(float)
    
    # Regex to find merchant (e.g., at ZOMATO, to SWIGGY)
    if df['body'].str.contains('debited|spent|sent', case=False, na=False).any():
        df['merchant'] = df['body'].str.extract(r'(?:at|to|on)\s+([A-Z\s]+)(?:\s|$)').iloc[:, 0].str.strip()
    
    if df['body'].str.contains('credited', case=False, na=False).any():
        df['received_from'] = df['body'].str.extract(r'to\s+([A-Z\s]+)(?:\s|$)').iloc[:, 0].str.strip()
    
    # Convert timestamp from milliseconds to a proper date
    df['transaction_dttm'] = df['timestamp_ms'].apply(lambda x: datetime.fromtimestamp(x / 1000).date())

    df['bank_name'] = df['address'].str.extract(r'-(\w+)').iloc[:, 0].fillna('UNKNOWN')
    
    def extract_status(body):
        body_lower = body.lower()
        if 'credited' in body_lower:
            return 'credited'
        elif 'debited' in body_lower:
            return 'debited'
        elif 'spent' in body_lower:
            return 'spent'
        elif 'sent' in body_lower:
            return 'sent'
        else:
            return 'unknown'

    df['status'] = df['body'].apply(extract_status)

    df['payment_source'] = df['body'].apply(lambda x: 'card' if 'card' in x.lower() else ('upi' if 'upi' in x.lower() else 'bank account'))

    # df['payment_number'] =df['body'].str.extract(r'(\d{4,})').iloc[:, 0].fillna('UNKNOWN')
    # Drop rows where we couldn't extract an amount
    df.dropna(subset=['amount'], inplace=True)
    
    # Select and rename final columns
    clean_df = df[['transaction_dttm', 'merchant', 'received_from','amount', 'body','bank_name','status','payment_source']].rename(columns={'body': 'description'})
    
    return clean_df

def load_to_staging(df, db_file, table_name):
    """Connects to DuckDB and inserts the DataFrame into a staging table."""
    con = duckdb.connect(database=db_file, read_only=False)
    # Use replace to overwrite the table on each run
    con.execute(f"CREATE OR REPLACE TABLE {table_name} AS SELECT * FROM df")
    con.close()
    print(f"Successfully loaded {len(df)} records into {table_name}.")


if __name__ == "__main__":
    XML_FILE = r'C:\coding\projects\personal_finance_tracker\raw_files\sms-20250818124035.xml' # Path to your SMS backup
    DB_FILE = r'C:\coding\projects\personal_finance_tracker\dbt_project\dev.duckdb'       # Path to your DuckDB database file
    STAGING_TABLE = 'stg_sms_transactions'

    raw_sms_df = parse_sms_xml(XML_FILE)
    clean_transactions_df = preprocess_sms_df(raw_sms_df)
    load_to_staging(clean_transactions_df, DB_FILE, STAGING_TABLE)