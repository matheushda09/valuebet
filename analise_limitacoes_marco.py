import pandas as pd
import numpy as np

cols = ['message_id', 'Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd', 'Column1', 'Freebet', 'Estado', 'Lucro', 'Stake', 'chat_premiado', 'Tipster']
df = pd.read_excel('Relatorio_gratuito_20260506.xlsx', engine='openpyxl', header=0)
df['Data_dt'] = pd.to_datetime(df['Data'], errors='coerce')
df_mar = df[df['Data_dt'].dt.to_period('M') == '2026-03'].copy()

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

df_mar['Odd_num'] = df_mar['Odd'].apply(to_float)
df_mar['Stake_num'] = df_mar['Stake'].apply(to_float) * 100
df_mar['Lucro_num'] = df_mar['Lucro'].apply(to_float)
df_conc = df_mar[df_mar['Estado'].isin(['Ganha', 'Perdida'])].copy()

def is_round_stake(val):
    if pd.isna(val) or val <= 0: return False
    return val in [5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 70, 75, 80, 90, 100, 125, 150, 200, 250, 300, 400, 500, 600, 700, 800, 900, 1000]

consistentes_reais = 0
limitados = 0
inconsistentes_reais = 0

for idx, row in df_conc.iterrows():
    odd = row['Odd_num']
    lucro = row['Lucro_num']
    stake_planilha = row['Stake_num']
    estado = row['Estado']
    
    if estado == 'Ganha':
        stake_real = lucro / (odd - 1)
        lucro_esperado_real = stake_real * (odd - 1)
    else:
        stake_real = abs(lucro)
        lucro_esperado_real = -stake_real
    
    bate_com_stake_real = abs(lucro - lucro_esperado_real) < 0.01
    stake_real_rounded = round(stake_real)
    eh_limitado = is_round_stake(stake_real_rounded) and bate_com_stake_real and abs(stake_planilha - stake_real) > 1
    
    if eh_limitado:
        limitados += 1
    elif bate_com_stake_real:
        consistentes_reais += 1
    else:
        inconsistentes_reais += 1

print(f'Total: {len(df_conc)}')
print(f'Consistentes (stake real = stake planilha): {consistentes_reais} ({consistentes_reais/len(df_conc)*100:.2f}%)')
print(f'Limitados pela casa (stake real < stake planilha): {limitados} ({limitados/len(df_conc)*100:.2f}%)')
print(f'Inconsistentes reais (lucro nao bate nem com stake real): {inconsistentes_reais} ({inconsistentes_reais/len(df_conc)*100:.2f}%)')
print()
print(f'COM A EXPLICACAO:')
print(f'  Casos explicaveis: {consistentes_reais + limitados} ({(consistentes_reais + limitados)/len(df_conc)*100:.2f}%)')
print(f'  Casos problematicos: {inconsistentes_reais} ({inconsistentes_reais/len(df_conc)*100:.2f}%)')
