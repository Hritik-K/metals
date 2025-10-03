import requests
import config
import pandas as pd
import sqlite3

class APIClient:
    #this class should not be available to users
    #functionality to check if data for particular dates is available or not is TO BE ADDED

    def __init__(self):
        self.base_url = config.base_url

    #to load metals data from the API
    def get_data_from_the_api(self,start_date, end_date):
        """
        get metals price data for price of metals from the api
        saves it in the sqlite database
        parameters:
        start_date: str, start date in 'YYYY-MM-DD' format, e.g. - '2025-08-18
        end_date: str, end date in 'YYYY-MM-DD' format, not inclusive
        returns: bool, True if data is fetched successfully, False otherwise
        """
        endpoint='timeseries'
        url = (
            f'{self.base_url}/{endpoint}?'
            f'api_key={config.api_key}&'
            f'start_date={start_date}&'
            f'end_date={end_date}'
        )

        response = requests.get(url)
        try:
            data = response.json()
            status = data['status']
            currency = data['currency']
            unit = data['unit']

            if status=='success':
                data = data['rates']
                dates = data.keys()
                currencies = {date: data[date]['currencies'] for date in dates}
                metals = {date: data[date]['metals'] for date in dates}
                df_currencies = pd.DataFrame.from_dict(currencies, orient='index')
                df_metals = pd.DataFrame.from_dict(metals, orient='index')
                # Here you would typically save the data to a database
                conn = sqlite3.connect('metals_data.db')
                # create two tables named 'currencies' and 'metals', and if they exist append data to them
                df_currencies.to_sql('currencies', conn, if_exists='append', index_label='date')
                df_metals.to_sql('metals', conn, if_exists='append', index_label='date')
                conn.close()
                return True
            else:
                return False
        except Exception as e:
            error_message = config.error_codes.get(data.get('code'), 'An unknown error occurred.')
            print(f"Error fetching data: {error_message}")
            print(e)
            return False


class DataLoader:
    def __init__(self):
        self.conn = sqlite3.connect('metals_data.db')

    #to load metals data from the database
    def load_metals_prices(self, metal, start_date=None, end_date=None, duration=None):
        """
        Load metals prices from database
        parameters:
        metal: str, name of the metal to load prices for
        start_date: str, optional, in 'YYYY-MM-DD' format, e.g. - '2025-08-18'
                    necessary if end_date is provided
        end_date: str, optional, in 'YYYY-MM-DD' format, e.g. - '2025-08-18'
        duration: int, optional, number of days to load data for
                loads data for past 'duration' days if provided
                ignores start_date and end_date if provided
        
        returns: pd.DataFrame, DataFrame containing metals prices
        """
        query = f"SELECT date, {metal} FROM metals"
        if duration:
            query += f" ORDER BY date DESC LIMIT {duration}"
        elif start_date and end_date:
            query += f" WHERE date >= '{start_date}' AND date < '{end_date}' ORDER BY date DESC"
        elif start_date:
            query += f" WHERE date >= '{start_date}' ORDER BY date DESC"

        df_metal = pd.read_sql_query(query, self.conn,index_col='date',parse_dates=True)
        if len(df_metal) == 0:
            raise ValueError(f"No data found for metal: {metal} with the given parameters.")
        return df_metal



