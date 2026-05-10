import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

print("="*100)
print("RELATORIO COMPLETO - ANALISE DE DESEMPENHO DO USUARIO")
print("Benchmark: PeixeEsperto vs Casebre | Dados do Usuario")
print("="*100)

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

# Dados dos tipsters (já analisados anteriormente)
# Vou criar um resumo dos dados dos tipsters
peixe_stats = {
    'Meses': ['Fev', 'Mar', 'Abr'],
    'Apostas': [36, 57, 28],
    'Volume': [2981.95, 3877.00, 1405.00],
    'Lucro': [456.78, 183.03, 437.44],
    'ROI': [15.3, 4.7, 31.1],
    'Taxa_Acerto': [33.3, 35.1, 35.7],
    'Odd_Media': [3.40, 3.58, 3.57]
}

print("\n" + "="*100)
print("1. RESUMO GERAL DO USUARIO")
print("="*100)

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

print(f"Total apostas (concluidas):  {total_apostas}")
print(f"Volume total:                R$ {total_valor:,.2f}")
print(f"Lucro/Prejuizo:              R$ {total_lucro:,.2f}")
print(f"ROI:                         {roi:.2f}%")
print(f"Taxa de acerto:              {taxa_acerto:.2f}% ({greens}G / {reds}R)")
print(f"Odd media:                   {odd_media:.2f}")
print(f"Stake media:                 R$ {stake_media:,.2f}")

# Distribuicao por mes
print("\n--- Distribuicao por mes ---")
for mes in sorted(df_user['AnoMes'].dropna().unique()):
    df_m = df_user[df_user['AnoMes'] == mes]
    df_m_c = df_m[df_m['Estado'].isin(['Ganha', 'Perdida'])]
    if len(df_m_c) > 0:
        luc = df_m_c['Lucro_num'].sum()
        vol = df_m_c['Valor_num'].sum()
        roi_m = luc / vol * 100 if vol > 0 else 0
        tx = len(df_m_c[df_m_c['Estado']=='Ganha']) / len(df_m_c) * 100
        print(f"  {mes}: {len(df_m_c)} apostas | R$ {vol:,.2f} | Lucro R$ {luc:,.2f} | ROI {roi_m:.2f}% | TxAc {tx:.1f}%")

# =============================================================================
# 2. COMPARATIVO POR TIPSTER (DADOS DO USUARIO)
# =============================================================================
print("\n" + "="*100)
print("2. DESEMPENHO POR TIPSTER (NA SUA PLANILHA)")
print("="*100)

tipsters = ['PeixeEsperto', 'Casebre']
for tip in tipsters:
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
    
    print(f"\n{tip}:")
    print(f"  Apostas:      {len(df_t_c)} ({g}G / {r}R)")
    print(f"  Volume:       R$ {vol:,.2f}")
    print(f"  Lucro:        R$ {luc:,.2f}")
    print(f"  ROI:          {roi_t:.2f}%")
    print(f"  Taxa acerto:  {tx:.2f}%")
    print(f"  Odd media:    {odd_m:.2f}")
    print(f"  Stake media:  R$ {stake_m:,.2f}")

# =============================================================================
# 3. BENCHMARK vs DADOS REAIS DOS TIPSTERS
# =============================================================================
print("\n" + "="*100)
print("3. BENCHMARK: SEU DESEMPENHO vs DESEMPENHO REAL DOS TIPSTERS")
print("="*100)

# Dados reais dos tipsters (médias dos meses analisados)
peixe_real = {
    'Apostas': sum(peixe_stats['Apostas']),
    'Volume': sum(peixe_stats['Volume']),
    'Lucro': sum(peixe_stats['Lucro']),
    'ROI': sum(peixe_stats['Lucro']) / sum(peixe_stats['Volume']) * 100,
    'Taxa_Acerto': np.average(peixe_stats['Taxa_Acerto'], weights=peixe_stats['Apostas']),
    'Odd_Media': np.average(peixe_stats['Odd_Media'], weights=peixe_stats['Apostas'])
}

# Seu desempenho seguindo PeixeEsperto
df_peixe = df_user[df_user['Tipster']=='PeixeEsperto']
df_peixe_c = df_peixe[df_peixe['Estado'].isin(['Ganha', 'Perdida'])]
peixe_user = {
    'Apostas': len(df_peixe_c),
    'Volume': df_peixe_c['Valor_num'].sum(),
    'Lucro': df_peixe_c['Lucro_num'].sum(),
    'ROI': df_peixe_c['Lucro_num'].sum() / df_peixe_c['Valor_num'].sum() * 100,
    'Taxa_Acerto': len(df_peixe_c[df_peixe_c['Estado']=='Ganha']) / len(df_peixe_c) * 100,
    'Odd_Media': df_peixe_c['Odd_num'].mean()
}

print("\n--- PEIXEESPERTO ---")
print(f"{'Metrica':<15} | {'Tipster Real':<15} | {'Sua Copia':<15} | {'Diferenca':<15}")
print("-"*65)
for k in ['ROI', 'Taxa_Acerto', 'Odd_Media']:
    v1 = peixe_real[k]
    v2 = peixe_user[k] if k in peixe_user else 0
    dif = v2 - v1
    print(f"{k:<15} | {v1:>14.2f}% | {v2:>14.2f}% | {dif:>+14.2f}%")

# =============================================================================
# 4. SEQUENCIAS
# =============================================================================
print("\n" + "="*100)
print("4. ANALISE DE SEQUENCIAS")
print("="*100)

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

print(f"Total sequencias:     {len(seqs)}")
print(f"Maior seq Perdida:    {max(red_seqs) if red_seqs else 0}")
print(f"Maior seq Ganha:      {max(green_seqs) if green_seqs else 0}")
print(f"Media seq Perdida:    {np.mean(red_seqs):.2f}")
print(f"Media seq Ganha:      {np.mean(green_seqs):.2f}")

# Runs Test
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
print(f"\nRuns Test: Z = {z_runs:.2f}")
print("Aleatorio" if abs(z_runs) < 1.96 else "NAO aleatorio")

# =============================================================================
# 5. STAKES E GESTAO DE BANCA
# =============================================================================
print("\n" + "="*100)
print("5. STAKES E GESTAO DE BANCA")
print("="*100)

stakes = df_conc['Valor_num']
print(f"Maior stake:    R$ {stakes.max():,.2f}")
print(f"Menor stake:    R$ {stakes.min():,.2f}")
print(f"Media:          R$ {stakes.mean():,.2f}")
print(f"Mediana:        R$ {stakes.median():,.2f}")
print(f"Desvio padrao:  R$ {stakes.std():,.2f}")
print(f"P25:            R$ {stakes.quantile(0.25):,.2f}")
print(f"P75:            R$ {stakes.quantile(0.75):,.2f}")
print(f"P90:            R$ {stakes.quantile(0.90):,.2f}")
print(f"P95:            R$ {stakes.quantile(0.95):,.2f}")

bins = [0, 10, 25, 50, 100, 200, 500, float('inf')]
labels = ['ate 10', '10-25', '25-50', '50-100', '100-200', '200-500', '500+']
df_conc['Stake_bin'] = pd.cut(df_conc['Valor_num'], bins=bins, labels=labels)
print(f"\nDistribuicao de stakes:")
for idx, val in df_conc['Stake_bin'].value_counts().sort_index().items():
    print(f"  {idx:>8s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)")

# Stake como % da banca (assumindo banca de R$ 1000 para calculo de referencia)
print(f"\nStake como % da banca (referencia banca R$ 1.000):")
print(f"  Media: {stakes.mean()/1000*100:.2f}%")
print(f"  Max:   {stakes.max()/1000*100:.2f}%")
print(f"  P95:   {stakes.quantile(0.95)/1000*100:.2f}%")

# =============================================================================
# 6. ODDS
# =============================================================================
print("\n" + "="*100)
print("6. ANALISE DE ODDS")
print("="*100)

odds = df_conc['Odd_num']
print(f"Maior odd:    {odds.max():.2f}")
print(f"Menor odd:    {odds.min():.2f}")
print(f"Media:        {odds.mean():.2f}")
print(f"Mediana:      {odds.median():.2f}")
print(f"Moda:         {odds.mode().values[0]:.2f}")
print(f"Desvio:       {odds.std():.2f}")

bins_odd = [0, 1.5, 2, 2.5, 3, 4, 5, 7, 10, float('inf')]
labels_odd = ['<1.5', '1.5-2', '2-2.5', '2.5-3', '3-4', '4-5', '5-7', '7-10', '10+']
df_conc['Odd_bin'] = pd.cut(df_conc['Odd_num'], bins=bins_odd, labels=labels_odd)
print(f"\nDistribuicao por faixa:")
for idx, val in df_conc['Odd_bin'].value_counts().sort_index().items():
    greens_f = len(df_conc[(df_conc['Odd_bin'] == idx) & (df_conc['Estado'] == 'Ganha')])
    tx = greens_f / val * 100 if val > 0 else 0
    print(f"  Odd {idx:>6s}: {val:4d} ({val/len(df_conc)*100:5.2f}%) | TxAc: {tx:5.2f}%")

# =============================================================================
# 7. LUCROS
# =============================================================================
print("\n" + "="*100)
print("7. ANALISE DE LUCROS E PREJUIZOS")
print("="*100)

lucros = df_conc['Lucro_num']
print(f"Maior lucro:     R$ {lucros.max():,.2f}")
print(f"Maior prejuizo:  R$ {lucros.min():,.2f}")
print(f"Media:           R$ {lucros.mean():,.2f}")
print(f"Mediana:         R$ {lucros.median():,.2f}")
print(f"Desvio padrao:   R$ {lucros.std():,.2f}")

bins_lucro = [-float('inf'), -100, -50, -25, 0, 25, 50, 100, 200, float('inf')]
labels_lucro = ['<-100', '-100 a -50', '-50 a -25', '-25 a 0', '0 a 25', '25 a 50', '50 a 100', '100 a 200', '200+']
df_conc['Lucro_bin'] = pd.cut(df_conc['Lucro_num'], bins=bins_lucro, labels=labels_lucro)
print(f"\nDistribuicao de lucros:")
for idx, val in df_conc['Lucro_bin'].value_counts().sort_index().items():
    print(f"  {idx:>12s}: {val:4d} ({val/len(df_conc)*100:5.2f}%)")

# =============================================================================
# 8. TOP PERFORMANCES
# =============================================================================
print("\n" + "="*100)
print("8. TOP 10 MAIORES LUCROS")
print("="*100)
tit_col = df_conc.columns[3]
top10_l = df_conc.nlargest(10, 'Lucro_num')[['Data', 'Tipster', 'Esporte', tit_col, 'Odd_num', 'Valor_num', 'Lucro_num']]
for i, (_, row) in enumerate(top10_l.iterrows(), 1):
    print(f"#{i:2d} | {row['Data']} | {row['Tipster']:<12} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>6,.2f} | Lucro R$ {row['Lucro_num']:>8,.2f}")

print("\n" + "="*100)
print("9. TOP 10 MAIORES PREJUIZOS")
print("="*100)
top10_p = df_conc.nsmallest(10, 'Lucro_num')[['Data', 'Tipster', 'Esporte', tit_col, 'Odd_num', 'Valor_num', 'Lucro_num']]
for i, (_, row) in enumerate(top10_p.iterrows(), 1):
    print(f"#{i:2d} | {row['Data']} | {row['Tipster']:<12} | Odd {row['Odd_num']:<5} | R$ {row['Valor_num']:>6,.2f} | Preju R$ {row['Lucro_num']:>8,.2f}")

# =============================================================================
# 9. CASAS DE APOSTAS
# =============================================================================
print("\n" + "="*100)
print("10. DESEMPENHO POR CASA")
print("="*100)

casa_stats = df_conc.groupby('Casa de apostas').agg(
    Apostas=('Valor_num', 'count'),
    Volume=('Valor_num', 'sum'),
    Lucro=('Lucro_num', 'sum'),
    Greens=('Estado', lambda x: (x == 'Ganha').sum()),
    Reds=('Estado', lambda x: (x == 'Perdida').sum()),
    Odd_Media=('Odd_num', 'mean')
).sort_values('Volume', ascending=False)
casa_stats['ROI'] = (casa_stats['Lucro'] / casa_stats['Volume']) * 100
casa_stats['Taxa_Acerto'] = (casa_stats['Greens'] / casa_stats['Apostas']) * 100

print(f"{'Casa':<18} | {'Ap':>3} | {'Volume':>9} | {'Lucro':>9} | {'ROI':>5} | {'TxAc':>4} | {'Odd':>4}")
print("-"*75)
for casa, row in casa_stats.iterrows():
    print(f"{casa:<18} | {row['Apostas']:>3.0f} | R$ {row['Volume']:>6,.2f} | R$ {row['Lucro']:>6,.2f} | {row['ROI']:>4.1f}% | {row['Taxa_Acerto']:>3.1f}% | {row['Odd_Media']:>4.2f}")

# =============================================================================
# 10. ESPORTES
# =============================================================================
print("\n" + "="*100)
print("11. DESEMPENHO POR ESPORTE")
print("="*100)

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

print(f"{'Esporte':<15} | {'Ap':>3} | {'Volume':>9} | {'Lucro':>9} | {'ROI':>5} | {'TxAc':>4} | {'Odd':>4}")
print("-"*75)
for esp, row in esporte_stats.iterrows():
    print(f"{esp:<15} | {row['Apostas']:>3.0f} | R$ {row['Volume']:>6,.2f} | R$ {row['Lucro']:>6,.2f} | {row['ROI']:>4.1f}% | {row['Taxa_Acerto']:>3.1f}% | {row['Odd_Media']:>4.2f}")

# =============================================================================
# 11. INSIGHTS E RECOMENDACOES
# =============================================================================
print("\n" + "="*100)
print("12. INSIGHTS E RECOMENDACOES PARA OTIMIZACAO")
print("="*100)

# Identificar problemas
print("\n--- Pontos Fortes ---")
if roi > 0:
    print(f"✅ ROI positivo: {roi:.2f}% (voce esta lucrando)")
if taxa_acerto > 30:
    print(f"✅ Taxa de acerto solida: {taxa_acerto:.1f}%")
if stakes.std()/stakes.mean() < 1:
    print("✅ Stakes relativamente uniformes (boa gestao)")

print("\n--- Pontos de Atencao ---")
if roi < 8:
    print(f"⚠️  ROI abaixo da meta de 8-12%: {roi:.2f}%")
if stake_media < 40:
    print(f"⚠️  Stake media baixa: R$ {stake_media:.2f} (pode limitar crescimento)")
if stake_media > 100:
    print(f"⚠️  Stake media alta: R$ {stake_media:.2f} (risco de drawdown)")
if max(red_seqs) > 10:
    print(f"⚠️  Maior sequencia de reds: {max(red_seqs)} (prepare-se psicologicamente)")

# Comparar com tipsters
print("\n--- Gaps vs Tipsters ---")
if peixe_user['ROI'] < peixe_real['ROI']:
    print(f"⚠️  Seu ROI seguindo Peixe ({peixe_user['ROI']:.1f}%) esta ABAIXO do ROI real dele ({peixe_real['ROI']:.1f}%)")
    print("   Possiveis causas: stakes diferentes, limites de casas, ou apostas em momentos diferentes")
if peixe_user['Taxa_Acerto'] < peixe_real['Taxa_Acerto']:
    print(f"⚠️  Sua taxa de acerto ({peixe_user['Taxa_Acerto']:.1f}%) < taxa do Peixe ({peixe_real['Taxa_Acerto']:.1f}%)")

print("\n--- Recomendacoes ---")
print("1. Aumente stakes gradativamente se a banca permite")
print("2. Foque no tipster com melhor ROI (verificar quem esta performando)")
print("3. Diversifique casas de apostas para evitar limitacoes")
print("4. Registre closing odds para medir edge real")
print("5. Mantenha disciplina em sequencias de reds")

print("\n" + "="*100)
print("FIM DO RELATORIO")
print("="*100)
