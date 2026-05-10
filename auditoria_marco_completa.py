import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

cols = ['message_id', 'Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd', 'Column1', 'Freebet', 'Estado', 'Lucro', 'Stake', 'chat_premiado', 'Tipster']
df = pd.read_excel('Relatorio_gratuito_20260506.xlsx', engine='openpyxl', header=0)

df['Data_dt'] = pd.to_datetime(df['Data'], errors='coerce')
df['AnoMes'] = df['Data_dt'].dt.to_period('M')

df_mar = df[df['AnoMes'] == '2026-03'].copy()

def to_float(x):
    if pd.isna(x): return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').strip()
        try: return float(x)
        except: return np.nan
    return float(x)

df_mar['Odd_num'] = df_mar['Odd'].apply(to_float)
df_mar['Stake_num'] = df_mar['Stake'].apply(to_float)
df_mar['Valor_num'] = df_mar['Stake_num'] * 100  # Stake em unidades de 100
df_mar['Lucro_num'] = df_mar['Lucro'].apply(to_float)

with open('relatorio_auditoria_marco2026.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('AUDITORIA COMPLETA - MARCO/2026\n')
    f.write('='*100 + '\n\n')
    
    f.write(f'Total registros no arquivo: {len(df)}\n')
    f.write(f'Registros de Marco/2026: {len(df_mar)}\n')
    f.write(f'Distribuicao de Estado:\n{df_mar["Estado"].value_counts()}\n')
    
    df_conc = df_mar[df_mar['Estado'].isin(['Ganha', 'Perdida'])].copy()
    f.write(f'\nApostas concluidas (Ganha/Perdida): {len(df_conc)}\n\n')
    
    # 1. RESUMO
    f.write('='*100 + '\n')
    f.write('1. RESUMO GERAL\n')
    f.write('='*100 + '\n')
    total_apostas = len(df_conc)
    total_valor = df_conc['Valor_num'].sum()
    total_lucro = df_conc['Lucro_num'].sum()
    greens = len(df_conc[df_conc['Estado'] == 'Ganha'])
    reds = len(df_conc[df_conc['Estado'] == 'Perdida'])
    taxa_acerto = greens / total_apostas * 100 if total_apostas > 0 else 0
    roi = total_lucro / total_valor * 100 if total_valor > 0 else 0
    odd_media = df_conc['Odd_num'].mean()
    odd_mediana = df_conc['Odd_num'].median()
    stake_media = df_conc['Valor_num'].mean()
    stake_mediana = df_conc['Valor_num'].median()
    
    f.write(f'Total apostas:        {total_apostas}\n')
    f.write(f'Volume apostado:      R$ {total_valor:,.2f}\n')
    f.write(f'Lucro total:          R$ {total_lucro:,.2f}\n')
    f.write(f'ROI:                  {roi:.2f}%\n')
    f.write(f'Taxa acerto:          {taxa_acerto:.2f}% ({greens}G / {reds}R)\n')
    f.write(f'Odd media:            {odd_media:.2f}\n')
    f.write(f'Odd mediana:          {odd_mediana:.2f}\n')
    f.write(f'Stake media:          R$ {stake_media:,.2f}\n')
    f.write(f'Stake mediana:        R$ {stake_mediana:,.2f}\n\n')
    
    # 2. CONSISTENCIA
    f.write('='*100 + '\n')
    f.write('2. CONSISTENCIA DE CALCULO MANUAL\n')
    f.write('='*100 + '\n')
    df_conc['Lucro_esperado'] = np.where(df_conc['Estado'] == 'Ganha', df_conc['Valor_num'] * (df_conc['Odd_num'] - 1), -df_conc['Valor_num'])
    mask_freebet = df_conc['Freebet'].astype(str).str.lower().str.contains('sim|yes|true', na=False)
    mask_red_free = (df_conc['Estado'] == 'Perdida') & mask_freebet
    df_conc.loc[mask_red_free, 'Lucro_esperado'] = 0
    df_conc['Diferenca'] = df_conc['Lucro_num'] - df_conc['Lucro_esperado']
    df_conc['Diferenca_abs'] = df_conc['Diferenca'].abs()
    consistentes = df_conc[df_conc['Diferenca_abs'] < 0.01]
    inconsistentes = df_conc[df_conc['Diferenca_abs'] >= 0.01]
    f.write(f'Consistentes:     {len(consistentes)} ({len(consistentes)/len(df_conc)*100:.2f}%)\n')
    f.write(f'Inconsistentes:   {len(inconsistentes)} ({len(inconsistentes)/len(df_conc)*100:.2f}%)\n\n')
    if len(inconsistentes) > 0:
        f.write('Top 10 inconsistencias:\n')
        top_inc = inconsistentes.nlargest(10, 'Diferenca_abs')[['Data', 'Jogo', 'Estado', 'Odd_num', 'Valor_num', 'Lucro_num', 'Lucro_esperado', 'Diferenca']]
        for _, row in top_inc.iterrows():
            f.write(f"  {row['Data']} | {row['Jogo'][:30]:<30} | {row['Estado']:<7} | Odd:{row['Odd_num']:<5} | Val:R${row['Valor_num']:<7} | Lucro:R${row['Lucro_num']:<8} | Esp:R${row['Lucro_esperado']:<8} | Dif:R${row['Diferenca']:<8}\n")
        f.write('\n')
    
    # 3. ODDS
    f.write('='*100 + '\n')
    f.write('3. ANALISE DE FREQUENCIA DE ODDS\n')
    f.write('='*100 + '\n')
    odds = df_conc['Odd_num'].dropna()
    def is_round_odd(odd):
        if pd.isna(odd): return False
        dec = odd % 1
        return dec < 0.01 or abs(dec - 0.5) < 0.01 or abs(dec - 0.25) < 0.01 or abs(dec - 0.75) < 0.01
    round_odds = odds.apply(is_round_odd)
    f.write(f'Odds redondas:    {round_odds.sum()} ({round_odds.mean()*100:.2f}%)\n')
    f.write(f'Odds naturais:    {(~round_odds).sum()} ({(~round_odds).mean()*100:.2f}%)\n')
    f.write(f'\nTop 20 odds mais frequentes:\n{odds.value_counts().head(20)}\n')
    decimals = odds.apply(lambda x: len(str(x).split('.')[1]) if '.' in str(x) and pd.notna(x) else 0)
    f.write(f'\nCasas decimais:\n{decimals.value_counts(normalize=True).sort_index() * 100}\n')
    int_odds = odds[odds == odds.astype(int)]
    f.write(f'\nOdds inteiras: {len(int_odds)} ({len(int_odds)/len(odds)*100:.2f}%)\n\n')
    
    # 4. BENFORD
    f.write('='*100 + '\n')
    f.write('4. LEI DE NEWCOMB-BENFORD\n')
    f.write('='*100 + '\n')
    lucros_abs = df_conc['Lucro_num'].dropna().abs()
    lucros_abs = lucros_abs[lucros_abs > 0]
    def first_digit(n):
        s = str(n).replace('.', '').replace('-', '').lstrip('0')
        return int(s[0]) if s else None
    first_digits = lucros_abs.apply(first_digit).dropna().astype(int)
    observed = first_digits.value_counts().sort_index()
    benford = {d: np.log10(1 + 1/d) * 100 for d in range(1, 10)}
    f.write(f'Digito | Obs (%) | Benford (%) | Diferenca\n')
    f.write('-'*55 + '\n')
    chi2 = 0
    for d in range(1, 10):
        obs = observed.get(d, 0)
        obs_pct = obs / observed.sum() * 100 if observed.sum() > 0 else 0
        esp_pct = benford[d]
        diff = obs_pct - esp_pct
        f.write(f'  {d}    |  {obs_pct:5.2f}%  |   {esp_pct:5.2f}%    |  {diff:+5.2f}%\n')
        chi2 += ((obs - benford[d]/100 * observed.sum()) ** 2) / (benford[d]/100 * observed.sum()) if benford[d] > 0 else 0
    f.write(f'\nChi-quadrado: {chi2:.2f} (limite p=0,05: 15,51)\n\n')
    
    # 5. SEQUENCIAS
    f.write('='*100 + '\n')
    f.write('5. PADRAO DE VARIANCIA - SEQUENCIAS\n')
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
    f.write(f'Seq Red:              {len(red_seqs)}\n')
    f.write(f'Seq Green:            {len(green_seqs)}\n')
    f.write(f'Maior seq Red:        {max(red_seqs) if red_seqs else 0}\n')
    f.write(f'Maior seq Green:      {max(green_seqs) if green_seqs else 0}\n')
    f.write(f'Media seq Red:        {np.mean(red_seqs):.2f}\n')
    f.write(f'Media seq Green:      {np.mean(green_seqs):.2f}\n\n')
    f.write('--- Distribuicao sequencias RED ---\n')
    for k, v in sorted(Counter(red_seqs).items()):
        f.write(f'  {k:2d} Red(s): {v:3d} ocorrencias\n')
    f.write('\n--- Distribuicao sequencias GREEN ---\n')
    for k, v in sorted(Counter(green_seqs).items()):
        f.write(f'  {k:2d} Green(s): {v:3d} ocorrencias\n')
    p_green_teorico = 1 / odd_media if odd_media > 0 else 0.25
    p_red_teorico = 1 - p_green_teorico
    f.write(f'\nExpectativa teorica (odd {odd_media:.2f}):\n')
    f.write(f'  Prob Green: {p_green_teorico*100:.2f}% | Prob Red: {p_red_teorico*100:.2f}%\n')
    f.write(f'  Taxa observada: {taxa_acerto:.2f}%\n')
    f.write(f'\n--- Probabilidade sequencias RED ---\n')
    for n in [3, 5, 7, 10, 15]:
        prob = p_red_teorico ** n
        esp = len(red_seqs) * prob
        obs = sum(1 for s in red_seqs if s >= n)
        f.write(f'  >= {n} Reds: Obs={obs} | Esp~{esp:.1f} | P={prob*100:.4f}%\n')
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
    f.write(f'\n--- RUNS TEST ---\n')
    f.write(f'Runs observado: {runs} | Esperado: {mu_runs:.2f} | Z: {z_runs:.2f}\n')
    if abs(z_runs) < 1.96:
        f.write('RESULTADO: Padrao ALEATORIO\n')
    else:
        f.write('RESULTADO: Padrao NAO ALEATORIO\n')
    
    # 6. STAKES
    f.write('\n' + '='*100 + '\n')
    f.write('6. ANALISE DE STAKES\n')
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
    bins = [0, 10, 25, 50, 100, 200, 500, 1000, float('inf')]
    labels = ['ate 10', '10-25', '25-50', '50-100', '100-200', '200-500', '500-1000', '1000+']
    df_conc['Stake_bin'] = pd.cut(df_conc['Valor_num'], bins=bins, labels=labels)
    f.write(f'\nDistribuicao de stakes:\n')
    for idx, val in df_conc['Stake_bin'].value_counts().sort_index().items():
        f.write(f'  {idx:>8s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)\n')
    
    # 7. LUCROS
    f.write('\n' + '='*100 + '\n')
    f.write('7. ANALISE DE LUCROS E PREJUIZOS\n')
    f.write('='*100 + '\n')
    lucros = df_conc['Lucro_num']
    f.write(f'Maior lucro:     R$ {lucros.max():,.2f}\n')
    f.write(f'Maior prejuizo:  R$ {lucros.min():,.2f}\n')
    f.write(f'Media:           R$ {lucros.mean():,.2f}\n')
    f.write(f'Mediana:         R$ {lucros.median():,.2f}\n')
    f.write(f'Desvio padrao:   R$ {lucros.std():,.2f}\n')
    bins_lucro = [-float('inf'), -200, -100, -50, -25, 0, 25, 50, 100, 200, 500, float('inf')]
    labels_lucro = ['<-200', '-200 a -100', '-100 a -50', '-50 a -25', '-25 a 0', '0 a 25', '25 a 50', '50 a 100', '100 a 200', '200 a 500', '500+']
    df_conc['Lucro_bin'] = pd.cut(df_conc['Lucro_num'], bins=bins_lucro, labels=labels_lucro)
    f.write(f'\nDistribuicao de lucros:\n')
    for idx, val in df_conc['Lucro_bin'].value_counts().sort_index().items():
        f.write(f'  {idx:>12s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)\n')
    
    # 8. TOP 10s
    f.write('\n' + '='*100 + '\n')
    f.write('8. TOP 10 MAIORES LUCROS\n')
    f.write('='*100 + '\n')
    top10_l = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_l.iterrows(), 1):
        f.write(f"#{i:2d} | {row['Data']} | {row['Jogo'][:30]:<30} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>7,.2f} | Lucro R$ {row['Lucro_num']:>8,.2f}\n")
    
    f.write('\n' + '='*100 + '\n')
    f.write('9. TOP 10 MAIORES PREJUIZOS\n')
    f.write('='*100 + '\n')
    top10_p = df_conc.nsmallest(10, 'Lucro_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_p.iterrows(), 1):
        f.write(f"#{i:2d} | {row['Data']} | {row['Jogo'][:30]:<30} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>7,.2f} | Preju R$ {row['Lucro_num']:>8,.2f}\n")
    
    f.write('\n' + '='*100 + '\n')
    f.write('10. TOP 10 MAIORES STAKES\n')
    f.write('='*100 + '\n')
    top10_s = df_conc.nlargest(10, 'Valor_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_s.iterrows(), 1):
        f.write(f"#{i:2d} | {row['Data']} | {row['Jogo'][:30]:<30} | R$ {row['Valor_num']:>7,.2f} | {row['Estado']:<7} | Result R$ {row['Lucro_num']:>8,.2f}\n")
    
    # 11. POR CASA
    f.write('\n' + '='*100 + '\n')
    f.write('11. ANALISE POR CASA DE APOSTAS\n')
    f.write('='*100 + '\n')
    casa_stats = df_conc.groupby('Casa').agg(
        Apostas=('Valor_num', 'count'),
        Volume=('Valor_num', 'sum'),
        Lucro=('Lucro_num', 'sum'),
        Greens=('Estado', lambda x: (x == 'Ganha').sum()),
        Reds=('Estado', lambda x: (x == 'Perdida').sum()),
        Odd_Media=('Odd_num', 'mean')
    ).sort_values('Volume', ascending=False)
    casa_stats['ROI'] = (casa_stats['Lucro'] / casa_stats['Volume']) * 100
    casa_stats['Taxa_Acerto'] = (casa_stats['Greens'] / casa_stats['Apostas']) * 100
    f.write(f"{'Casa':<18} | {'Ap':>3} | {'Volume':>9} | {'Lucro':>9} | {'ROI':>5} | {'TxAc':>4} | {'Odd':>4}\n")
    f.write('-'*75 + '\n')
    for casa, row in casa_stats.head(20).iterrows():
        f.write(f"{casa:<18} | {row['Apostas']:>3.0f} | R$ {row['Volume']:>6,.2f} | R$ {row['Lucro']:>6,.2f} | {row['ROI']:>4.1f}% | {row['Taxa_Acerto']:>3.1f}% | {row['Odd_Media']:>4.2f}\n")
    
    # 12. POR ESPORTE
    f.write('\n' + '='*100 + '\n')
    f.write('12. ANALISE POR ESPORTE\n')
    f.write('='*100 + '\n')
    esporte_stats = df_conc.groupby('Esporte').agg(
        Apostas=('Valor_num', 'count'),
        Volume=('Valor_num', 'sum'),
        Lucro=('Lucro_num', 'sum'),
        Greens=('Estado', lambda x: (x == 'Ganha').sum()),
        Reds=('Estado', lambda x: (x == 'Perdida').sum()),
        Odd_Media=('Odd_num', 'mean')
    ).sort_values('Volume', ascending=False)
    esporte_stats['ROI'] = (esporte_stats['Lucro'] / esporte_stats['Volume']) * 100
    esporte_stats['Taxa_Acerto'] = (esporte_stats['Greens'] / esporte_stats['Apostas']) * 100
    f.write(f"{'Esporte':<15} | {'Ap':>3} | {'Volume':>9} | {'Lucro':>9} | {'ROI':>5} | {'TxAc':>4} | {'Odd':>4}\n")
    f.write('-'*75 + '\n')
    for esp, row in esporte_stats.iterrows():
        f.write(f"{esp:<15} | {row['Apostas']:>3.0f} | R$ {row['Volume']:>6,.2f} | R$ {row['Lucro']:>6,.2f} | {row['ROI']:>4.1f}% | {row['Taxa_Acerto']:>3.1f}% | {row['Odd_Media']:>4.2f}\n")
    
    # 13. POR TIPSTER
    f.write('\n' + '='*100 + '\n')
    f.write('13. ANALISE POR TIPSTER\n')
    f.write('='*100 + '\n')
    tipster_stats = df_conc.groupby('Tipster').agg(
        Apostas=('Valor_num', 'count'),
        Volume=('Valor_num', 'sum'),
        Lucro=('Lucro_num', 'sum'),
        Greens=('Estado', lambda x: (x == 'Ganha').sum()),
        Reds=('Estado', lambda x: (x == 'Perdida').sum()),
        Odd_Media=('Odd_num', 'mean')
    ).sort_values('Volume', ascending=False)
    tipster_stats['ROI'] = (tipster_stats['Lucro'] / tipster_stats['Volume']) * 100
    tipster_stats['Taxa_Acerto'] = (tipster_stats['Greens'] / tipster_stats['Apostas']) * 100
    f.write(f"{'Tipster':<18} | {'Ap':>3} | {'Volume':>9} | {'Lucro':>9} | {'ROI':>5} | {'TxAc':>4} | {'Odd':>4}\n")
    f.write('-'*75 + '\n')
    for tip, row in tipster_stats.iterrows():
        f.write(f"{tip:<18} | {row['Apostas']:>3.0f} | R$ {row['Volume']:>6,.2f} | R$ {row['Lucro']:>6,.2f} | {row['ROI']:>4.1f}% | {row['Taxa_Acerto']:>3.1f}% | {row['Odd_Media']:>4.2f}\n")
    
    # 14. TEMPORAL
    f.write('\n' + '='*100 + '\n')
    f.write('14. DISTRIBUICAO TEMPORAL\n')
    f.write('='*100 + '\n')
    df_seq['DiaSemana'] = df_seq['Data_dt'].dt.day_name()
    df_seq['Hora'] = df_seq['Data_dt'].dt.hour
    f.write('Por dia da semana:\n')
    dia_stats = df_seq.groupby('DiaSemana').agg(Apostas=('Valor_num', 'count'), Volume=('Valor_num', 'sum'), Lucro=('Lucro_num', 'sum'))
    for dia, row in dia_stats.iterrows():
        f.write(f"  {dia:<12}: {row['Apostas']:>3.0f} apostas | R$ {row['Volume']:>8,.2f} | Lucro R$ {row['Lucro']:>8,.2f}\n")
    f.write('\nPor hora:\n')
    hora_stats = df_seq.groupby('Hora').agg(Apostas=('Valor_num', 'count'), Volume=('Valor_num', 'sum'))
    for hora, row in hora_stats.iterrows():
        f.write(f"  {hora:02d}h: {row['Apostas']:>3.0f} apostas | R$ {row['Volume']:>8,.2f}\n")
    
    # 15. ODDS
    f.write('\n' + '='*100 + '\n')
    f.write('15. ANALISE DE ODDS\n')
    f.write('='*100 + '\n')
    odds = df_conc['Odd_num']
    f.write(f'Maior odd:    {odds.max():.2f}\n')
    f.write(f'Menor odd:    {odds.min():.2f}\n')
    f.write(f'Media:        {odds.mean():.2f}\n')
    f.write(f'Mediana:      {odds.median():.2f}\n')
    f.write(f'Moda:         {odds.mode().values[0]:.2f}\n')
    f.write(f'Desvio:       {odds.std():.2f}\n')
    bins_odd = [0, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 20, float('inf')]
    labels_odd = ['<1.5', '1.5-2', '2-2.5', '2.5-3', '3-4', '4-5', '5-7', '7-10', '10-20', '20+']
    df_conc['Odd_bin'] = pd.cut(df_conc['Odd_num'], bins=bins_odd, labels=labels_odd)
    odd_dist = df_conc['Odd_bin'].value_counts().sort_index()
    f.write(f'\nDistribuicao por faixa:\n')
    for idx, val in odd_dist.items():
        greens_f = len(df_conc[(df_conc['Odd_bin'] == idx) & (df_conc['Estado'] == 'Ganha')])
        tx = greens_f / val * 100 if val > 0 else 0
        f.write(f"  Odd {idx:>6s}: {val:4d} ({val/len(df_conc)*100:5.2f}%) | TxAc: {tx:5.2f}%\n")
    
    # 16. PENDENTES
    f.write('\n' + '='*100 + '\n')
    f.write('16. APOSTAS PENDENTES\n')
    f.write('='*100 + '\n')
    df_pend = df_mar[df_mar['Estado'] == 'Pendente'].copy()
    f.write(f'Total pendentes: {len(df_pend)}\n')
    if len(df_pend) > 0:
        f.write(f'Volume pendente: R$ {df_pend["Valor_num"].sum():,.2f}\n')
        f.write(f'Odd media pend:  {df_pend["Odd_num"].mean():.2f}\n')
        f.write(f'\nPor esporte:\n{df_pend["Esporte"].value_counts()}\n')
        f.write(f'\nPor casa:\n{df_pend["Casa"].value_counts()}\n')
        f.write('\n--- LISTA DE PENDENTES ---\n')
        for _, row in df_pend.iterrows():
            f.write(f"  {row['Data']} | {row['Casa']:<12} | {row['Esporte']:<10} | {row['Jogo'][:35]:<35} | {row['Aposta'][:35]:<35} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>7,.2f}\n")
    else:
        f.write('Nenhuma aposta pendente em Marco/2026.\n')
    
    # 17. SORTEIO
    f.write('\n' + '='*100 + '\n')
    f.write('17. SORTEIO DE 10 APOSTAS ALEATORIAS PARA VALIDACAO\n')
    f.write('='*100 + '\n')
    if len(df_conc) >= 10:
        amostra = df_conc.sample(n=10, random_state=None)[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num']]
        for i, (_, row) in enumerate(amostra.iterrows(), 1):
            f.write(f"#{i:2d} | {row['Data']} | {row['Casa']:<12} | {row['Esporte']:<10} | {row['Jogo'][:25]:<25} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>6,.2f} | {row['Estado']:<7} | R$ {row['Lucro_num']:>7,.2f}\n")
    else:
        f.write('Menos de 10 apostas concluidas. Nao e possivel sortear.\n')
    
    # 18. VEREDICTO
    f.write('\n' + '='*100 + '\n')
    f.write('18. VEREDICTO DA AUDITORIA\n')
    f.write('='*100 + '\n')
    
    suspeitas = []
    pct_inc = len(inconsistentes) / len(df_conc) * 100 if len(df_conc) > 0 else 0
    if pct_inc > 5:
        suspeitas.append(f"ALTA: {pct_inc:.1f}% calculos inconsistentes")
    elif pct_inc > 1:
        suspeitas.append(f"MODERADA: {pct_inc:.1f}% calculos inconsistentes")
    
    pct_round = round_odds.mean() * 100
    if pct_round > 40:
        suspeitas.append(f"ALTA: {pct_round:.1f}% odds redondas")
    elif pct_round > 25:
        suspeitas.append(f"MODERADA: {pct_round:.1f}% odds redondas")
    
    if chi2 > 15.5:
        suspeitas.append(f"ALTA: Desvio Benford (chi2={chi2:.1f})")
    elif chi2 > 10:
        suspeitas.append(f"MODERADA: Desvio Benford (chi2={chi2:.1f})")
    
    max_red = max(red_seqs) if red_seqs else 0
    if max_red < 5 and len(df_conc) > 500:
        suspeitas.append(f"ALTA: Max Red={max_red} muito curto")
    elif max_red < 7 and len(df_conc) > 500:
        suspeitas.append(f"MODERADA: Max Red={max_red}")
    
    if abs(z_runs) >= 1.96:
        suspeitas.append(f"ALERTA: Runs Test nao aleatorio (Z={z_runs:.2f})")
    
    f.write('\nPontos de atencao:\n')
    if suspeitas:
        for s in suspeitas:
            f.write(f'  * {s}\n')
    else:
        f.write('  * Nenhum ponto critico identificado\n')
    
    alta = sum(1 for s in suspeitas if s.startswith("ALTA"))
    mod = sum(1 for s in suspeitas if s.startswith("MODERADA"))
    
    f.write('\n' + '='*100 + '\n')
    if alta >= 2:
        f.write('VEREDICTO: FORTE INDICIO DE FABRICACAO/MANIPULACAO\n')
        f.write('A matematica nao fecha de forma organica.\n')
    elif alta == 1 or mod >= 2:
        f.write('VEREDICTO: SUSPEITA MODERADA DE FABRICACAO\n')
        f.write('Inconsistencias significativas merecem investigacao.\n')
    else:
        f.write('VEREDICTO: DADOS APARENTEMENTE ORGANICOS\n')
        f.write('Padroes consistentes com registros reais de apostas.\n')
    f.write('='*100 + '\n')

print('Arquivo relatorio_auditoria_marco2026.txt gerado com sucesso.')
