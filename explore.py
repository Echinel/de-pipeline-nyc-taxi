import pandas as pd

url = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2021-01.csv.gz'
df = pd.read_csv(url, nrows=1000)

pd.set_option('display.width', 200)
pd.set_option('display.max_columns', 30)
print(df.dtypes)
print(df.head())
print(df.isna().sum())
print((df['passenger_count'] == 0).sum(), 'rows with 0 passengers')