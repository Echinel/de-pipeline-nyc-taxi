import argparse
import time
import urllib.request
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine

DEFAULT_URL = 'https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2021-01.csv.gz'
DATETIME_COLS = ['tpep_pickup_datetime', 'tpep_dropoff_datetime']


def download(url, dest):
    if dest.exists():
        print(f'Using existing file {dest}')
        return
    print(f'Downloading {url} ...')
    urllib.request.urlretrieve(url, dest)
    print('Download complete')


def clean(df):
    df.columns = [c.lower() for c in df.columns]
    for col in DATETIME_COLS:
        df[col] = pd.to_datetime(df[col], errors='coerce')
    df = df.dropna(subset=['passenger_count'] + DATETIME_COLS)
    df = df[
        (df['passenger_count'] > 0)
        & (df['trip_distance'] > 0)
        & (df['fare_amount'] > 0)
        & (df['tpep_dropoff_datetime'] > df['tpep_pickup_datetime'])
    ].copy()
    df['passenger_count'] = df['passenger_count'].astype('int64')
    duration = df['tpep_dropoff_datetime'] - df['tpep_pickup_datetime']
    df['trip_duration_min'] = (duration.dt.total_seconds() / 60).round(2)
    df['pickup_date'] = df['tpep_pickup_datetime'].dt.date
    return df


def main(args):
    csv_path = Path('data.csv.gz')
    download(args.url, csv_path)

    engine = create_engine(
        f'postgresql+psycopg://{args.user}:{args.password}@{args.host}:{args.port}/{args.db}'
    )

    chunks = pd.read_csv(csv_path, chunksize=args.chunksize, nrows=args.limit, low_memory=False)

    first = True
    rows_in = rows_out = 0
    start = time.time()
    for chunk in chunks:
        rows_in += len(chunk)
        cleaned = clean(chunk)
        rows_out += len(cleaned)
        # first chunk (re)creates the table; later chunks add to it
        mode = 'replace' if first else 'append'
        cleaned.to_sql(args.table, engine, if_exists=mode, index=False)
        first = False
        print(f'read {rows_in:,} rows, kept {rows_out:,}')

    engine.dispose()
    print(f'Done in {time.time() - start:.1f}s. Dropped {rows_in - rows_out:,} bad rows.')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='Load taxi CSV into Postgres')
    p.add_argument('--user', required=True)
    p.add_argument('--password', required=True)
    p.add_argument('--host', required=True)
    p.add_argument('--port', type=int, required=True)
    p.add_argument('--db', required=True)
    p.add_argument('--table', default='yellow_taxi_trips')
    p.add_argument('--url', default=DEFAULT_URL)
    p.add_argument('--chunksize', type=int, default=100000)
    p.add_argument('--limit', type=int, default=None, help='only read this many rows (for testing)')
    main(p.parse_args())