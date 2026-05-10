import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df['Dia'] = df['Data_dt'].dt.date
df['Hora'] = df['Data_dt'].dt.hour

cols = list(df.columns)
cot_col = [c for c in cols if 'cota' in c.lower()][0]
val_col = [c for c in cols if c.lower() == 'valor'][0]
luc_col = [c for c in cols if c.lower() == 'lucro'][0]
tit_col = [c for c in cols if 't' in c.lower() and 'tulo' in c.lower()][0] if any('t' in c.lower() and 'tulo' in c.lower() for c in cols) else cols[3]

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

df_conc = df[df['Estado'].isin(['Ganha', 'Perdida'])].copy()

with open('analise_profunda.txt', 'w', encoding='utf-8') as f:
    f.write('='*80 + '\n')
    f.write('ANALISE PROFUNDA - O QUE VOCE ESTA ERRANDO\n')
    f.write('ROI Real PeixeEsperto: 7.43% | Casebre: agressivo/inconsistente\n')
    f.write('='*80 + '\n')
    
    # ===================== BENCHMARK CORRIGIDO =====================
    f.write('\n1. BENCHMARK CORRIGIDO (ROI REAL PEIXE = 7.43%)\n')
    f.write('='*80 + '\n')
    peixe = df_conc[df_conc['Tipster_fix'] == 'PeixeEsperto']
    g_p = len(peixe[peixe['Estado']=='Ganha'])
    r_p = len(peixe[peixe['Estado']=='Perdida'])
    vol_p = peixe['Valor_num'].sum()
    luc_p = peixe['Lucro_num'].sum()
    roi_p = luc_p / vol_p * 100 if vol_p > 0 else 0
    tx_p = g_p / len(peixe) * 100 if len(peixe) > 0 else 0
    odd_p = peixe['Odd_num'].mean()
    
    casebre = df_conc[df_conc['Tipster_fix'] == 'Casebre']
    g_c = len(casebre[casebre['Estado']=='Ganha'])
    r_c = len(casebre[casebre['Estado']=='Perdida'])
    vol_c = casebre['Valor_num'].sum()
    luc_c = casebre['Lucro_num'].sum()
    roi_c = luc_c / vol_c * 100 if vol_c > 0 else 0
    tx_c = g_c / len(casebre) * 100
    
    peixe_real_roi = 7.43
    peixe_real_tx = 34.70
    peixe_real_odd = 3.52
    
    f.write(f'\n--- PEIXEESPERTO ---\n')
    f.write(f'{"Metrica":<15} | {"Tipster Real":<15} | {"Sua Copia":<15} | {"Diferenca":<15}\n')
    f.write('-'*65 + '\n')
    f.write(f'{"ROI":<15} | {peixe_real_roi:>14.2f}% | {roi_p:>14.2f}% | {roi_p - peixe_real_roi:>+14.2f}%\n')
    f.write(f'{"Taxa_Acerto":<15} | {peixe_real_tx:>14.2f}% | {tx_p:>14.2f}% | {tx_p - peixe_real_tx:>+14.2f}%\n')
    f.write(f'{"Odd_Media":<15} | {peixe_real_odd:>14.2f}  | {odd_p:>14.2f}  | {odd_p - peixe_real_odd:>+14.2f}\n')
    
    if roi_p >= peixe_real_roi:
        f.write(f'\n[OK] Voce esta REPLICANDO BEM o PeixeEsperto! ROI {roi_p:.2f}% vs real {peixe_real_roi:.2f}%\n')
    else:
        gap = peixe_real_roi - roi_p
        f.write(f'\n[ALERTA] Voce esta {gap:.2f}% ABAIXO do Peixe real.\n')
        f.write(f'   Causa provavel: odds mais altas ({odd_p:.2f} vs {peixe_real_odd:.2f}) = apostando tarde ou em linhas erradas\n')
    
    # ===================== PIORES ESPORTES =====================
    f.write('\n2. PIORES ESPORTES (onde voce mais perde)\n')
    f.write('='*80 + '\n')
    f.write(f'{"Esporte":<20} | Ap |    Volume |     Lucro |   ROI | TxAc | Odd\n')
    f.write('-'*75 + '\n')
    esportes_ruins = []
    for esp in df_conc['Esporte'].value_counts().index:
        df_e = df_conc[df_conc['Esporte'] == esp]
        g_e = len(df_e[df_e['Estado']=='Ganha'])
        tx_e = g_e / len(df_e) * 100 if len(df_e) > 0 else 0
        vol_e = df_e['Valor_num'].sum()
        luc_e = df_e['Lucro_num'].sum()
        roi_e = luc_e / vol_e * 100 if vol_e > 0 else 0
        odd_e = df_e['Odd_num'].mean()
        f.write(f'{esp:<20} | {len(df_e):3d} | R$ {vol_e:7.2f} | R$ {luc_e:7.2f} | {roi_e:5.1f}% | {tx_e:4.1f}% | {odd_e:.2f}\n')
        if len(df_e) >= 3:
            esportes_ruins.append((esp, len(df_e), roi_e, luc_e))
    
    esportes_ruins.sort(key=lambda x: x[2])
    f.write(f'\n--- RANKING DOS PIORES ESPORTES ---\n')
    for esp, ap, roi, luc in esportes_ruins[:5]:
        f.write(f'  {esp}: {ap} apostas, ROI {roi:.1f}%, Lucro R$ {luc:.2f}\n')
    
    # ===================== PIORES CASAS =====================
    f.write('\n3. PIORES CASAS DE APOSTAS\n')
    f.write('='*80 + '\n')
    f.write(f'{"Casa":<20} | Ap |    Volume |     Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    casas_ruins = []
    for casa in df_conc['Casa de apostas'].value_counts().index:
        df_c = df_conc[df_conc['Casa de apostas'] == casa]
        g_c = len(df_c[df_c['Estado']=='Ganha'])
        tx_c = g_c / len(df_c) * 100 if len(df_c) > 0 else 0
        vol_c = df_c['Valor_num'].sum()
        luc_c = df_c['Lucro_num'].sum()
        roi_c = luc_c / vol_c * 100 if vol_c > 0 else 0
        f.write(f'{casa:<20} | {len(df_c):3d} | R$ {vol_c:7.2f} | R$ {luc_c:7.2f} | {roi_c:5.1f}% | {tx_c:4.1f}%\n')
        if len(df_c) >= 3:
            casas_ruins.append((casa, len(df_c), roi_c, luc_c, vol_c))
    
    casas_ruins.sort(key=lambda x: x[2])
    f.write(f'\n--- RANKING DAS PIORES CASAS ---\n')
    for casa, ap, roi, luc, vol in casas_ruins[:5]:
        f.write(f'  {casa}: {ap} apostas, R$ {vol:.2f} volume, ROI {roi:.1f}%, Lucro R$ {luc:.2f}\n')
    
    # ===================== ANALISE CASEBRE - MULTIPLAS APOSTAS =====================
    f.write('\n4. ANALISE CASEBRE - MULTIPLAS APOSTAS NO MESMO EVENTO\n')
    f.write('='*80 + '\n')
    
    casebre_all = df[df['Tipster_fix'] == 'Casebre'].copy()
    casebre_all['DiaHora'] = casebre_all['Data_dt'].dt.round('2h')
    
    # Agrupar por dia + hora aproximada para detectar multiplas no mesmo evento
    grupos = casebre_all.groupby('DiaHora')
    multiplas = []
    for hora, grp in grupos:
        if len(grp) > 1:
            multiplas.append((hora, len(grp), grp['Valor_num'].sum(), grp['Lucro_num'].sum(), list(grp['Odd_num'])))
    
    f.write(f'Total de eventos com multiplas apostas Casebre: {len(multiplas)}\n')
    f.write(f'Total de apostas Casebre em eventos multiplos: {sum(m[1] for m in multiplas)}\n')
    
    if multiplas:
        f.write(f'\n--- Eventos com multiplas apostas ---\n')
        for hora, qtd, vol, luc, odds in sorted(multiplas, key=lambda x: x[1], reverse=True)[:10]:
            f.write(f'  {hora}: {qtd} apostas | Vol R$ {vol:.2f} | Lucro R$ {luc:.2f} | Odds: {odds}\n')
    
    # Analisar se multiplas apostas no mesmo evento sao lucrativas
    if multiplas:
        lucro_multiplas = sum(m[3] for m in multiplas)
        vol_multiplas = sum(m[2] for m in multiplas)
        roi_multiplas = lucro_multiplas / vol_multiplas * 100 if vol_multiplas > 0 else 0
        f.write(f'\nResultado de apostas em eventos multiplos: R$ {lucro_multiplas:.2f} (ROI {roi_multiplas:.2f}%)\n')
    
    # ===================== ANALISE POR HORARIO =====================
    f.write('\n5. ANALISE POR HORARIO DO DIA\n')
    f.write('='*80 + '\n')
    df_conc['Hora'] = df_conc['Data_dt'].dt.hour
    f.write(f'{"Horario":<15} | Ap |    Volume |     Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    horarios = []
    for h in sorted(df_conc['Hora'].dropna().unique()):
        df_h = df_conc[df_conc['Hora'] == h]
        g_h = len(df_h[df_h['Estado']=='Ganha'])
        tx_h = g_h / len(df_h) * 100 if len(df_h) > 0 else 0
        vol_h = df_h['Valor_num'].sum()
        luc_h = df_h['Lucro_num'].sum()
        roi_h = luc_h / vol_h * 100 if vol_h > 0 else 0
        f.write(f'{h:02d}:00h         | {len(df_h):3d} | R$ {vol_h:7.2f} | R$ {luc_h:7.2f} | {roi_h:5.1f}% | {tx_h:4.1f}%\n')
        if len(df_h) >= 3:
            horarios.append((h, len(df_h), roi_h, luc_h))
    
    horarios.sort(key=lambda x: x[2])
    f.write(f'\n--- Piores horarios ---\n')
    for h, ap, roi, luc in horarios[:3]:
        f.write(f'  {h:02d}:00h: {ap} apostas, ROI {roi:.1f}%\n')
    f.write(f'--- Melhores horarios ---\n')
    for h, ap, roi, luc in horarios[-3:]:
        f.write(f'  {h:02d}:00h: {ap} apostas, ROI {roi:.1f}%\n')
    
    # ===================== ANALISE POR ODD =====================
    f.write('\n6. ANALISE POR FAIXA DE ODD\n')
    f.write('='*80 + '\n')
    bins_odd = [0, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 10, float('inf')]
    labels_odd = ['<2', '2-2.5', '2.5-3', '3-3.5', '3.5-4', '4-5', '5-6', '6-8', '8-10', '10+']
    df_conc['Odd_bin'] = pd.cut(df_conc['Odd_num'], bins=bins_odd, labels=labels_odd)
    f.write(f'{"Faixa Odd":<12} | Ap |    Volume |     Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    odds_ruins = []
    for idx in labels_odd:
        df_o = df_conc[df_conc['Odd_bin'] == idx]
        if len(df_o) == 0:
            continue
        g_o = len(df_o[df_o['Estado']=='Ganha'])
        tx_o = g_o / len(df_o) * 100
        vol_o = df_o['Valor_num'].sum()
        luc_o = df_o['Lucro_num'].sum()
        roi_o = luc_o / vol_o * 100 if vol_o > 0 else 0
        f.write(f'{idx:<12} | {len(df_o):3d} | R$ {vol_o:7.2f} | R$ {luc_o:7.2f} | {roi_o:5.1f}% | {tx_o:4.1f}%\n')
        if len(df_o) >= 5:
            odds_ruins.append((idx, len(df_o), roi_o, luc_o))
    
    odds_ruins.sort(key=lambda x: x[2])
    f.write(f'\n--- Piores faixas de odd ---\n')
    for faixa, ap, roi, luc in odds_ruins[:3]:
        f.write(f'  Odd {faixa}: {ap} apostas, ROI {roi:.1f}%\n')
    
    # ===================== PROJECAO 1500 APOSTAS =====================
    f.write('\n7. PROJECAO FINANCEIRA - MES COM 1500 APOSTAS\n')
    f.write('='*80 + '\n')
    
    stake_media = df_conc['Valor_num'].mean()
    vol_total_atual = df_conc['Valor_num'].sum()
    n_apostas_atual = len(df_conc)
    roi_geral = df_conc['Lucro_num'].sum() / vol_total_atual * 100
    
    # Baseado nos dados atuais
    vol_por_aposta = vol_total_atual / n_apostas_atual
    
    f.write(f'Dados atuais de base:\n')
    f.write(f'  Apostas na amostra: {n_apostas_atual}\n')
    f.write(f'  Volume total: R$ {vol_total_atual:,.2f}\n')
    f.write(f'  Stake media: R$ {stake_media:.2f}\n')
    f.write(f'  Volume medio por aposta: R$ {vol_por_aposta:.2f}\n')
    f.write(f'  ROI geral observado: {roi_geral:.2f}%\n\n')
    
    f.write('--- PROJECAO PARA 1500 APOSTAS/MES ---\n')
    
    # Cenario 1: Mantendo stake media atual
    vol_1500_c1 = 1500 * stake_media
    lucro_1500_c1 = vol_1500_c1 * (roi_geral / 100)
    f.write(f'\n[CENARIO 1] Stake media atual (R$ {stake_media:.2f}):\n')
    f.write(f'  Volume mensal: R$ {vol_1500_c1:,.2f}\n')
    f.write(f'  Lucro esperado (ROI {roi_geral:.2f}%): R$ {lucro_1500_c1:,.2f}\n')
    
    # Cenario 2: Volume proporcional (mesmo padrao)
    vol_1500_c2 = 1500 * vol_por_aposta
    lucro_1500_c2 = vol_1500_c2 * (roi_geral / 100)
    f.write(f'\n[CENARIO 2] Volume proporcional (R$ {vol_por_aposta:.2f}/aposta):\n')
    f.write(f'  Volume mensal: R$ {vol_1500_c2:,.2f}\n')
    f.write(f'  Lucro esperado (ROI {roi_geral:.2f}%): R$ {lucro_1500_c2:,.2f}\n')
    
    # Cenario 3: Otimizado (melhorando para igualar Peixe real 7.43%)
    roi_otimista = 7.43
    lucro_1500_c3 = vol_1500_c2 * (roi_otimista / 100)
    f.write(f'\n[CENARIO 3] Se voce replicar o ROI real do Peixe ({roi_otimista:.2f}%):\n')
    f.write(f'  Volume mensal: R$ {vol_1500_c2:,.2f}\n')
    f.write(f'  Lucro esperado: R$ {lucro_1500_c3:,.2f}\n')
    
    # Cenario 4: Pessimista (metade do ROI atual)
    roi_pessimista = roi_geral / 2
    lucro_1500_c4 = vol_1500_c2 * (roi_pessimista / 100)
    f.write(f'\n[CENARIO 4] Pessimista (metade do ROI, {roi_pessimista:.2f}%):\n')
    f.write(f'  Volume mensal: R$ {vol_1500_c2:,.2f}\n')
    f.write(f'  Lucro esperado: R$ {lucro_1500_c4:,.2f}\n')
    
    # Banca necessaria
    banca_estimada = vol_1500_c2 * 0.15  # 15% do volume como banca minima
    f.write(f'\n--- BANCA RECOMENDADA ---\n')
    f.write(f'  Para operar R$ {vol_1500_c2:,.2f}/mes, recomenda-se banca de:\n')
    f.write(f'  Conservadora (20%): R$ {vol_1500_c2 * 0.20:,.2f}\n')
    f.write(f'  Moderada (15%):     R$ {vol_1500_c2 * 0.15:,.2f}\n')
    f.write(f'  Agressiva (10%):    R$ {vol_1500_c2 * 0.10:,.2f}\n')
    
    # ===================== RESUMO DOS ERROS =====================
    f.write('\n8. RESUMO - O QUE VOCE ESTA ERRANDO\n')
    f.write('='*80 + '\n')
    
    # Identificar os 3 maiores problemas
    problemas = []
    
    # Problema 1: Esportes ruins
    if esportes_ruins and esportes_ruins[0][2] < -10:
        pior_esp = esportes_ruins[0]
        problemas.append(f'1. Esporte ruim: {pior_esp[0]} ({pior_esp[1]} apostas, ROI {pior_esp[2]:.1f}%)')
    
    # Problema 2: Casas ruins
    if casas_ruins and casas_ruins[0][2] < -20:
        pior_casa = casas_ruins[0]
        problemas.append(f'2. Casa problematica: {pior_casa[0]} ({pior_casa[1]} apostas, ROI {pior_casa[2]:.1f}%)')
    
    # Problema 3: Odds altas
    if odd_p > peixe_real_odd + 0.5:
        problemas.append(f'3. Odds muito altas: sua media {odd_p:.2f} vs {peixe_real_odd:.2f} do Peixe (apostando tarde?)')
    
    # Problema 4: Casebre multiplas
    if multiplas and len(multiplas) > 3:
        problemas.append(f'4. Casebre em eventos multiplos: {len(multiplas)} eventos com apostas multiplas')
    
    for p in problemas:
        f.write(f'{p}\n')
    
    f.write(f'\n--- RECOMENDACOES PRIORITARIAS ---\n')
    f.write(f'1. PARE de apostar nos esportes com ROI negativo profundo\n')
    f.write(f'2. Reduza ou elimine as casas com ROI < -50%\n')
    f.write(f'3. Tente replicar odds mais proximas do Peixe (nao aposte se subiu muito)\n')
    f.write(f'4. Cuidado com multiplas apostas Casebre no mesmo evento (ralo de variancia)\n')
    f.write(f'5. Foque em Futebol e Basquete (se lucrativo), evite os outros\n')

print('Arquivo analise_profunda.txt gerado com sucesso.')
