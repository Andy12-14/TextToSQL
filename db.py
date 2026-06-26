import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# ==============================================================================
# PREREQUISITES:
# Install the required libraries via your terminal:
# pip install pandas sqlalchemy psycopg2-binary
# ==============================================================================

# 1. Configuration: Set your PostgreSQL connection details here
# Change these to match your actual PostgreSQL server credentials.
# If you are using a local Postgres server, 'localhost' is correct.
DB_USER = "postgres"           # Your PostgreSQL username
DB_PASSWORD = "Christiane"  # Your PostgreSQL password
DB_HOST = "localhost"          # Server address (e.g., localhost or an AWS/Cloud IP)
DB_PORT = "5432"               # Default PostgreSQL port is 5432
DB_NAME = "microfinance_db"    # The name of the database you created

CSV_FILE = "microfinance_retirees_Abidjan.csv"
TABLE_NAME = "retirees_abidjan" # What you want the table to be named in SQL

def load_csv_to_postgres():
    print(f"Reading {CSV_FILE} into memory...")
    
    try:
        # Load the CSV into a pandas DataFrame
        df = pd.read_csv(CSV_FILE)
        print(f"Successfully loaded {len(df)} rows and {len(df.columns)} columns.")
        
        # Clean up column names (PostgreSQL prefers lowercase, no spaces)
        # Your CSV looks clean already, but this is a good safety measure
        df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]

        # Convert date columns to actual datetime objects so Postgres treats them as DATEs
        if 'application_date' in df.columns:
            df['application_date'] = pd.to_datetime(df['application_date']).dt.date

    except FileNotFoundError:
        print(f"Error: Could not find {CSV_FILE}. Ensure it's in the same folder.")
        return

    # 2. Build the connection string
    # Format: postgresql+psycopg2://user:password@host:port/dbname
    connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    print("\nConnecting to PostgreSQL...")
    try:
        # Create the SQLAlchemy engine
        engine = create_engine(connection_string)
        
        # 3. Push the data to PostgreSQL
        print(f"Writing data to table '{TABLE_NAME}'...")
        
        # if_exists='replace' means it will drop the table and recreate it if you run this script twice.
        # Use if_exists='append' if you want to add new rows to an existing table.
        df.to_sql(
            name=TABLE_NAME, 
            con=engine, 
            if_exists='replace', 
            index=False # We don't need the pandas index column (0, 1, 2...) in our database
        )
        print("Data successfully loaded into PostgreSQL!")
        
        # 4. Verification Step: Read a quick count back from the database
        with engine.connect() as connection:
            count = pd.read_sql(f"SELECT COUNT(*) FROM {TABLE_NAME}", con=connection)
            print(f"Verification: Found {count.iloc[0,0]} rows in the '{TABLE_NAME}' database table.")

    except SQLAlchemyError as e:
        print("\nDatabase Connection or Write Error:")
        print(f"Please check if your PostgreSQL server is running and your credentials are correct.")
        print(f"Error Details: {e}")
    except Exception as e:
         print(f"An unexpected error occurred: {e}")

if __name__ == "__main__":
    load_csv_to_postgres()