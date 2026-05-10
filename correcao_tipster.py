import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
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

df_conc = df[df['Estado'].isin(['Ganha', 'Perdida'])].copy()

with open('relatorio_corrigido.txt', 'w', encoding='utf-8') as f:
    f.write('='*70 + '\n')
    f.write('CORRECAO: Todas as apostas sem tipster sao do PeixeEsperto\n')
    f.write('='*70 + '\n')
    
    peixe = df_conc[df_conc['Tipster_fix'] == 'PeixeEsperto']
    g_p = len(peixe[peixe['Estado']=='Ganha'])
    r_p = len(peixe[peixe['Estado']=='Perdida'])
    vol_p = peixe['Valor_num'].sum()
    luc_p = peixe['Lucro_num'].sum()
    roi_p = luc_p / vol_p * 100 if vol_p > 0 else 0
    tx_p = g_p / len(peixe) * 100 if len(peixe) > 0 else 0
    odd_p = peixe['Odd_num'].mean()
    stake_p = peixe['Valor_num'].mean()
    
    f.write(f'\nPEIXEESPERTO (com nan corrigido):\n')
    f.write(f'  Apostas:      {len(peixe)} ({g_p}G / {r_p}R)\n')
    f.write(f'  Volume:       R$ {vol_p:,.2f}\n')
    f.write(f'  Lucro:        R$ {luc_p:,.2f}\n')
    f.write(f'  ROI:          {roi_p:.2f}%\n')
    f.write(f'  Taxa acerto:  {tx_p:.2f}%\n')
    f.write(f'  Odd media:    {odd_p:.2f}\n')
    f.write(f'  Stake media:  R$ {stake_p:.2f}\n')
    
    f.write(f'\nCOMPARATIVO:\n')
    f.write(f'  Antes (so tipster preenchido): 30 apostas, ROI -12.88%\n')
    f.write(f'  Depois (com nan corrigido):    {len(peixe)} apostas, ROI {roi_p:.2f}%\n')
    
    # Casebre
    casebre = df_conc[df_conc['Tipster_fix'] == 'Casebre']
    if len(casebre) > 0:
        g_c = len(casebre[casebre['Estado']=='Ganha'])
        r_c = len(casebre[casebre['Estado']=='Perdida'])
        vol_c = casebre['Valor_num'].sum()
        luc_c = casebre['Lucro_num'].sum()
        roi_c = luc_c / vol_c * 100 if vol_c > 0 else 0
        tx_c = g_c / len(casebre) * 100
        f.write(f'\nCASEBRE:\n')
        f.write(f'  Apostas:      {len(casebre)} ({g_c}G / {r_c}R)\n')
        f.write(f'  Volume:       R$ {vol_c:,.2f}\n')
        f.write(f'  Lucro:        R$ {luc_c:,.2f}\n')
        f.write(f'  ROI:          {roi_c:.2f}%\n')
        f.write(f'  Taxa acerto:  {tx_c:.2f}%\n')
    
    # Geral
    total_g = len(df_conc[df_conc['Estado']=='Ganha'])
    total_r = len(df_conc[df_conc['Estado']=='Perdida'])
    total_vol = df_conc['Valor_num'].sum()
    total_luc = df_conc['Lucro_num'].sum()
    total_roi = total_luc / total_vol * 100 if total_vol > 0 else 0
    f.write(f'\nGERAL (todos os tipsters):\n')
    f.write(f'  Apostas:      {len(df_conc)} ({total_g}G / {total_r}R)\n')
    f.write(f'  Volume:       R$ {total_vol:,.2f}\n')
    f.write(f'  Lucro:        R$ {total_luc:,.2f}\n')
    f.write(f'  ROI:          {total_roi:.2f}%\n')
    
    # Comparativo final
    f.write(f'\n' + '='*70 + '\n')
    f.write('RESUMO COMPARATIVO FINAL\n')
    f.write('='*70 + '\n')
    f.write(f'{"Tipster":<15} | {"Apostas":>8} | {"Volume":>12} | {"Lucro":>12} | {"ROI":>8} | {"TxAc":>6}\n')
    f.write('-'*75 + '\n')
    f.write(f'{"PeixeEsperto":<15} | {len(peixe):>8} | R$ {vol_p:>8.2f} | R$ {luc_p:>8.2f} | {roi_p:>6.2f}% | {tx_p:>5.1f}%\n')
    f.write(f'{"Casebre":<15} | {len(casebre):>8} | R$ {vol_c:>8.2f} | R$ {luc_c:>8.2f} | {roi_c:>6.2f}% | {tx_c:>5.1f}%\n')
    f.write(f'{"TOTAL":<15} | {len(df_conc):>8} | R$ {total_vol:>8.2f} | R$ {total_luc:>8.2f} | {total_roi:>6.2f}% | {total_g/len(df_conc)*100:>5.1f}%\n')
    
    f.write('\n')
    f.write('TOP 10 MAIORES LUCROS (com tipster corrigido):\n')
    top10 = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Tipster_fix', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10.iterrows(), 1):
        f.write(f'#{i:2d} | {row["Data"]} | {row["Tipster_fix"]:12s} | Odd {row["Odd_num"]:5.1f} | R$ {row["Valor_num"]:6.2f} | Lucro R$ {row["Lucro_num"]:7.2f}\n')
    
    f.write('\n')
    f.write('TOP 10 MAIORES PREJUIZOS (com tipster corrigido):\n')
    top10p = df_conc.nsmallest(10, 'Lucro_num')[['Data', 'Tipster_fix', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10p.iterrows(), 1):
        f.write(f'#{i:2d} | {row["Data"]} | {row["Tipster_fix"]:12s} | Odd {row["Odd_num"]:5.1f} | R$ {row["Valor_num"]:6.2f} | Preju R$ {row["Lucro_num"]:7.2f}\n')
    
    # Benchmark corrigido
    peixe_real = {'ROI': 13.04, 'Taxa_Acerto': 34.70, 'Odd_Media': 3.52}
    peixe_user_dict = {'ROI': roi_p, 'Taxa_Acerto': tx_p, 'Odd_Media': odd_p}
    f.write('\n')
    f.write('BENCHMARK: SEU PEIXEESPERTO vs PEIXEESPERTO REAL\n')
    f.write('='*70 + '\n')
    f.write(f'{"Metrica":<15} | {"Tipster Real":<15} | {"Sua Copia":<15} | {"Diferenca":<15}\n')
    f.write('-'*65 + '\n')
    for k in ['ROI', 'Taxa_Acerto', 'Odd_Media']:
        v1 = peixe_real[k]
        v2 = peixe_user_dict[k]
        dif = v2 - v1
        f.write(f'{k:<15} | {v1:>14.2f}% | {v2:>14.2f}% | {dif:>+14.2f}%\n')

print('Arquivo relatorio_corrigido.txt gerado com sucesso.')
