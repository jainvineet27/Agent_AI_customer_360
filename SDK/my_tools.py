import pandas as pd
# import psycopg
from psycopg import *
from sqlalchemy import create_engine
from agents import function_tool

# postgresql+psycopg://USERNAME:PASSWORD@HOST:PORT/DATABASE

engine = create_engine(
    "postgresql+psycopg://postgres:postgres@localhost:5432/postgres"
)


@function_tool
def execute_query(query):
    with engine.connect() as conn:
        df = pd.read_sql(query, conn)

    return df


@function_tool
def get_schema(table_name: str):
    '''it will help to return column name and thier corresponding data type which can be used to prepare use asked SQL questions'''

    query = f'''
            SELECT
    table_name ,       
    column_name,
    data_type
    FROM information_schema.columns
    where table_schema= 'public' and table_name = '{table_name}'
    ORDER BY ordinal_position;
        '''
    schema = execute_query(query)
    return schema


@function_tool
def list_tables():
    ''' it returns  the list of all the  tables present in the public schema '''
    query = f'''
            SELECT
    table_name ,  table_schema    
    FROM information_schema.columns
    where table_schema= 'public'
    ORDER BY ordinal_position;
        '''
    tables = execute_query(query)
    return tables


if __name__ == "__main__":

    result = execute_query("select * from orders limit 5")
    print(result)
# result = get_table('orders')
# print(result)
