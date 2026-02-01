# src/db/mysql_connection.py
# Purpose: Test and verify Python ↔ MySQL connection

import os
from dotenv import load_dotenv
import mysql.connector
from api_doc import fetch_income_statements
from mysql.connector import Error, IntegrityError



# Load environment variables from .env into the environment
load_dotenv()


def get_conn():
    """
    Create and return a MySQL connection using environment variables.
    """
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )


def main():
    """
    Open a connection, run a simple test query, then close the connection.
    """
    conn = get_conn()
    cursor = conn.cursor()

    # Simple query to confirm the connection works
    cursor.execute("SELECT DATABASE();")
    db_name = cursor.fetchone()[0] 

    print("Connected successfully to database:", db_name)

    # Always close resources
    cursor.close()
    conn.close()


def add_companies(data):


    connection = get_conn()
    cursor = connection.cursor()
    symbol = data['symbol']
    cik = data['cik']
    reported_currency = data['reportedCurrency']

    query = """
    INSERT INTO companies (symbol, cik, reported_currency)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
        cik = VALUES(cik),
        reported_currency = VALUES(reported_currency)
    """  #We instead of catching an error in an except block we just update the table whenever there is a duplicte symbol provided


    try:
        cursor.execute(query, (symbol, cik, reported_currency))
        connection.commit()
        # print(f"✅ Company {symbol} inserted successfully")

    finally:
        cursor.close()
        connection.close()


def income_statement_to_row(data, company_id):
    period_end = data.get("date")  # 'YYYY-MM-DD'
    fiscal_year = (
        data.get("calendarYear")
        or data.get("fiscalYear")
        or (int(period_end[:4]) if period_end else None)
    )

    if fiscal_year is None:
        raise ValueError("Missing fiscal_year and period_end; cannot insert")
    
    period = data.get("period") or data.get("pd")  # <-- add pd fallback


    return (
        company_id,
        period_end,
        fiscal_year,
        period,
        data.get("filingDate"),
        data.get("acceptedDate"),
        data.get("revenue"),
        data.get("grossProfit"),
        data.get("operatingIncome"),
        data.get("incomeBeforeTax"),
        data.get("incomeTaxExpense"),
        data.get("netIncome"),
        data.get("eps"),
        data.get("epsDiluted"),
    )


def get_commpany_id(company_symbol: str) -> int : #For now AAPL is the test case
    query = '''SELECT company_id FROM companies
    WHERE symbol = %s'''
    connection = get_conn()
    cursor = connection.cursor()

    try:

        cursor.execute(query,(company_symbol,)) #Params must be in a tuple,, execute sends in the query
        id_value = cursor.fetchone() #fetchone retrieves the result

        if id_value is None:
            raise ValueError(f"Company '{company_symbol}' not found")
        
        return id_value[0]
        
    finally:
        cursor.close()
        connection.close()


def add_income_statements(format_data):

    query = '''
    INSERT INTO income_statements (company_id,period_end,fiscal_year,period,filing_date,accepted_at,revenue,gross_profit,operating_income,income_before_tax,income_tax_expense,net_income,eps,eps_diluted)
    VALUES (%s, %s, %s,%s, %s, %s,%s, %s, %s,%s, %s, %s,%s, %s)
    ON DUPLICATE KEY UPDATE
        company_id = company_id
    '''
    connection = get_conn()
    cursor = connection.cursor()

    try:
        cursor.execute(query,format_data)
        connection.commit()
        print('inserted data successfully')

    finally:
        cursor.close()
        connection.close()


def pipeline_for_symbol(symbol:str):
    symbol_data_list = fetch_income_statements(symbol=symbol)
    for statement_data in symbol_data_list:

        add_companies(data=statement_data)
        company_id = get_commpany_id(company_symbol=symbol)
        query_format_data = income_statement_to_row(data=statement_data,company_id=company_id)
        add_income_statements(format_data=query_format_data)



def pipeline_for_many_symbols(symbols: list):
    for symbol in symbols:
        pipeline_for_symbol(symbol=symbol)

    


# This is a main guard, so that the code only runs when this file
# is executed directly, not when it is imported (prevents automatic execution)

if __name__ == "__main__":
    main()


pipeline_for_many_symbols(['AAPL','TSLA'])