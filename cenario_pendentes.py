import pandas as pd
import numpy as np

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

df_abr['Valor_num'] = df_abr['Valor'].apply(to_float)
df_abr['Lucro_num'] = df_abr['Lucro'].apply(to_float)

# Apostas pendentes ate 27/04 (inclusive)
df_pend = df_abr[df_abr['Estado'] == 'Pendente'].copy()
df_pend_ate_27 = df_pend[df_pend['Data_dt'].dt.day <= 27]

# Lucro atual
df_conc = df_abr[df_abr['Estado'].isin(['Ganha', 'Perdida'])]
lucro_atual = df_conc['Lucro_num'].sum()
volume_atual = df_conc['Valor_num'].sum()
prejuizo_pend = df_pend_ate_27['Valor_num'].sum()
novo_lucro = lucro_atual - prejuizo_pend

# Atualizar estatisticas
apostas_conc_atual = len(df_conc)
greens_atual = len(df_conc[df_conc['Estado'] == 'Ganha'])
reds_atual = len(df_conc[df_conc['Estado'] == 'Perdida'])

novo_total_apostas = apostas_conc_atual + len(df_pend_ate_27)
novo_reds = reds_atual + len(df_pend_ate_27)
nova_taxa_acerto = greens_atual / novo_total_apostas * 100
volume_total = volume_atual + prejuizo_pend
novo_roi = novo_lucro / volume_total * 100

print('=== CENARIO: PENDENTES ATE 27/04 TODAS PERDIDAS ===')
print('')
print(f'Pendentes ate 27/04: {len(df_pend_ate_27)} apostas')
print(f'Prejuizo adicional: R$ {prejuizo_pend:,.2f}')
print('')
print('--- ANTES ---')
print(f'Lucro: R$ {lucro_atual:,.2f}')
print(f'Apostas: {apostas_conc_atual} | Greens: {greens_atual} | Reds: {reds_atual}')
print(f'Taxa acerto: {greens_atual/apostas_conc_atual*100:.2f}%')
print(f'ROI: {lucro_atual/volume_atual*100:.2f}%')
print('')
print('--- DEPOIS ---')
print(f'Lucro: R$ {novo_lucro:,.2f}')
print(f'Apostas: {novo_total_apostas} | Greens: {greens_atual} | Reds: {novo_reds}')
print(f'Taxa acerto: {nova_taxa_acerto:.2f}%')
print(f'ROI: {novo_roi:.2f}%')
print('')
print(f'Diferenca no lucro: R$ {novo_lucro - lucro_atual:,.2f}')
