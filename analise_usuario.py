import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
print('Colunas:', list(df.columns))

df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df['AnoMes'] = df['Data_dt'].dt.to_period('M')

# Identificar colunas numericas
for c in df.columns:
    print(f'  {c}')

# Tentar converter
def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').replace('%', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

# Verificar nomes exatos
cols = list(df.columns)
cot_col = [c for c in cols if 'cota' in c.lower()][0]
val_col = [c for c in cols if 'valor' in c.lower()][0]
luc_col = [c for c in cols if 'lucro' in c.lower()][0]

print(f'Coluna cotacao: {cot_col}')
print(f'Coluna valor: {val_col}')
print(f'Coluna lucro: {luc_col}')

df['Odd_num'] = df[cot_col].apply(to_float)
df['Valor_num'] = df[val_col].apply(to_float)
df['Lucro_num'] = df[luc_col].apply(to_float)

print('\nSample numericos:')
print(df[['Data', 'Tipster', 'Estado', 'Odd_num', 'Valor_num', 'Lucro_num']].head(10))
