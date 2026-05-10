import pandas as pd
import numpy as np
import sys

# Forcar UTF-8 no stdout
sys.stdout.reconfigure(encoding='utf-8')

df = pd.read_csv('Relatorio_gratuito_20260501.csv', sep=';', encoding='latin1', low_memory=False)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df_abr = df[df['Data_dt'].dt.to_period('M') == '2026-04'].copy()

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

df_abr['Odd_num'] = df_abr['Odd'].apply(to_float)
df_abr['Valor_num'] = df_abr['Valor'].apply(to_float)
df_abr['Lucro_num'] = df_abr['Lucro'].apply(to_float)

df_conc = df_abr[df_abr['Estado'].isin(['Ganha', 'Perdida'])].copy()

# Top 10 maiores lucros (positivos)
top10 = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num']]

# Salvar em arquivo para evitar problemas de encoding no terminal
with open('top10_lucros.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('TOP 10 EVENTOS COM MAIOR LUCRO - ABRIL/2026\n')
    f.write('='*100 + '\n')
    for i, (_, row) in enumerate(top10.iterrows(), 1):
        f.write(f'\n#{i}\n')
        f.write(f'  Data:      {row["Data"]}\n')
        f.write(f'  Casa:      {row["Casa"]}\n')
        f.write(f'  Esporte:   {row["Esporte"]}\n')
        f.write(f'  Jogo:      {row["Jogo"]}\n')
        f.write(f'  Aposta:    {row["Aposta"]}\n')
        f.write(f'  Odd:       {row["Odd_num"]}\n')
        f.write(f'  Valor:     R$ {row["Valor_num"]:,.2f}\n')
        f.write(f'  Estado:    {row["Estado"]}\n')
        f.write(f'  Lucro:     R$ {row["Lucro_num"]:,.2f}\n')

print('Arquivo top10_lucros.txt gerado com sucesso.')
