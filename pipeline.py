import sys
import pandas as pd

day = sys.argv[1] if len(sys.argv) > 1 else 'unknown'
print('arguments received:', sys.argv)

df = pd.DataFrame({'day': [day], 'num_passengers': [3]})
print(df)
print(f'job finished for day = {day}')