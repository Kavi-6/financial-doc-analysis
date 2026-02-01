import requests
from dotenv import load_dotenv
import os

load_dotenv()


#----------------Configuration-----------
# base_url = "https://financialmodelingprep.com/stable"
# endpoint = f"/income-statement/{ticker_symbol}"


url = 'https://financialmodelingprep.com/stable/income-statement'


#TODO create a function to call

def fetch_income_statements(symbol,limit = 5,period = "FY") -> list: 


    params = {
        'apikey': os.getenv('FMP_API_KEY'),
        'symbol': symbol,
        'limit': limit,    #How many reports
        'period': period
    }


    response = requests.get(url=url,params=params)
    data = response.json() #This returns a list
    return data

