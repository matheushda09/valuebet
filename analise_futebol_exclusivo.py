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

# Filtra apenas PeixeEsperto (incluindo nan)
df_peixe = df[df['Tipster_fix'] == 'PeixeEsperto'].copy()
df_peixe_conc = df_peixe[df_peixe['Estado'].isin(['Ganha', 'Perdida'])].copy()

# Dados reais do Peixe (fornecidos pelo usuario)
peixe_esportes = {
    'Futebol': {'apostas': 11089, 'roi': 9.17, 'txac': 34.58},
    'Ténis': {'apostas': 992, 'roi': 6.57, 'txac': 38.57},
    'Beisebol': {'apostas': 230, 'roi': 22.04, 'txac': 31.0},
    'MMA': {'apostas': 170, 'roi': 14.38, 'txac': 36.9},
    'Fórmula 1': {'apostas': 90, 'roi': 18.37, 'txac': 41.86},
    'Basquete': {'apostas': 2383, 'roi': 0.98, 'txac': 33.91},
    'Esports': {'apostas': 117, 'roi': 19.49, 'txac': 52.14},
    'Vôlei': {'apostas': 219, 'roi': 8.04, 'txac': 38.81},
    'Dardos': {'apostas': 13, 'roi': 92.93, 'txac': 53.85},
    'Hóquei No Gelo': {'apostas': 376, 'roi': -3.46, 'txac': 23.66},
    'Futebol Americano': {'apostas': 216, 'roi': -6.98, 'txac': 28.7},
}

total_apostas_peixe = 16000
roi_geral_peixe = 7.43

# Calcula ROI dos "outros esportes" do Peixe
apostas_futebol_peixe = 11089
roi_futebol_peixe = 9.17
apostas_outros_peixe = total_apostas_peixe - apostas_futebol_peixe  # 4911

# Assumindo stake media constante, calcula ROI dos outros esportes
lucro_total_peixe = roi_geral_peixe * total_apostas_peixe  # em unidades de stake
lucro_futebol_peixe = roi_futebol_peixe * apostas_futebol_peixe
lucro_outros_peixe = lucro_total_peixe - lucro_futebol_peixe
roi_outros_peixe = lucro_outros_peixe / apostas_outros_peixe

# Dados do usuario - Futebol
df_user_fut = df_peixe_conc[df_peixe_conc['Esporte'] == 'Futebol']
ap_fut_user = len(df_user_fut)
vol_fut_user = df_user_fut['Valor_num'].sum()
luc_fut_user = df_user_fut['Lucro_num'].sum()
roi_fut_user = luc_fut_user / vol_fut_user * 100 if vol_fut_user > 0 else 0
stake_fut_user = df_user_fut['Valor_num'].mean()

# Dados do usuario - Geral Peixe
ap_total_user = len(df_peixe_conc)
vol_total_user = df_peixe_conc['Valor_num'].sum()
stake_total_user = df_peixe_conc['Valor_num'].mean()

# Periodo dos dados do usuario
dias_user = (df_peixe_conc['Data_dt'].max() - df_peixe_conc['Data_dt'].min()).days + 1
if dias_user < 1:
    dias_user = 30

with open('analise_futebol_exclusivo.txt', 'w', encoding='utf-8') as f:
    f.write('='*90 + '\n')
    f.write('ANALISE: FUTEBOL EXCLUSIVO vs MULTI-ESPORTE\n')
    f.write('='*90 + '\n')
    
    # ===================== PEIXE REAL: SÓ FUTEBOL VS TUDO =====================
    f.write('\n1. PEIXE REAL: QUANTO TERIA FEITO SE FOSSE SÓ FUTEBOL?\n')
    f.write('='*90 + '\n')
    
    f.write(f'\nDados do Peixe no ano:\n')
    f.write(f'  Total apostas: {total_apostas_peixe:,}\n')
    f.write(f'  ROI geral: {roi_geral_peixe}%\n')
    f.write(f'  Lucro total (em unidades stake): {lucro_total_peixe:.0f}u\n')
    
    f.write(f'\n--- Futebol do Peixe ---\n')
    f.write(f'  Apostas: {apostas_futebol_peixe:,} ({apostas_futebol_peixe/total_apostas_peixe*100:.1f}% do total)\n')
    f.write(f'  ROI: {roi_futebol_peixe}%\n')
    f.write(f'  Lucro (em unidades stake): {lucro_futebol_peixe:.0f}u\n')
    f.write(f'  Participacao no lucro total: {lucro_futebol_peixe/lucro_total_peixe*100:.1f}%\n')
    
    f.write(f'\n--- Outros esportes do Peixe ---\n')
    f.write(f'  Apostas: {apostas_outros_peixe:,} ({apostas_outros_peixe/total_apostas_peixe*100:.1f}% do total)\n')
    f.write(f'  ROI estimado: {roi_outros_peixe:.2f}%\n')
    f.write(f'  Lucro (em unidades stake): {lucro_outros_peixe:.0f}u\n')
    f.write(f'  Participacao no lucro total: {lucro_outros_peixe/lucro_total_peixe*100:.1f}%\n')
    
    f.write(f'\n--- Comparativo: So Futebol vs Multi-Esporte ---\n')
    f.write(f'  Cenario A (Multi-esporte): {total_apostas_peixe:,} apostas → {lucro_total_peixe:.0f}u lucro\n')
    f.write(f'  Cenario B (So Futebol):    {apostas_futebol_peixe:,} apostas → {lucro_futebol_peixe:.0f}u lucro\n')
    f.write(f'\n  Se focasse SÓ em Futebol:\n')
    f.write(f'  - Perderia {lucro_outros_peixe:.0f}u de lucro ({lucro_outros_peixe/lucro_total_peixe*100:.1f}%)\n')
    f.write(f'  - Mas faria {(total_apostas_peixe - apostas_futebol_peixe):,} apostas a MENOS\n')
    f.write(f'  - Lucro POR APOSTA no Futebol: {lucro_futebol_peixe/apostas_futebol_peixe:.3f}u\n')
    f.write(f'  - Lucro POR APOSTA geral:      {lucro_total_peixe/total_apostas_peixe:.3f}u\n')
    f.write(f'  - Eficiencia: Futebol e {((lucro_futebol_peixe/apostas_futebol_peixe)/(lucro_total_peixe/total_apostas_peixe) - 1)*100:.1f}% mais eficiente\n')
    
    # Estimativa em reais
    f.write(f'\n--- Estimativa em Reais (assumindo stake media R$ 50) ---\n')
    stake_est = 50
    lucro_multi = total_apostas_peixe * stake_est * (roi_geral_peixe/100)
    lucro_sofut = apostas_futebol_peixe * stake_est * (roi_futebol_peixe/100)
    f.write(f'  Multi-esporte: R$ {lucro_multi:,.2f}/ano\n')
    f.write(f'  So Futebol:    R$ {lucro_sofut:,.2f}/ano\n')
    f.write(f'  Diferenca:     R$ {lucro_multi - lucro_sofut:,.2f}/ano a MENOS no so futebol\n')
    
    # ===================== USUARIO: FUTEBOL EXCLUSIVO =====================
    f.write(f'\n2. SEU CENARIO ATUAL E PROJECOES\n')
    f.write('='*90 + '\n')
    
    f.write(f'\n--- Seu Futebol hoje ---\n')
    f.write(f'  Apostas: {ap_fut_user}\n')
    f.write(f'  Volume: R$ {vol_fut_user:,.2f}\n')
    f.write(f'  Lucro: R$ {luc_fut_user:,.2f}\n')
    f.write(f'  ROI: {roi_fut_user:.2f}%\n')
    f.write(f'  Stake media: R$ {stake_fut_user:.2f}\n')
    f.write(f'  Periodo: {dias_user} dias\n')
    f.write(f'  Apostas/dia: {ap_fut_user/dias_user:.1f}\n')
    
    f.write(f'\n--- Ritmo do Peixe em Futebol ---\n')
    f.write(f'  Apostas: {apostas_futebol_peixe:,}/ano\n')
    f.write(f'  Apostas/dia: {apostas_futebol_peixe/365:.1f}\n')
    f.write(f'  Apostas/mes: {apostas_futebol_peixe/12:.0f}\n')
    
    f.write(f'\n--- Gap de Volume ---\n')
    f.write(f'  Voce pega:     {ap_fut_user/dias_user:.1f} apostas/dia de futebol\n')
    f.write(f'  Peixe manda:   {apostas_futebol_peixe/365:.1f} apostas/dia de futebol\n')
    f.write(f'  Voce pega:     {(ap_fut_user/dias_user)/(apostas_futebol_peixe/365)*100:.1f}% dos sinais de futebol\n')
    
    # ===================== PROJECOES USUARIO =====================
    f.write(f'\n3. PROJECOES FINANCEIRAS (FUTEBOL EXCLUSIVO)\n')
    f.write('='*90 + '\n')
    
    # Cenario 1: Ritmo atual (so futebol)
    ap_dia_atual = ap_fut_user / dias_user
    vol_mes_atual = ap_dia_atual * 30 * stake_fut_user
    lucro_mes_peixe_roi = vol_mes_atual * (roi_futebol_peixe / 100)
    lucro_mes_user_roi = vol_mes_atual * (roi_fut_user / 100)
    
    f.write(f'\n[CENARIO 1] Ritmo ATUAL so em Futebol ({ap_dia_atual:.1f} apostas/dia):\n')
    f.write(f'  Apostas/mes: {ap_dia_atual*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_atual:,.2f}\n')
    f.write(f'  Lucro/mes (ROI Peixe 9.17%): R$ {lucro_mes_peixe_roi:,.2f}\n')
    f.write(f'  Lucro/mes (seu ROI {roi_fut_user:.1f}%): R$ {lucro_mes_user_roi:,.2f}\n')
    f.write(f'  Lucro/ano (ROI Peixe): R$ {lucro_mes_peixe_roi*12:,.2f}\n')
    f.write(f'  Lucro/ano (seu ROI):   R$ {lucro_mes_user_roi*12:,.2f}\n')
    
    # Cenario 2: Se conseguir pegar TODOS os sinais de futebol do Peixe
    ap_dia_peixe = apostas_futebol_peixe / 365
    vol_mes_peixe = ap_dia_peixe * 30 * stake_fut_user
    lucro_mes_peixe_full = vol_mes_peixe * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 2] Se pegar TODOS os sinais de Futebol do Peixe ({ap_dia_peixe:.1f}/dia):\n')
    f.write(f'  Apostas/mes: {ap_dia_peixe*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_peixe:,.2f}\n')
    f.write(f'  Lucro/mes (ROI Peixe 9.17%): R$ {lucro_mes_peixe_full:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_peixe_full*12:,.2f}\n')
    
    # Cenario 3: Meio-termo (pegar 50% dos sinais)
    ap_dia_50 = ap_dia_peixe * 0.5
    vol_mes_50 = ap_dia_50 * 30 * stake_fut_user
    lucro_mes_50 = vol_mes_50 * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 3] Se pegar 50% dos sinais de Futebol ({ap_dia_50:.1f}/dia):\n')
    f.write(f'  Apostas/mes: {ap_dia_50*30:.0f}\n')
    f.write(f'  Volume/mes: R$ {vol_mes_50:,.2f}\n')
    f.write(f'  Lucro/mes (ROI Peixe 9.17%): R$ {lucro_mes_50:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_50*12:,.2f}\n')
    
    # Cenario 4: Mesmo volume total, so que so futebol
    vol_mes_atual_total = (ap_total_user / dias_user) * 30 * stake_total_user
    lucro_mes_mesmo_vol = vol_mes_atual_total * (roi_futebol_peixe / 100)
    
    f.write(f'\n[CENARIO 4] Mesmo volume atual, mas TODO em Futebol (9.17% ROI):\n')
    f.write(f'  Volume/mes: R$ {vol_mes_atual_total:,.2f}\n')
    f.write(f'  Lucro/mes: R$ {lucro_mes_mesmo_vol:,.2f}\n')
    f.write(f'  Lucro/ano: R$ {lucro_mes_mesmo_vol*12:,.2f}\n')
    
    # ===================== BANCA NECESSARIA =====================
    f.write(f'\n4. BANCA NECESSARIA PARA CADA CENARIO\n')
    f.write('='*90 + '\n')
    
    f.write(f'  Cenario 1 (atual so futebol):     banca ~R$ {vol_mes_atual*0.15:,.0f} a R$ {vol_mes_atual*0.20:,.0f}\n')
    f.write(f'  Cenario 2 (todos os sinais):      banca ~R$ {vol_mes_peixe*0.15:,.0f} a R$ {vol_mes_peixe*0.20:,.0f}\n')
    f.write(f'  Cenario 3 (50% dos sinais):       banca ~R$ {vol_mes_50*0.15:,.0f} a R$ {vol_mes_50*0.20:,.0f}\n')
    
    # ===================== RISCO DA SUA AMOSTRA =====================
    f.write(f'\n5. RISCO: SEU ROI DE {roi_fut_user:.1f}% E SUSTENTAVEL?\n')
    f.write('='*90 + '\n')
    
    # Erro padrao do ROI no futebol
    g_fut = len(df_user_fut[df_user_fut['Estado']=='Ganha'])
    tx_fut = g_fut / ap_fut_user if ap_fut_user > 0 else 0
    odd_fut = df_user_fut['Odd_num'].mean()
    ev_fut = tx_fut * (odd_fut - 1) - (1 - tx_fut)
    var_fut = tx_fut * ((odd_fut - 1) - ev_fut)**2 + (1 - tx_fut) * ((-1) - ev_fut)**2
    desvio_fut = np.sqrt(var_fut)
    erro_padrao_fut = (desvio_fut / np.sqrt(ap_fut_user)) * 100
    ic_min = roi_fut_user - 1.96 * erro_padrao_fut
    ic_max = roi_fut_user + 1.96 * erro_padrao_fut
    
    f.write(f'  Parametros do seu Futebol:\n')
    f.write(f'  - Apostas: {ap_fut_user}\n')
    f.write(f'  - Odd media: {odd_fut:.2f}\n')
    f.write(f'  - Taxa acerto: {tx_fut*100:.1f}%\n')
    f.write(f'  - Erro padrao: {erro_padrao_fut:.2f}%\n')
    f.write(f'  - IC 95%: [{ic_min:.1f}%, {ic_max:.1f}%]\n')
    f.write(f'\n  O ROI real do Peixe no Futebol (9.17%) esta dentro do seu IC?\n')
    f.write(f'  {'SIM ✅ - Seu ROI de alta provavelmente e variacao positiva' if ic_min <= 9.17 <= ic_max else 'NAO ❌'}\n')
    f.write(f'\n  [IMPORTANTE] Com {ap_fut_user} apostas, seu ROI real de longo prazo\n')
    f.write(f'  provavelmente convergiria para ~9% (do Peixe), nao {roi_fut_user:.1f}%.\n')
    f.write(f'  Use 9.17% para projecoes realistas, nao {roi_fut_user:.1f}%.\n')
    
    # ===================== CONCLUSAO =====================
    f.write(f'\n6. CONCLUSAO: FUTEBOL EXCLUSIVO E VIAVEL?\n')
    f.write('='*90 + '\n')
    
    f.write(f'\n📊 RESPOSTAS:\n')
    f.write(f'\n1. Se o Peixe fizesse SÓ Futebol:\n')
    f.write(f'   - Teria {lucro_futebol_peixe:.0f}u em vez de {lucro_total_peixe:.0f}u\n')
    f.write(f'   - Perderia {lucro_outros_peixe:.0f}u ({lucro_outros_peixe/lucro_total_peixe*100:.1f}% do lucro)\n')
    f.write(f'   - Mas trabalharia 31% MENOS (11.089 vs 16.000 apostas)\n')
    f.write(f'   - Conclusao: Futebol sozinho ja e MUITO lucrativo\n')
    
    f.write(f'\n2. Para VOCE, Futebol exclusivo e suficiente?\n')
    f.write(f'   - Ritmo ATUAL: R$ {lucro_mes_peixe_roi:,.0f}/mes → R$ {lucro_mes_peixe_roi*12:,.0f}/ano\n')
    f.write(f'   - Ritmo TOTAL: R$ {lucro_mes_peixe_full:,.0f}/mes → R$ {lucro_mes_peixe_full*12:,.0f}/ano\n')
    f.write(f'\n   VEREDICTO:\n')
    if lucro_mes_peixe_roi >= 2000:
        f.write(f'   ✅ SIM! R$ {lucro_mes_peixe_roi:,.0f}/mes e excelente rendimento.\n')
    elif lucro_mes_peixe_roi >= 1000:
        f.write(f'   ✅ SIM! R$ {lucro_mes_peixe_roi:,.0f}/mes e um bom complemento de renda.\n')
    elif lucro_mes_peixe_roi >= 500:
        f.write(f'   ⚠️ R$ {lucro_mes_peixe_roi:,.0f}/mes e pouco, mas se escalar para 50%\n')
        f.write(f'      dos sinais, chegaria a R$ {lucro_mes_50:,.0f}/mes.\n')
    else:
        f.write(f'   ⚠️ R$ {lucro_mes_peixe_roi:,.0f}/mes e muito pouco. Voce PRECISA escalar volume.\n')
    
    f.write(f'\n3. Qual o gargalo?\n')
    f.write(f'   Voce pega apenas {(ap_fut_user/dias_user)/(apostas_futebol_peixe/365)*100:.1f}% dos sinais de futebol.\n')
    f.write(f'   Motivos provaveis:\n')
    f.write(f'   - Limitacoes de casas (nao consegue apostar em todas)\n')
    f.write(f'   - Falta de banca para cobrir todas as stakes\n')
    f.write(f'   - Nao ve os sinais a tempo (delay)\n')
    f.write(f'   - Seleciona arbitrariamente quais apostar\n')
    
    f.write(f'\n4. Recomendacao final:\n')
    f.write(f'   - Futebol exclusivo E viavel e ate mais EFICIENTE\n')
    f.write(f'   - Mas voce precisa de MAIS VOLUME (mais sinais por dia)\n')
    f.write(f'   - Meta: chegar a 50% dos sinais de futebol do Peixe (~15/dia)\n')
    f.write(f'   - Isso daria R$ {lucro_mes_50:,.0f}/mes com ROI realista de 9.17%\n')

print('Arquivo analise_futebol_exclusivo.txt gerado com sucesso.')
