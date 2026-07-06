import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError




DB_USER = "postgres"           
DB_PASSWORD =   "Christiane"
DB_HOST = "localhost"          
DB_PORT = "5432"               
DB_NAME = "microfinance_db"    

CSV_FILE = "microfinance_retirees_Abidjan.csv"
TABLE_NAME = "retirees_abidjan" 

def load_csv_to_postgres():
    print(f"Reading {CSV_FILE} into memory...")
    
    try:
        
        df = pd.read_csv(CSV_FILE)
        print(f"Successfully loaded {len(df)} rows and {len(df.columns)} columns.")
        
       
        df.columns = [col.strip().lower().replace(' ', '_') for col in df.columns]

        
        if 'application_date' in df.columns:
            df['application_date'] = pd.to_datetime(df['application_date']).dt.date

    except FileNotFoundError:
        print(f"Error: Could not find {CSV_FILE}. Ensure it's in the same folder.")
        return

    connection_string = f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
    
    print("\nConnecting to PostgreSQL...")
    try:
       
        engine = create_engine(connection_string)
        
        
        print(f"Writing data to table '{TABLE_NAME}'...")
        
      
        df.to_sql(
            name=TABLE_NAME, 
            con=engine, 
            if_exists='replace', 
            index=False 
        )
        print("Data successfully loaded into PostgreSQL!")
        
       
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