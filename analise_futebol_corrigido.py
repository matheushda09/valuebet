import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')

cols = list(df.columns)
cot_col = [c for c in cols if 'cota' in c.lower()][0]
val_col = [c for c in cols if c.lower() == 'valor'][0]
luc_col = [c for c in cols if c.lower() == 'lucro'][0]

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').replace('%', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

df['Odd_num'] = df[cot_col].apply(to_float)
df['Valor_num'] = df[val_col].apply(to_float)
df['Lucro_num'] = df[luc_col].apply(to_float)
df['Tipster_fix'] = df['Tipster'].fillna('PeixeEsperto')

df_peixe = df[df['Tipster_fix'] == 'PeixeEsperto'].copy()
df_peixe_conc = df_peixe[df_peixe['Estado'].isin(['Ganha', 'Perdida'])].copy()

# Dados REAIS do Peixe fornecidos pelo usuario
# Futebol: 11.089 apostas, lucro R$ 53.339,31, ROI 9,17%
apostas_futebol_peixe = 11089
lucro_futebol_peixe = 53339.31
roi_futebol_peixe = 9.17

# Volume REAL do Peixe em futebol
vol_futebol_peixe = lucro_futebol_peixe / (roi_futebol_peixe / 100)
stake_media_peixe = vol_futebol_peixe / apostas_futebol_peixe

# Dados do usuario - Futebol
df_user_fut = df_peixe_conc[df_peixe_conc['Esporte'] == 'Futebol']
ap_fut_user = len(df_user_fut)
vol_fut_user = df_user_fut['Valor_num'].sum()
luc_fut_user = df_user_fut['Lucro_num'].sum()
roi_fut_user = luc_fut_user / vol_fut_user * 100 if vol_fut_user > 0 else 0
stake_fut_user_observada = df_user_fut['Valor_num'].mean()

# Periodo
dias_user = (df_peixe_conc['Data_dt'].max() - df_peixe_conc['Data_dt'].min()).days + 1
if dias_user < 1:
    dias_user = 30

with open('analise_futebol_corrigido.txt', 'w', encoding='utf-8') as f:
    f.write('='*90 + '\n')
    f.write('ANALISE CORRIGIDA: FUTEBOL EXCLUSIVO (STAKE REAL DO PEIXE)\n')
    f.write('='*90 + '\n')
    
    # ===================== PEIXE REAL =====================
    f.write('\n1. PEIXE REAL: DADOS REAIS DE FUTEBOL\n')
    f.write('='*90 + '\n')
    f.write(f'  Apostas Futebol: {apostas_futebol_peixe:,}\n')
    f.write(f'  Lucro Futebol: R$ {lucro_futebol_peixe:,.2f}\n')
    f.write(f'  ROI Futebol: {roi_futebol_peixe}%\n')
    f.write(f'  Volume Futebol: R$ {vol_futebol_peixe:,.2f}\n')
    f.write(f'  Stake media REAL do Peixe: R$ {stake_media_peixe:.2f}\n')
    f.write(f'  Apostas/dia Futebol: {apostas_futebol_peixe/365:.1f}\n')
    f.write(f'  Lucro/dia Futebol: R$ {lucro_futebol_peixe/365:.2f}\n')
    f.write(f'  Lucro/mes Futebol: R$ {lucro_futebol_peixe/12:.2f}\n')
    
    # ===================== USUARIO ATUAL =====================
    f.write(f'\n2. SEU FUTEBOL ATUAL\n')
    f.write('='*90 + '\n')
    f.write(f'  Apostas: {ap_fut_user}\n')
    f.write(f'  Volume: R$ {vol_fut_user:,.2f}\n')
    f.write(f'  Lucro: R$ {luc_fut_user:,.2f}\n')
    f.write(f'  ROI observado: {roi_fut_user:.2f}%\n')
    f.write(f'  Stake media OBSERVADA: R$ {stake_fut_user_observada:.2f}\n')
    f.write(f'  Stake media do PEIXE: R$ {stake_media_peixe:.2f}\n')
    f.write(f'  Dias de dados: {dias_user}\n')
    f.write(f'  Apostas/dia: {ap_fut_user/dias_user:.1f}\n')
    
    # Diferenca de stake
    diff_stake = stake_media_peixe - stake_fut_user_observada
    f.write(f'\n  DIFERENCA DE STAKE:\n')
    f.write(f'  Voce aposta em media R$ {diff_stake:.2f} a MENOS que a stake do Peixe\n')
    f.write(f'  Isso representa {diff_stake/stake_media_peixe*100:.1f}% da stake recomendada\n')
    
    # ===================== PROJECAO CORRIGIDA =====================
    f.write(f'\n3. PROJECAO CORRIGIDA (USANDO STAKE REAL DO PEIXE: R$ {stake_media_peixe:.2f})\n')
    f.write('='*90 + '\n')
    
    # Cenario 1: Ritmo atual, stake do Peixe
    ap_dia_atual = ap_fut_user / dias_user
    vol_mes_atual = ap_dia_atual * 30 * stake_media_peixe
    lucro_mes_peixe_roi = vol_mes_atual * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 1] Ritmo ATUAL ({ap_dia_atual:.1f} futebol/dia) + stake Peixe:\n')
    f.write(f'  Apostas/mes: {ap_dia_atual*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_atual:,.2f}\n')
    f.write(f'  Lucro/mes (ROI 9.17%): R$ {lucro_mes_peixe_roi:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_peixe_roi*12:,.2f}\n')
    
    # Cenario 2: Se pegar TODOS os sinais de futebol
    ap_dia_peixe = apostas_futebol_peixe / 365
    vol_mes_peixe = ap_dia_peixe * 30 * stake_media_peixe
    lucro_mes_peixe_full = vol_mes_peixe * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 2] Se pegar TODOS os sinais ({ap_dia_peixe:.1f}/dia) + stake Peixe:\n')
    f.write(f'  Apostas/mes: {ap_dia_peixe*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_peixe:,.2f}\n')
    f.write(f'  Lucro/mes: R$ {lucro_mes_peixe_full:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_peixe_full*12:,.2f}\n')
    f.write(f'\n  >>> Esse e o R$ 53 mil/ano que o Peixe fez em Futebol! <<<\n')
    
    # Cenario 3: Meta 50% dos sinais
    ap_dia_50 = ap_dia_peixe * 0.5
    vol_mes_50 = ap_dia_50 * 30 * stake_media_peixe
    lucro_mes_50 = vol_mes_50 * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 3] Se pegar 50% dos sinais ({ap_dia_50:.1f}/dia) + stake Peixe:\n')
    f.write(f'  Apostas/mes: {ap_dia_50*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_50:,.2f}\n')
    f.write(f'  Lucro/mes: R$ {lucro_mes_50:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_50*12:,.2f}\n')
    
    # Comparativo com erro anterior
    f.write(f'\n4. CORRECAO DO ERRO ANTERIOR\n')
    f.write('='*90 + '\n')
    f.write(f'  ERRO ANTERIOR: usei sua stake observada (R$ {stake_fut_user_observada:.2f})\n')
    f.write(f'  PROJECAO ERRADA: R$ 38.010/ano (ritmo total)\n')
    f.write(f'\n  CORRECAO: usando stake REAL do Peixe (R$ {stake_media_peixe:.2f})\n')
    f.write(f'  PROJECAO CORRETA: R$ {lucro_mes_peixe_full*12:,.2f}/ano (ritmo total)\n')
    f.write(f'\n  Diferenca: R$ {(lucro_mes_peixe_full*12) - 38010:,.2f}/ano a MAIS\n')
    
    # ===================== POR QUE VOCE ESTA ABAIXO =====================
    f.write(f'\n5. POR QUE SEU VOLUME ESTA ABAIXO DO PEIXE?\n')
    f.write('='*90 + '\n')
    
    # Se voce usasse stake do Peixe, qual seria seu volume observado?
    vol_fut_user_ajustado = ap_fut_user * stake_media_peixe
    f.write(f'  Seu volume observado: R$ {vol_fut_user:,.2f}\n')
    f.write(f'  Seu volume SE usasse stake Peixe: R$ {vol_fut_user_ajustado:,.2f}\n')
    f.write(f'  Volume real do Peixe proporcional: R$ {(ap_fut_user/apostas_futebol_peixe)*vol_futebol_peixe:,.2f}\n')
    
    # O gap pode ser devido a:
    f.write(f'\n  Possiveis razoes para stake menor:\n')
    f.write(f'  1. Limitacoes de casas (nao aceitam a stake recomendada)\n')
    f.write(f'  2. Voce esta reduzindo stake por precaucao\n')
    f.write(f'  3. Banca insuficiente para stakes recomendadas\n')
    f.write(f'  4. Odds mudaram e a stake calculada ficou menor\n')
    
    # ===================== META REALISTA =====================
    f.write(f'\n6. META REALISTA PARA VOCE\n')
    f.write('='*90 + '\n')
    
    f.write(f'  Ritmo atual: {ap_dia_atual:.1f} futebol/dia = {(ap_dia_atual/ap_dia_peixe)*100:.1f}% dos sinais\n')
    f.write(f'  Se escalar para 100% + stake Peixe:\n')
    f.write(f'  - Lucro anual: R$ {lucro_mes_peixe_full*12:,.2f}\n')
    f.write(f'  - Volume anual: R$ {vol_mes_peixe*12:,.2f}\n')
    f.write(f'  - Banca necessaria: R$ {vol_mes_peixe*12*0.15:,.0f} a R$ {vol_mes_peixe*12*0.20:,.0f}\n')
    
    f.write(f'\n  Se escalar para 50% + stake Peixe:\n')
    f.write(f'  - Lucro anual: R$ {lucro_mes_50*12:,.2f}\n')
    f.write(f'  - Volume anual: R$ {vol_mes_50*12:,.2f}\n')
    f.write(f'  - Banca necessaria: R$ {vol_mes_50*12*0.15:,.0f} a R$ {vol_mes_50*12*0.20:,.0f}\n')
    
    # ===================== CONCLUSAO =====================
    f.write(f'\n7. RESPOSTA FINAL\n')
    f.write('='*90 + '\n')
    f.write(f'\n  PERGUNTA: Se focar em futebol exclusivo, e volume suficiente?\n')
    f.write(f'  RESPOSTA: SIM, e MUITO mais que suficiente.\n\n')
    f.write(f'  Se voce:\n')
    f.write(f'  - Pegar 100% dos sinais de futebol do Peixe\n')
    f.write(f'  - Usar as stakes EXATAS que ele recomenda\n')
    f.write(f'  - Manter o ROI dele de 9.17%\n\n')
    f.write(f'  Voce fara: R$ {lucro_mes_peixe_full*12:,.2f}/ano\n')
    f.write(f'  Isso e IGUAL ao que o Peixe fez em futebol.\n\n')
    f.write(f'  O ERRO da analise anterior foi usar sua stake observada\n')
    f.write(f'  (R$ {stake_fut_user_observada:.2f}) em vez da stake real do Peixe (R$ {stake_media_peixe:.2f}).\n')
    f.write(f'  Se voce segue as stakes dele, voce DEVE projetar com a stake DELE.\n')

print('Arquivo analise_futebol_corrigido.txt gerado com sucesso.')
