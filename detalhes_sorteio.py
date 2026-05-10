import pandas as pd
import numpy as np

cols = ['message_id', 'Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd', 'Valor', 'Freebet', 'Estado', 'Lucro', 'Stake', 'chat_premiado', 'Tipster']
df = pd.read_csv('Relatorio_gratuito_20260501.csv', sep=';', encoding='latin1', low_memory=False, header=None, names=cols)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df_fev = df[df['Data_dt'].dt.to_period('M') == '2026-02'].copy()

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

df_fev['Odd_num'] = df_fev['Odd'].apply(to_float)
df_fev['Valor_num'] = df_fev['Valor'].apply(to_float)
df_fev['Lucro_num'] = df_fev['Lucro'].apply(to_float)
df_conc = df_fev[df_fev['Estado'].isin(['Ganha', 'Perdida'])].copy()

amostra = df_conc.sample(n=10, random_state=None)[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num', 'Tipster']]

with open('detalhes_sorteio_fev.txt', 'w', encoding='utf-8') as f:
    for i, (_, row) in enumerate(amostra.iterrows(), 1):
        f.write(f'#{i}\n')
        f.write(f'  Data:    {row["Data"]}\n')
        f.write(f'  Tipster: {row["Tipster"]}\n')
        f.write(f'  Casa:    {row["Casa"]}\n')
        f.write(f'  Esporte: {row["Esporte"]}\n')
        f.write(f'  Jogo:    {row["Jogo"]}\n')
        f.write(f'  Aposta:  {row["Aposta"]}\n')
        f.write(f'  Odd:     {row["Odd_num"]}\n')
        f.write(f'  Valor:   R$ {row["Valor_num"]:,.2f}\n')
        f.write(f'  Estado:  {row["Estado"]}\n')
        f.write(f'  Lucro:   R$ {row["Lucro_num"]:,.2f}\n')
        f.write('\n')

print('Arquivo detalhes_sorteio_fev.txt gerado.')
