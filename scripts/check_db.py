import duckdb
import pandas as pd

# Define the path to your database file
DB_FILE = r'C:\coding\projects\personal_finance_tracker\dbt_project\dev.duckdb'

# Connect to the database
con = duckdb.connect(database=DB_FILE, read_only=False)

# Query the table and load it into a pandas DataFrame
df = con.execute("SELECT * FROM stg_sms_transactions").fetchdf()

df = con.execute("SELECT * FROM main.monthly_spned_by_category").fetchdf()

con.close()

# Print the first 10 rows
print(df.head(10))