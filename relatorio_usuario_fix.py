import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

df_user = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
df_user['Data_dt'] = pd.to_datetime(df_user['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df_user['AnoMes'] = df_user['Data_dt'].dt.to_period('M')

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').replace('%', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

cols = list(df_user.columns)
cot_col = [c for c in cols if 'cota' in c.lower()][0]
val_col = [c for c in cols if c.lower() == 'valor'][0]
luc_col = [c for c in cols if c.lower() == 'lucro'][0]

df_user['Odd_num'] = df_user[cot_col].apply(to_float)
df_user['Valor_num'] = df_user[val_col].apply(to_float)
df_user['Lucro_num'] = df_user[luc_col].apply(to_float)

with open('relatorio_usuario_completo.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('RELATORIO COMPLETO - ANALISE DE DESEMPENHO DO USUARIO\n')
    f.write('Benchmark: PeixeEsperto vs Casebre | Dados do Usuario\n')
    f.write('='*100 + '\n\n')
    
    df_conc = df_user[df_user['Estado'].isin(['Ganha', 'Perdida'])].copy()
    total_apostas = len(df_conc)
    total_valor = df_conc['Valor_num'].sum()
    total_lucro = df_conc['Lucro_num'].sum()
    greens = len(df_conc[df_conc['Estado'] == 'Ganha'])
    reds = len(df_conc[df_conc['Estado'] == 'Perdida'])
    taxa_acerto = greens / total_apostas * 100 if total_apostas > 0 else 0
    roi = total_lucro / total_valor * 100 if total_valor > 0 else 0
    odd_media = df_conc['Odd_num'].mean()
    stake_media = df_conc['Valor_num'].mean()
    
    f.write('1. RESUMO GERAL DO USUARIO\n')
    f.write('='*100 + '\n')
    f.write(f'Total apostas (concluidas):  {total_apostas}\n')
    f.write(f'Volume total:                R$ {total_valor:,.2f}\n')
    f.write(f'Lucro/Prejuizo:              R$ {total_lucro:,.2f}\n')
    f.write(f'ROI:                         {roi:.2f}%\n')
    f.write(f'Taxa de acerto:              {taxa_acerto:.2f}% ({greens}G / {reds}R)\n')
    f.write(f'Odd media:                   {odd_media:.2f}\n')
    f.write(f'Stake media:                 R$ {stake_media:,.2f}\n\n')
    
    f.write('--- Distribuicao por mes ---\n')
    for mes in sorted(df_user['AnoMes'].dropna().unique()):
        df_m = df_user[df_user['AnoMes'] == mes]
        df_m_c = df_m[df_m['Estado'].isin(['Ganha', 'Perdida'])]
        if len(df_m_c) > 0:
            luc = df_m_c['Lucro_num'].sum()
            vol = df_m_c['Valor_num'].sum()
            roi_m = luc / vol * 100 if vol > 0 else 0
            tx = len(df_m_c[df_m_c['Estado']=='Ganha']) / len(df_m_c) * 100
            f.write(f'  {mes}: {len(df_m_c)} apostas | R$ {vol:,.2f} | Lucro R$ {luc:,.2f} | ROI {roi_m:.2f}% | TxAc {tx:.1f}%\n')
    
    f.write('\n')
    f.write('2. DESEMPENHO POR TIPSTER (NA SUA PLANILHA)\n')
    f.write('='*100 + '\n')
    for tip in ['PeixeEsperto', 'Casebre']:
        df_t = df_user[df_user['Tipster'] == tip]
        df_t_c = df_t[df_t['Estado'].isin(['Ganha', 'Perdida'])]
        if len(df_t_c) == 0:
            continue
        g = len(df_t_c[df_t_c['Estado']=='Ganha'])
        r = len(df_t_c[df_t_c['Estado']=='Perdida'])
        vol = df_t_c['Valor_num'].sum()
        luc = df_t_c['Lucro_num'].sum()
        roi_t = luc / vol * 100 if vol > 0 else 0
        tx = g / len(df_t_c) * 100
        odd_m = df_t_c['Odd_num'].mean()
        stake_m = df_t_c['Valor_num'].mean()
        
        f.write(f'\n{tip}:\n')
        f.write(f'  Apostas:      {len(df_t_c)} ({g}G / {r}R)\n')
        f.write(f'  Volume:       R$ {vol:,.2f}\n')
        f.write(f'  Lucro:        R$ {luc:,.2f}\n')
        f.write(f'  ROI:          {roi_t:.2f}%\n')
        f.write(f'  Taxa acerto:  {tx:.2f}%\n')
        f.write(f'  Odd media:    {odd_m:.2f}\n')
        f.write(f'  Stake media:  R$ {stake_m:,.2f}\n')
    
    f.write('\n')
    f.write('3. BENCHMARK: SEU DESEMPENHO vs DESEMPENHO REAL DOS TIPSTERS\n')
    f.write('='*100 + '\n')
    peixe_real = {'ROI': 13.04, 'Taxa_Acerto': 34.70, 'Odd_Media': 3.52}
    df_peixe = df_user[df_user['Tipster']=='PeixeEsperto']
    df_peixe_c = df_peixe[df_peixe['Estado'].isin(['Ganha', 'Perdida'])]
    peixe_user = {
        'ROI': df_peixe_c['Lucro_num'].sum() / df_peixe_c['Valor_num'].sum() * 100,
        'Taxa_Acerto': len(df_peixe_c[df_peixe_c['Estado']=='Ganha']) / len(df_peixe_c) * 100,
        'Odd_Media': df_peixe_c['Odd_num'].mean()
    }
    
    f.write('\n--- PEIXEESPERTO ---\n')
    f.write(f'{"Metrica":<15} | {"Tipster Real":<15} | {"Sua Copia":<15} | {"Diferenca":<15}\n')
    f.write('-'*65 + '\n')
    for k in ['ROI', 'Taxa_Acerto', 'Odd_Media']:
        v1 = peixe_real[k]
        v2 = peixe_user[k]
        dif = v2 - v1
        f.write(f'{k:<15} | {v1:>14.2f}% | {v2:>14.2f}% | {dif:>+14.2f}%\n')
    
    f.write('\n')
    f.write('4. ANALISE DE SEQUENCIAS\n')
    f.write('='*100 + '\n')
    df_seq = df_conc.sort_values('Data_dt').copy()
    estados = df_seq['Estado'].tolist()
    def analyze_sequences(states):
        sequences = []
        current = states[0] if states else None
        count = 0
        for s in states:
            if s == current:
                count += 1
            else:
                sequences.append((current, count))
                current = s
                count = 1
        if current:
            sequences.append((current, count))
        return sequences
    seqs = analyze_sequences(estados)
    red_seqs = [l for s, l in seqs if s == 'Perdida']
    green_seqs = [l for s, l in seqs if s == 'Ganha']
    f.write(f'Total sequencias:     {len(seqs)}\n')
    f.write(f'Maior seq Perdida:    {max(red_seqs) if red_seqs else 0}\n')
    f.write(f'Maior seq Ganha:      {max(green_seqs) if green_seqs else 0}\n')
    f.write(f'Media seq Perdida:    {np.mean(red_seqs):.2f}\n')
    f.write(f'Media seq Ganha:      {np.mean(green_seqs):.2f}\n')
    
    binary = [1 if s == 'Ganha' else 0 for s in estados]
    n1 = sum(binary)
    n2 = len(binary) - n1
    n = n1 + n2
    runs = 1
    for i in range(1, len(binary)):
        if binary[i] != binary[i-1]:
            runs += 1
    mu_runs = (2 * n1 * n2) / n + 1
    sigma_runs = np.sqrt((2 * n1 * n2 * (2 * n1 * n2 - n)) / (n**2 * (n - 1)))
    z_runs = (runs - mu_runs) / sigma_runs if sigma_runs > 0 else 0
    f.write(f'\nRuns Test: Z = {z_runs:.2f}\n')
    f.write('Aleatorio\n' if abs(z_runs) < 1.96 else 'NAO aleatorio\n')
    
    f.write('\n')
    f.write('5. STAKES E GESTAO DE BANCA\n')
    f.write('='*100 + '\n')
    stakes = df_conc['Valor_num']
    f.write(f'Maior stake:    R$ {stakes.max():,.2f}\n')
    f.write(f'Menor stake:    R$ {stakes.min():,.2f}\n')
    f.write(f'Media:          R$ {stakes.mean():,.2f}\n')
    f.write(f'Mediana:        R$ {stakes.median():,.2f}\n')
    f.write(f'Desvio padrao:  R$ {stakes.std():,.2f}\n')
    f.write(f'P25:            R$ {stakes.quantile(0.25):,.2f}\n')
    f.write(f'P75:            R$ {stakes.quantile(0.75):,.2f}\n')
    f.write(f'P90:            R$ {stakes.quantile(0.90):,.2f}\n')
    f.write(f'P95:            R$ {stakes.quantile(0.95):,.2f}\n')
    
    bins_stake = [0, 10, 25, 50, 100, 200, 500, float('inf')]
    labels_stake = ['ate 10', '10-25', '25-50', '50-100', '100-200', '200-500', '500+']
    df_conc['Stake_bin'] = pd.cut(df_conc['Valor_num'], bins=bins_stake, labels=labels_stake)
    f.write(f'\nDistribuicao de stakes:\n')
    for idx, val in df_conc['Stake_bin'].value_counts().sort_index().items():
        f.write(f'  {idx:>8s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)\n')
    
    f.write('\n')
    f.write('6. ANALISE DE ODDS\n')
    f.write('='*100 + '\n')
    odds = df_conc['Odd_num']
    f.write(f'Maior odd:    {odds.max():.2f}\n')
    f.write(f'Menor odd:    {odds.min():.2f}\n')
    f.write(f'Media:        {odds.mean():.2f}\n')
    f.write(f'Mediana:      {odds.median():.2f}\n')
    moda_odds = odds.mode().values[0] if len(odds.mode().values) > 0 else 'N/A'
    f.write(f'Moda:         {moda_odds}\n')
    f.write(f'Desvio:       {odds.std():.2f}\n')
    
    bins_odd = [0, 1.5, 2, 2.5, 3, 4, 5, 7, 10, float('inf')]
    labels_odd = ['<1.5', '1.5-2', '2-2.5', '2.5-3', '3-4', '4-5', '5-7', '7-10', '10+']
    df_conc['Odd_bin'] = pd.cut(df_conc['Odd_num'], bins=bins_odd, labels=labels_odd)
    f.write(f'\nDistribuicao por faixa:\n')
    for idx, val in df_conc['Odd_bin'].value_counts().sort_index().items():
        greens_f = len(df_conc[(df_conc['Odd_bin'] == idx) & (df_conc['Estado'] == 'Ganha')])
        tx = greens_f / val * 100 if val > 0 else 0
        f.write(f'  Odd {idx:>6s}: {val:4d} ({val/len(df_conc)*100:5.2f}%) | TxAc: {tx:5.2f}%\n')
    
    f.write('\n')
    f.write('7. ANALISE DE LUCROS E PREJUIZOS\n')
    f.write('='*100 + '\n')
    lucros = df_conc['Lucro_num']
    f.write(f'Maior lucro:     R$ {lucros.max():,.2f}\n')
    f.write(f'Maior prejuizo:  R$ {lucros.min():,.2f}\n')
    f.write(f'Media:           R$ {lucros.mean():,.2f}\n')
    f.write(f'Mediana:         R$ {lucros.median():,.2f}\n')
    f.write(f'Desvio padrao:   R$ {lucros.std():,.2f}\n')
    
    bins_luc = [-float('inf'), -100, -50, -25, 0, 25, 50, 100, 200, float('inf')]
    labels_luc = ['<-100', '-100 a -50', '-50 a -25', '-25 a 0', '0 a 25', '25 a 50', '50 a 100', '100 a 200', '200+']
    df_conc['Luc_bin'] = pd.cut(df_conc['Lucro_num'], bins=bins_luc, labels=labels_luc)
    f.write(f'\nDistribuicao de lucros:\n')
    for idx, val in df_conc['Luc_bin'].value_counts().sort_index().items():
        f.write(f'  {idx:>12s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)\n')
    
    f.write('\n')
    f.write('8. TOP 10 MAIORES LUCROS\n')
    f.write('='*100 + '\n')
    top10_lucros = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Tipster', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_lucros.iterrows(), 1):
        ts = row['Tipster'] if pd.notna(row['Tipster']) else 'nan'
        f.write(f'#{i:2d} | {row["Data"]} | {ts:12s} | Odd {row["Odd_num"]:5.1f} | R$ {row["Valor_num"]:6.2f} | Lucro R$ {row["Lucro_num"]:7.2f}\n')
    
    f.write('\n')
    f.write('9. TOP 10 MAIORES PREJUIZOS\n')
    f.write('='*100 + '\n')
    top10_preju = df_conc.nsmallest(10, 'Lucro_num')[['Data', 'Tipster', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_preju.iterrows(), 1):
        ts = row['Tipster'] if pd.notna(row['Tipster']) else 'nan'
        f.write(f'#{i:2d} | {row["Data"]} | {ts:12s} | Odd {row["Odd_num"]:5.1f} | R$ {row["Valor_num"]:6.2f} | Preju R$ {row["Lucro_num"]:7.2f}\n')
    
    f.write('\n')
    f.write('10. DESEMPENHO POR CASA\n')
    f.write('='*100 + '\n')
    f.write(f'{"Casa":<20} | Ap |    Volume |     Lucro |   ROI | TxAc |  Odd\n')
    f.write('-'*75 + '\n')
    for casa in df_conc['Casa de apostas'].value_counts().index:
        df_c = df_conc[df_conc['Casa de apostas'] == casa]
        g_c = len(df_c[df_c['Estado']=='Ganha'])
        tx_c = g_c / len(df_c) * 100 if len(df_c) > 0 else 0
        vol_c = df_c['Valor_num'].sum()
        luc_c = df_c['Lucro_num'].sum()
        roi_c = luc_c / vol_c * 100 if vol_c > 0 else 0
        odd_c = df_c['Odd_num'].mean()
        f.write(f'{casa:<20} | {len(df_c):3d} | R$ {vol_c:7.2f} | R$ {luc_c:7.2f} | {roi_c:5.1f}% | {tx_c:4.1f}% | {odd_c:.2f}\n')
    
    f.write('\n')
    f.write('11. DESEMPENHO POR ESPORTE\n')
    f.write('='*100 + '\n')
    f.write(f'{"Esporte":<20} | Ap |    Volume |     Lucro |   ROI | TxAc |  Odd\n')
    f.write('-'*75 + '\n')
    for esp in df_conc['Esporte'].value_counts().index:
        df_e = df_conc[df_conc['Esporte'] == esp]
        g_e = len(df_e[df_e['Estado']=='Ganha'])
        tx_e = g_e / len(df_e) * 100 if len(df_e) > 0 else 0
        vol_e = df_e['Valor_num'].sum()
        luc_e = df_e['Lucro_num'].sum()
        roi_e = luc_e / vol_e * 100 if vol_e > 0 else 0
        odd_e = df_e['Odd_num'].mean()
        f.write(f'{esp:<20} | {len(df_e):3d} | R$ {vol_e:7.2f} | R$ {luc_e:7.2f} | {roi_e:5.1f}% | {tx_e:4.1f}% | {odd_e:.2f}\n')
    
    f.write('\n')
    f.write('12. INSIGHTS E RECOMENDACOES PARA OTIMIZACAO\n')
    f.write('='*100 + '\n')
    
    f.write('\n--- Pontos Fortes ---\n')
    if roi > 0:
        f.write(f'[OK] ROI positivo: {roi:.2f}% (voce esta lucrando)\n')
    if taxa_acerto > 30:
        f.write(f'[OK] Taxa de acerto solida: {taxa_acerto:.1f}%\n')
    if roi >= 8:
        f.write(f'[OK] ROI acima da meta de 8%: {roi:.2f}%\n')
    
    f.write('\n--- Pontos de Atencao ---\n')
    if roi < 8:
        f.write(f'[ALERTA] ROI abaixo da meta de 8-12%: {roi:.2f}%\n')
    if stake_media < 40:
        f.write(f'[ALERTA] Stake media baixa: R$ {stake_media:.2f} (pode limitar crescimento)\n')
    if max(red_seqs) > 10:
        f.write(f'[ALERTA] Maior sequencia de reds: {max(red_seqs)} (prepare-se psicologicamente)\n')
    
    f.write('\n--- Gaps vs Tipsters ---\n')
    roi_peixe_user = peixe_user['ROI']
    roi_peixe_real = peixe_real['ROI']
    tx_peixe_user = peixe_user['Taxa_Acerto']
    tx_peixe_real = peixe_real['Taxa_Acerto']
    if roi_peixe_user < roi_peixe_real:
        f.write(f'[ALERTA] Seu ROI seguindo Peixe ({roi_peixe_user:.1f}%) esta ABAIXO do ROI real dele ({roi_peixe_real:.1f}%)\n')
        f.write('   Possiveis causas: stakes diferentes, limites de casas, ou apostas em momentos diferentes\n')
    if tx_peixe_user < tx_peixe_real:
        f.write(f'[ALERTA] Sua taxa de acerto ({tx_peixe_user:.1f}%) < taxa do Peixe ({tx_peixe_real:.1f}%)\n')
    
    f.write('\n--- Recomendacoes ---\n')
    f.write('1. Aumente stakes gradativamente se a banca permite\n')
    f.write('2. Foque no tipster com melhor ROI (verificar quem esta performando)\n')
    f.write('3. Diversifique casas de apostas para evitar limitacoes\n')
    f.write('4. Registre closing odds para medir edge real\n')
    f.write('5. Mantenha disciplina em sequencias de reds\n')

print('Arquivo relatorio_usuario_completo.txt gerado com sucesso.')
