from sqlalchemy import create_engine
import os

def load_to_postgres(df, table_name, connection_string):
    engine = create_engine(connection_string)
    df.to_sql(table_name, engine, if_exists="append", index=False)
    print(f"✓ Data loaded to PostgreSQL table: {table_name}")

def load_to_csv(df, output_path, filename):
    os.makedirs(output_path, exist_ok=True)
    full_path = os.path.join(output_path, filename)
    df.to_csv(full_path, index=False, encoding="utf-8")
    print(f"✓ CSV saved to: {full_path}")