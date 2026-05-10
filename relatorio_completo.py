import pandas as pd
import numpy as np
from collections import Counter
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
df_abr['Stake_num'] = df_abr['Stake'].apply(to_float)

df_conc = df_abr[df_abr['Estado'].isin(['Ganha', 'Perdida'])].copy()
df_conc = df_conc.sort_values('Data_dt').reset_index(drop=True)

with open('relatorio_completo_abril2026.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('RELATORIO COMPLETO DE APOSTAS - ABRIL/2026\n')
    f.write('='*100 + '\n\n')

    # 1. RESUMO GERAL
    f.write('1. RESUMO GERAL\n')
    f.write('-'*100 + '\n')
    total_apostas = len(df_conc)
    total_valor = df_conc['Valor_num'].sum()
    total_lucro = df_conc['Lucro_num'].sum()
    greens = len(df_conc[df_conc['Estado'] == 'Ganha'])
    reds = len(df_conc[df_conc['Estado'] == 'Perdida'])
    taxa_acerto = greens / total_apostas * 100
    roi = total_lucro / total_valor * 100
    odd_media = df_conc['Odd_num'].mean()
    odd_mediana = df_conc['Odd_num'].median()
    stake_media = df_conc['Valor_num'].mean()
    stake_mediana = df_conc['Valor_num'].median()
    lucro_medio = df_conc['Lucro_num'].mean()

    f.write(f'Total de apostas concluidas:     {total_apostas}\n')
    f.write(f'Volume total apostado:           R$ {total_valor:,.2f}\n')
    f.write(f'Lucro/Prejuizo liquido:          R$ {total_lucro:,.2f}\n')
    f.write(f'ROI:                             {roi:.2f}%\n')
    f.write(f'Taxa de acerto:                  {taxa_acerto:.2f}% ({greens} Greens / {reds} Reds)\n')
    f.write(f'Odd media:                       {odd_media:.2f}\n')
    f.write(f'Odd mediana:                     {odd_mediana:.2f}\n')
    f.write(f'Stake media:                     R$ {stake_media:,.2f}\n')
    f.write(f'Stake mediana:                   R$ {stake_mediana:,.2f}\n')
    f.write(f'Lucro medio por aposta:          R$ {lucro_medio:,.2f}\n')
    f.write('\n')

    # 2. SEQUENCIAS
    f.write('2. ANALISE DE SEQUENCIAS (GREEN STREAKS E RED STREAKS)\n')
    f.write('-'*100 + '\n')
    
    estados = df_conc['Estado'].tolist()
    seqs = []
    current = estados[0]
    count = 0
    for s in estados:
        if s == current:
            count += 1
        else:
            seqs.append((current, count))
            current = s
            count = 1
    seqs.append((current, count))
    
    red_seqs = [l for s, l in seqs if s == 'Perdida']
    green_seqs = [l for s, l in seqs if s == 'Ganha']
    
    f.write(f'Total de sequencias no mes:      {len(seqs)}\n')
    f.write(f'Sequencias de Perdida (Red):     {len(red_seqs)}\n')
    f.write(f'Sequencias de Ganha (Green):     {len(green_seqs)}\n')
    f.write(f'Maior sequencia de Reds:         {max(red_seqs)}\n')
    f.write(f'Maior sequencia de Greens:       {max(green_seqs)}\n')
    f.write(f'Media de tamanho sequencia Red:  {np.mean(red_seqs):.2f}\n')
    f.write(f'Media de tamanho sequencia Green:{np.mean(green_seqs):.2f}\n')
    f.write('\n')
    
    f.write('--- DISTRIBUICAO DE SEQUENCIAS DE RED ---\n')
    red_counter = Counter(red_seqs)
    for k in sorted(red_counter.keys()):
        f.write(f'  {k:2d} Red(s) seguido(s): {red_counter[k]:3d} ocorrencia(s)\n')
    f.write('\n')
    
    f.write('--- DISTRIBUICAO DE SEQUENCIAS DE GREEN ---\n')
    green_counter = Counter(green_seqs)
    for k in sorted(green_counter.keys()):
        f.write(f'  {k:2d} Green(s) seguido(s): {green_counter[k]:3d} ocorrencia(s)\n')
    f.write('\n')

    # 3. ANALISE DE STAKES/VALORES
    f.write('3. ANALISE DE STAKES (VALORES APOSTADOS)\n')
    f.write('-'*100 + '\n')
    stakes = df_conc['Valor_num']
    f.write(f'Maior stake:                     R$ {stakes.max():,.2f}\n')
    f.write(f'Menor stake:                     R$ {stakes.min():,.2f}\n')
    f.write(f'Stake media:                     R$ {stakes.mean():,.2f}\n')
    f.write(f'Stake mediana:                   R$ {stakes.median():,.2f}\n')
    f.write(f'Desvio padrao:                   R$ {stakes.std():,.2f}\n')
    f.write(f'Percentil 25:                    R$ {stakes.quantile(0.25):,.2f}\n')
    f.write(f'Percentil 75:                    R$ {stakes.quantile(0.75):,.2f}\n')
    f.write(f'Percentil 90:                    R$ {stakes.quantile(0.90):,.2f}\n')
    f.write(f'Percentil 95:                    R$ {stakes.quantile(0.95):,.2f}\n')
    f.write('\n')
    
    f.write('--- Distribuicao de stakes ---\n')
    bins = [0, 10, 25, 50, 100, 200, 500, 1000, float('inf')]
    labels = ['ate 10', '10-25', '25-50', '50-100', '100-200', '200-500', '500-1000', '1000+']
    df_conc['Stake_bin'] = pd.cut(df_conc['Valor_num'], bins=bins, labels=labels)
    stake_dist = df_conc['Stake_bin'].value_counts().sort_index()
    for idx, val in stake_dist.items():
        pct = val / len(df_conc) * 100
        f.write(f'  R$ {idx:>8s}: {val:4d} apostas ({pct:5.2f}%)\n')
    f.write('\n')

    # 4. ANALISE DE LUCROS
    f.write('4. ANALISE DE LUCROS E PREJUIZOS\n')
    f.write('-'*100 + '\n')
    lucros = df_conc['Lucro_num']
    f.write(f'Maior lucro:                     R$ {lucros.max():,.2f}\n')
    f.write(f'Maior prejuizo:                  R$ {lucros.min():,.2f}\n')
    f.write(f'Lucro medio:                     R$ {lucros.mean():,.2f}\n')
    f.write(f'Lucro mediano:                   R$ {lucros.median():,.2f}\n')
    f.write(f'Desvio padrao:                   R$ {lucros.std():,.2f}\n')
    f.write('\n')
    
    f.write('--- Distribuicao de lucros/prejuizos ---\n')
    bins_lucro = [-float('inf'), -200, -100, -50, -25, 0, 25, 50, 100, 200, 500, float('inf')]
    labels_lucro = ['<-200', '-200 a -100', '-100 a -50', '-50 a -25', '-25 a 0', '0 a 25', '25 a 50', '50 a 100', '100 a 200', '200 a 500', '500+']
    df_conc['Lucro_bin'] = pd.cut(df_conc['Lucro_num'], bins=bins_lucro, labels=labels_lucro)
    lucro_dist = df_conc['Lucro_bin'].value_counts().sort_index()
    for idx, val in lucro_dist.items():
        pct = val / len(df_conc) * 100
        f.write(f'  R$ {idx:>12s}: {val:4d} apostas ({pct:5.2f}%)\n')
    f.write('\n')

    # 5. TOP 10 MAIORES LUCROS
    f.write('5. TOP 10 MAIORES LUCROS\n')
    f.write('-'*100 + '\n')
    top10_lucros = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_lucros.iterrows(), 1):
        f.write(f'#{i:2d} | {row["Data"]} | {row["Jogo"][:35]:<35} | Odd {row["Odd_num"]:<5} | R$ {row["Valor_num"]:>7,.2f} | Lucro: R$ {row["Lucro_num"]:>8,.2f}\n')
    f.write('\n')

    # 6. TOP 10 MAIORES PREJUIZOS
    f.write('6. TOP 10 MAIORES PREJUIZOS\n')
    f.write('-'*100 + '\n')
    top10_preju = df_conc.nsmallest(10, 'Lucro_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_preju.iterrows(), 1):
        f.write(f'#{i:2d} | {row["Data"]} | {row["Jogo"][:35]:<35} | Odd {row["Odd_num"]:<5} | R$ {row["Valor_num"]:>7,.2f} | Preju: R$ {row["Lucro_num"]:>8,.2f}\n')
    f.write('\n')

    # 7. TOP 10 MAIORES STAKES
    f.write('7. TOP 10 MAIORES STAKES\n')
    f.write('-'*100 + '\n')
    top10_stakes = df_conc.nlargest(10, 'Valor_num')[['Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd_num', 'Valor_num', 'Estado', 'Lucro_num']]
    for i, (_, row) in enumerate(top10_stakes.iterrows(), 1):
        f.write(f'#{i:2d} | {row["Data"]} | {row["Jogo"][:35]:<35} | R$ {row["Valor_num"]:>7,.2f} | {row["Estado"]:<7} | Result: R$ {row["Lucro_num"]:>8,.2f}\n')
    f.write('\n')

    # 8. ANALISE POR CASA DE APOSTAS
    f.write('8. ANALISE POR CASA DE APOSTAS\n')
    f.write('-'*100 + '\n')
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
    
    f.write(f'{"Casa":<20} | {"Ap":>4} | {"Volume":>10} | {"Lucro":>10} | {"ROI":>6} | {"TxAc":>5} | {"Odd":>4}\n')
    f.write('-'*80 + '\n')
    for casa, row in casa_stats.iterrows():
        f.write(f'{casa:<20} | {row["Apostas"]:>4.0f} | R$ {row["Volume"]:>7,.2f} | R$ {row["Lucro"]:>7,.2f} | {row["ROI"]:>5.1f}% | {row["Taxa_Acerto"]:>4.1f}% | {row["Odd_Media"]:>4.2f}\n')
    f.write('\n')

    # 9. ANALISE POR ESPORTE
    f.write('9. ANALISE POR ESPORTE\n')
    f.write('-'*100 + '\n')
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
    
    f.write(f'{"Esporte":<15} | {"Ap":>4} | {"Volume":>10} | {"Lucro":>10} | {"ROI":>6} | {"TxAc":>5} | {"Odd":>4}\n')
    f.write('-'*80 + '\n')
    for esp, row in esporte_stats.iterrows():
        f.write(f'{esp:<15} | {row["Apostas"]:>4.0f} | R$ {row["Volume"]:>7,.2f} | R$ {row["Lucro"]:>7,.2f} | {row["ROI"]:>5.1f}% | {row["Taxa_Acerto"]:>4.1f}% | {row["Odd_Media"]:>4.2f}\n')
    f.write('\n')

    # 10. ANALISE POR TIPSTER
    f.write('10. ANALISE POR TIPSTER\n')
    f.write('-'*100 + '\n')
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
    
    f.write(f'{"Tipster":<20} | {"Ap":>4} | {"Volume":>10} | {"Lucro":>10} | {"ROI":>6} | {"TxAc":>5} | {"Odd":>4}\n')
    f.write('-'*80 + '\n')
    for tip, row in tipster_stats.iterrows():
        f.write(f'{tip:<20} | {row["Apostas"]:>4.0f} | R$ {row["Volume"]:>7,.2f} | R$ {row["Lucro"]:>7,.2f} | {row["ROI"]:>5.1f}% | {row["Taxa_Acerto"]:>4.1f}% | {row["Odd_Media"]:>4.2f}\n')
    f.write('\n')

    # 11. DISTRIBUICAO TEMPORAL
    f.write('11. DISTRIBUICAO TEMPORAL\n')
    f.write('-'*100 + '\n')
    df_conc['DiaSemana'] = df_conc['Data_dt'].dt.day_name()
    df_conc['Hora'] = df_conc['Data_dt'].dt.hour
    
    f.write('--- Por dia da semana ---\n')
    dia_stats = df_conc.groupby('DiaSemana').agg(Apostas=('Valor_num', 'count'), Volume=('Valor_num', 'sum'), Lucro=('Lucro_num', 'sum'))
    for dia, row in dia_stats.iterrows():
        f.write(f'  {dia:<12}: {row["Apostas"]:>4.0f} apostas | R$ {row["Volume"]:>8,.2f} | Lucro: R$ {row["Lucro"]:>8,.2f}\n')
    f.write('\n')
    
    f.write('--- Por hora do dia ---\n')
    hora_stats = df_conc.groupby('Hora').agg(Apostas=('Valor_num', 'count'), Volume=('Valor_num', 'sum'))
    for hora, row in hora_stats.iterrows():
        f.write(f'  {hora:02d}h: {row["Apostas"]:>3.0f} apostas | R$ {row["Volume"]:>8,.2f}\n')
    f.write('\n')

    # 12. ANALISE DE ODDS
    f.write('12. ANALISE DE ODDS\n')
    f.write('-'*100 + '\n')
    odds = df_conc['Odd_num']
    f.write(f'Maior odd:                       {odds.max():.2f}\n')
    f.write(f'Menor odd:                       {odds.min():.2f}\n')
    f.write(f'Odd media:                       {odds.mean():.2f}\n')
    f.write(f'Odd mediana:                     {odds.median():.2f}\n')
    f.write(f'Odd moda:                        {odds.mode().values[0]:.2f}\n')
    f.write(f'Desvio padrao:                   {odds.std():.2f}\n')
    f.write('\n')
    
    f.write('--- Distribuicao por faixa de odd ---\n')
    bins_odd = [0, 1.5, 2, 2.5, 3, 4, 5, 7, 10, 20, float('inf')]
    labels_odd = ['<1.5', '1.5-2', '2-2.5', '2.5-3', '3-4', '4-5', '5-7', '7-10', '10-20', '20+']
    df_conc['Odd_bin'] = pd.cut(df_conc['Odd_num'], bins=bins_odd, labels=labels_odd)
    odd_dist = df_conc['Odd_bin'].value_counts().sort_index()
    for idx, val in odd_dist.items():
        pct = val / len(df_conc) * 100
        greens_na_faixa = len(df_conc[(df_conc['Odd_bin'] == idx) & (df_conc['Estado'] == 'Ganha')])
        tx_acerto = greens_na_faixa / val * 100 if val > 0 else 0
        f.write(f'  Odd {idx:>6s}: {val:4d} apostas ({pct:5.2f}%) | Tx Acerto: {tx_acerto:5.2f}%\n')
    f.write('\n')

    f.write('='*100 + '\n')
    f.write('FIM DO RELATORIO\n')
    f.write('='*100 + '\n')

print('Arquivo relatorio_completo_abril2026.txt gerado com sucesso.')
