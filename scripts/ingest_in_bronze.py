# scripts/ingest.py
import pandas as pd
import boto3
from io import StringIO
import os
from datetime import datetime

def upload_xml_to_minio(file_path, bucket_name, object_name):
    """Uploads a file to a MinIO bucket."""
    s3_client = boto3.client('s3',
                             endpoint_url='http://localhost:9000',
                             aws_access_key_id='minioadmin',
                             aws_secret_access_key='minioadmin')

    # Create bucket if it doesn't exist
    try:
        s3_client.head_bucket(Bucket=bucket_name)
    except:
        s3_client.create_bucket(Bucket=bucket_name)
    print(f"Using bucket: {bucket_name}")

    # Read the XML file
    with open(file_path, 'r', encoding='utf-8') as xml_file:
        xml_content = xml_file.read()

    # Prepare the XML content for upload
    csv_buffer = StringIO()
    csv_buffer.write(xml_content)
    csv_buffer.seek(0)

    s3_client.put_object(Bucket=bucket_name, Key=object_name, Body=csv_buffer.getvalue())
    print(f"Successfully uploaded {object_name} to {bucket_name}")

if __name__ == "__main__":
    
    sysdate = datetime.now().strftime('%Y%m%d')

    # Pattern match files with "sms_sysdate*" in the raw_files directory
    directory = r'C:\coding\projects\personal_finance_tracker\raw_files'
    file_path = None
    for file_name in os.listdir(directory):
        print(directory)
        print(os.listdir(directory))
        if file_name.startswith(f"sms-{sysdate}"):
            file_path = os.path.join(directory, file_name)
            print(file_path)
            object_name = file_name
            break

    if not file_path:
        raise FileNotFoundError(f"No file matching pattern 'sms_{sysdate}*' found in {directory}")
    upload_xml_to_minio(file_path, 'bronze', object_name)