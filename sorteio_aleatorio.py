import pandas as pd
import numpy as np
import sys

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

# Sortear 10 apostas aleatorias
amostra = df_conc.sample(n=10, random_state=None)[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num']]

with open('sorteio_10_apostas.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('SORTEIO DE 10 APOSTAS ALEATORIAS - ABRIL/2026\n')
    f.write('INSTRUCAO: Vá ao Telegram e procure por essas apostas no histórico do grupo/canal.\n')
    f.write('Verifique: (1) se a mensagem existe, (2) se foi enviada ANTES do jogo,\n')
    f.write('           (3) se a odd bate, (4) se o resultado (Green/Red) bate.\n')
    f.write('='*100 + '\n')
    for i, (_, row) in enumerate(amostra.iterrows(), 1):
        f.write(f'\n#{i} | ID interno: {row.name}\n')
        f.write(f'  Data/Hora:  {row["Data"]}\n')
        f.write(f'  Casa:       {row["Casa"]}\n')
        f.write(f'  Esporte:    {row["Esporte"]}\n')
        f.write(f'  Jogo:       {row["Jogo"]}\n')
        f.write(f'  Aposta:     {row["Aposta"]}\n')
        f.write(f'  Odd:        {row["Odd_num"]}\n')
        f.write(f'  Valor:      R$ {row["Valor_num"]:,.2f}\n')
        f.write(f'  Estado:     {row["Estado"]}\n')
        f.write(f'  Lucro:      R$ {row["Lucro_num"]:,.2f}\n')
        f.write('-'*100 + '\n')

print('Arquivo sorteio_10_apostas.txt gerado com sucesso.')
