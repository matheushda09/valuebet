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

df_pend = df_abr[df_abr['Estado'] == 'Pendente'].copy()
df_pend = df_pend.sort_values('Data_dt')

with open('pendentes_abril2026.txt', 'w', encoding='utf-8') as f:
    f.write('='*120 + '\n')
    f.write(f'APOSTAS PENDENTES - ABRIL/2026 ({len(df_pend)} apostas)\n')
    f.write('='*120 + '\n\n')
    
    for i, (_, row) in enumerate(df_pend.iterrows(), 1):
        f.write(f'#{i:3d} | {row["Data"]} | {row["Casa"]:<15} | {row["Esporte"]:<12} | {row["Jogo"][:40]:<40} | {row["Aposta"][:40]:<40} | Odd {row["Odd_num"]:<5} | R$ {row["Valor_num"]:>7,.2f}\n')
    
    f.write('\n')
    f.write('='*120 + '\n')
    f.write('RESUMO DAS PENDENTES\n')
    f.write('='*120 + '\n')
    f.write(f'Total: {len(df_pend)} apostas\n')
    f.write(f'Volume comprometido: R$ {df_pend["Valor_num"].sum():,.2f}\n')
    f.write(f'Odd media: {df_pend["Odd_num"].mean():.2f}\n')
    f.write(f'Stake media: R$ {df_pend["Valor_num"].mean():,.2f}\n')
    f.write('\n--- Por esporte ---\n')
    esp = df_pend['Esporte'].value_counts()
    for e, c in esp.items():
        f.write(f'  {e}: {c} apostas\n')
    f.write('\n--- Por casa ---\n')
    casa = df_pend['Casa'].value_counts()
    for c, q in casa.items():
        f.write(f'  {c}: {q} apostas\n')
    f.write('\n--- Por tipster ---\n')
    tip = df_pend['Tipster'].value_counts()
    for t, q in tip.items():
        f.write(f'  {t}: {q} apostas\n')

print('Arquivo pendentes_abril2026.txt gerado com sucesso.')
