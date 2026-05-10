import pandas as pd
import numpy as np
from collections import Counter
import re
import warnings
warnings.filterwarnings('ignore')

# ===================== DADOS DO PEIXE REAL =====================
peixe_esportes = {
    'Futebol': {'apostas': 11089, 'roi': 9.17, 'txac': 34.58},
    'Ténis': {'apostas': 992, 'roi': 6.57, 'txac': 38.57},
    'Beisebol': {'apostas': 230, 'roi': 22.04, 'txac': 31.0},
    'MMA': {'apostas': 170, 'roi': 14.38, 'txac': 36.9},
    'Basquete': {'apostas': 2383, 'roi': 0.98, 'txac': 33.91},
    'Hóquei No Gelo': {'apostas': 376, 'roi': -3.46, 'txac': 23.66},
}
peixe_casas = {
    'Superbet': {'roi': 8.88}, 'Betano': {'roi': 9.71}, 'Sportingbet': {'roi': 11.65},
    'Bet365': {'roi': 22.37}, 'Esportiva': {'roi': 8.89}, 'Betnacional': {'roi': 8.74},
    'Novibet': {'roi': 2.06}, 'Esportes Da Sorte': {'roi': 0.61},
}

# ===================== CARREGAR DADOS =====================
df1 = pd.read_csv('bankroll1.csv', sep=';', encoding='latin1', low_memory=False)
df2 = pd.read_csv('bankroll2.csv', sep=';', encoding='latin1', low_memory=False)
df = pd.concat([df1, df2], ignore_index=True)

df['Date_dt'] = pd.to_datetime(df['Date'], format='%Y-%m-%d %H:%M', errors='coerce')
df['Dia'] = df['Date_dt'].dt.date
df['Hora'] = df['Date_dt'].dt.hour
df['DiaSemana'] = df['Date_dt'].dt.day_name()
df['AnoMes'] = df['Date_dt'].dt.to_period('M')
df['Semana'] = df['Date_dt'].dt.isocalendar().week

# Tipster: nan = PeixeEsperto
df['Tipster_fix'] = df['Tipster'].fillna('PeixeEsperto')
# Tp Especiais -> PeixeEsperto (provavelmente)
df['Tipster_fix'] = df['Tipster_fix'].replace('Tp Especiais', 'PeixeEsperto')

# Calcular Lucro
def calc_lucro(row):
    if row['State'] == 'W':
        return row['Stake'] * (row['Odds'] - 1)
    elif row['State'] == 'L':
        return -row['Stake']
    elif row['State'] == 'R':
        return 0.0
    elif row['State'] == 'CASH':
        return 0.0
    else:
        return 0.0

df['Lucro'] = df.apply(calc_lucro, axis=1)
df['ROI_aposta'] = df['Lucro'] / df['Stake'] * 100

# Estados concluidos
df_conc = df[df['State'].isin(['W', 'L', 'R', 'CASH'])].copy()
df_conc = df_conc.sort_values('Date_dt').reset_index(drop=True)
df_dec = df[df['State'].isin(['W', 'L'])].copy()  # só decisivas (sem R/CASH)
df_dec = df_dec.sort_values('Date_dt').reset_index(drop=True)

# Extrair campeonato da Label
def extrair_campeonato(label):
    if pd.isna(label):
        return 'Desconhecido'
    label = str(label)
    # Padrões comuns: "Time x Time", "Time @ Time", "Time - Time"
    match = re.search(r'^([\w\s\.]+)(?:\s+x\s+|\s+@\s+|\s+-\s+)([\w\s\.]+)', label)
    if match:
        return match.group(0).strip()
    # Se não encontrar, tentar pegar primeiro time
    match2 = re.search(r'^([\w\s\.]+?)(?:\s+:)', label)
    if match2:
        return match2.group(1).strip()
    return label[:30]

df_conc['Campeonato'] = df_conc['Label'].apply(extrair_campeonato)
df_dec['Campeonato'] = df_dec['Label'].apply(extrair_campeonato)

# Stats helpers
def stats_basic(df_sub):
    ap = len(df_sub)
    vol = df_sub['Stake'].sum()
    luc = df_sub['Lucro'].sum()
    roi = luc / vol * 100 if vol > 0 else 0
    greens = len(df_sub[df_sub['State'] == 'W'])
    reds = len(df_sub[df_sub['State'] == 'L'])
    tx = greens / (greens + reds) * 100 if (greens + reds) > 0 else 0
    odd_m = df_sub['Odds'].mean()
    stake_m = df_sub['Stake'].mean()
    return {'ap': ap, 'vol': vol, 'luc': luc, 'roi': roi, 'greens': greens, 'reds': reds, 'tx': tx, 'odd': odd_m, 'stake': stake_m}

with open('relatorio_bankroll_completo.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('RELATORIO COMPLETO - BANKROLL MATHEUS (bankroll1 + bankroll2)\n')
    f.write('='*100 + '\n')
    
    # ===================== 1. RESUMO GERAL =====================
    f.write('\n1. RESUMO GERAL\n')
    f.write('='*100 + '\n')
    s = stats_basic(df_conc)
    sd = stats_basic(df_dec)
    f.write(f'Total apostas:           {len(df)}\n')
    f.write(f'Concluidas:              {s["ap"]}\n')
    f.write(f'  - Ganhas (W):          {s["greens"]}\n')
    f.write(f'  - Perdidas (L):        {s["reds"]}\n')
    f.write(f'  - Reembolsadas (R):    {len(df_conc[df_conc["State"]=="R"])}\n')
    f.write(f'  - Cashout (CASH):      {len(df_conc[df_conc["State"]=="CASH"])}\n')
    f.write(f'Pendentes (P):           {len(df[df["State"]=="P"])}\n')
    f.write(f'Volume total:            R$ {s["vol"]:,.2f}\n')
    f.write(f'Lucro total (incl R/C):  R$ {s["luc"]:,.2f}\n')
    f.write(f'ROI (incl R/C):          {s["roi"]:.2f}%\n')
    f.write(f'Lucro (so W/L):          R$ {sd["luc"]:,.2f}\n')
    f.write(f'ROI (so W/L):            {sd["roi"]:.2f}%\n')
    f.write(f'Taxa acerto (W/L):       {sd["tx"]:.2f}%\n')
    f.write(f'Odd media:               {s["odd"]:.2f}\n')
    f.write(f'Stake media:             R$ {s["stake"]:.2f}\n')
    f.write(f'Periodo:                 {df["Date_dt"].min().strftime("%d/%m/%Y")} a {df["Date_dt"].max().strftime("%d/%m/%Y")}\n')
    f.write(f'Dias:                    {(df["Date_dt"].max() - df["Date_dt"].min()).days + 1}\n')
    f.write(f'Apostas/dia:             {len(df) / max((df["Date_dt"].max() - df["Date_dt"].min()).days + 1, 1):.1f}\n')
    
    pend = df[df['State'] == 'P']
    f.write(f'\nPendentes: {len(pend)} apostas | R$ {pend["Stake"].sum():,.2f} travado\n')
    
    # ===================== 2. POR TIPSTER =====================
    f.write('\n2. DESEMPENHO POR TIPSTER\n')
    f.write('='*100 + '\n')
    for tip in ['PeixeEsperto', 'Casebre']:
        df_t = df_dec[df_dec['Tipster_fix'] == tip]
        if len(df_t) == 0: continue
        st = stats_basic(df_t)
        f.write(f'\n{tip}:\n')
        f.write(f'  Apostas:      {st["ap"]} ({st["greens"]}W / {st["reds"]}L)\n')
        f.write(f'  Volume:       R$ {st["vol"]:,.2f}\n')
        f.write(f'  Lucro:        R$ {st["luc"]:,.2f}\n')
        f.write(f'  ROI:          {st["roi"]:.2f}%\n')
        f.write(f'  Taxa acerto:  {st["tx"]:.2f}%\n')
        f.write(f'  Odd media:    {st["odd"]:.2f}\n')
        f.write(f'  Stake media:  R$ {st["stake"]:.2f}\n')
    
    # Benchmark
    f.write('\n3. BENCHMARK vs PEIXE REAL\n')
    f.write('='*100 + '\n')
    df_peixe = df_dec[df_dec['Tipster_fix'] == 'PeixeEsperto']
    sp = stats_basic(df_peixe)
    f.write(f'{"Metrica":<15} | {"Tipster Real":<12} | {"Sua Copia":<12} | {"Gap":<12}\n')
    f.write('-'*55 + '\n')
    f.write(f'{"ROI":<15} | {7.43:>11.2f}% | {sp["roi"]:>11.2f}% | {sp["roi"]-7.43:>+11.2f}%\n')
    f.write(f'{"Taxa_Acerto":<15} | {34.70:>11.2f}% | {sp["tx"]:>11.2f}% | {sp["tx"]-34.70:>+11.2f}%\n')
    f.write(f'{"Odd_Media":<15} | {"~3.5":>11} | {sp["odd"]:>11.2f} | {sp["odd"]-3.52:>+11.2f}\n')
    f.write(f'{"Stake_Media":<15} | {52.45:>11.2f} | {sp["stake"]:>11.2f} | {sp["stake"]-52.45:>+11.2f}\n')
    
    # ===================== 4. POR ESPORTE =====================
    f.write('\n4. DESEMPENHO POR ESPORTE\n')
    f.write('='*100 + '\n')
    f.write(f'{"Esporte":<20} | Ap |   Volume |    Lucro |   ROI | TxAc |  Odd | Gap Peixe\n')
    f.write('-'*90 + '\n')
    esportes_sorted = []
    for esp in df_dec['Sport'].value_counts().index:
        df_e = df_dec[df_dec['Sport'] == esp]
        se = stats_basic(df_e)
        ep_map = {'Futebol': 'Futebol', 'Basquetebol': 'Basquete', 'Ténis': 'Ténis', 'Beisebol': 'Beisebol', 'MMA': 'MMA', 'Hóquei no gelo': 'Hóquei No Gelo'}
        p_roi = peixe_esportes.get(ep_map.get(esp, esp), {}).get('roi', None)
        gap = f'{se["roi"] - p_roi:+.1f}%' if p_roi else 'N/A'
        f.write(f'{esp:<20} | {se["ap"]:3d} | R$ {se["vol"]:7.2f} | R$ {se["luc"]:7.2f} | {se["roi"]:5.1f}% | {se["tx"]:4.1f}% | {se["odd"]:4.1f} | {gap:>9}\n')
        esportes_sorted.append((esp, se))
    
    # ===================== 5. POR CASA =====================
    f.write('\n5. DESEMPENHO POR CASA\n')
    f.write('='*100 + '\n')
    f.write(f'{"Casa":<22} | Ap |   Volume |    Lucro |   ROI | TxAc | Gap Peixe\n')
    f.write('-'*85 + '\n')
    for casa in df_dec['Bookmaker'].value_counts().index:
        df_c = df_dec[df_dec['Bookmaker'] == casa]
        sc = stats_basic(df_c)
        p_roi = None
        for cp, dados in peixe_casas.items():
            if casa.lower() in cp.lower() or cp.lower() in casa.lower():
                p_roi = dados['roi']; break
        gap = f'{sc["roi"] - p_roi:+.1f}%' if p_roi else 'N/A'
        f.write(f'{casa:<22} | {sc["ap"]:3d} | R$ {sc["vol"]:7.2f} | R$ {sc["luc"]:7.2f} | {sc["roi"]:5.1f}% | {sc["tx"]:4.1f}% | {gap:>9}\n')
    
    # ===================== 6. POR CAMPEONATO =====================
    f.write('\n6. TOP 20 CAMPEONATOS/JOGOS QUE MAIS LUCRARAM\n')
    f.write('='*100 + '\n')
    camps = df_dec.groupby('Campeonato').agg({'Stake': 'sum', 'Lucro': 'sum', 'State': 'count'}).reset_index()
    camps.columns = ['Campeonato', 'Volume', 'Lucro', 'Apostas']
    camps['ROI'] = camps['Lucro'] / camps['Volume'] * 100
    camps = camps.sort_values('Lucro', ascending=False)
    f.write(f'{"#":<3} | {"Campeonato/Jogo":<45} | Ap |   Volume |    Lucro |   ROI\n')
    f.write('-'*100 + '\n')
    for i, (_, row) in enumerate(camps.head(20).iterrows(), 1):
        nome = row['Campeonato'][:45]
        f.write(f'{i:<3} | {nome:<45} | {int(row["Apostas"]):>2} | R$ {row["Volume"]:>7.2f} | R$ {row["Lucro"]:>7.2f} | {row["ROI"]:>5.1f}%\n')
    
    f.write('\n--- TOP 10 PIORES CAMPEONATOS ---\n')
    for i, (_, row) in enumerate(camps.tail(10).iterrows(), 1):
        nome = row['Campeonato'][:45]
        f.write(f'{i:<3} | {nome:<45} | {int(row["Apostas"]):>2} | R$ {row["Volume"]:>7.2f} | R$ {row["Lucro"]:>7.2f} | {row["ROI"]:>5.1f}%\n')
    
    # ===================== 7. POR ODD (FAIXAS) =====================
    f.write('\n7. DESEMPENHO POR FAIXA DE ODD\n')
    f.write('='*100 + '\n')
    bins = [0, 2, 2.5, 3, 3.5, 4, 5, 6, 8, 10, 15, float('inf')]
    labels = ['<2', '2-2.5', '2.5-3', '3-3.5', '3.5-4', '4-5', '5-6', '6-8', '8-10', '10-15', '15+']
    df_dec['Odd_bin'] = pd.cut(df_dec['Odds'], bins=bins, labels=labels)
    f.write(f'{"Faixa Odd":<10} | Ap |   Volume |    Lucro |   ROI | TxAc\n')
    f.write('-'*70 + '\n')
    for idx in labels:
        df_o = df_dec[df_dec['Odd_bin'] == idx]
        if len(df_o) == 0: continue
        so = stats_basic(df_o)
        f.write(f'{idx:<10} | {so["ap"]:3d} | R$ {so["vol"]:7.2f} | R$ {so["luc"]:7.2f} | {so["roi"]:5.1f}% | {so["tx"]:4.1f}%\n')
    
    # ===================== 8. ODD ESPECIFICA QUE MAIS LUCRARAM =====================
    f.write('\n8. ODDS ESPECIFICAS QUE MAIS LUCRARAM\n')
    f.write('='*100 + '\n')
    odds_lucro = df_dec.groupby('Odds').agg({'Stake': 'sum', 'Lucro': 'sum', 'State': 'count'}).reset_index()
    odds_lucro.columns = ['Odd', 'Volume', 'Lucro', 'Apostas']
    odds_lucro['ROI'] = odds_lucro['Lucro'] / odds_lucro['Volume'] * 100
    odds_lucro = odds_lucro[odds_lucro['Apostas'] >= 3]  # só odds com 3+ apostas
    odds_lucro = odds_lucro.sort_values('Lucro', ascending=False)
    
    f.write(f'{"Odd":>6} | Ap |   Volume |    Lucro |   ROI\n')
    f.write('-'*55 + '\n')
    for _, row in odds_lucro.head(15).iterrows():
        f.write(f'{row["Odd"]:>6.2f} | {int(row["Apostas"]):>2} | R$ {row["Volume"]:>7.2f} | R$ {row["Lucro"]:>7.2f} | {row["ROI"]:>5.1f}%\n')
    
    f.write('\n--- ODDS COM MAIOR PREJUIZO (3+ apostas) ---\n')
    for _, row in odds_lucro.tail(10).iterrows():
        f.write(f'{row["Odd"]:>6.2f} | {int(row["Apostas"]):>2} | R$ {row["Volume"]:>7.2f} | R$ {row["Lucro"]:>7.2f} | {row["ROI"]:>5.1f}%\n')
    
    # ===================== 9. POR DIA DA SEMANA =====================
    f.write('\n9. DESEMPENHO POR DIA DA SEMANA\n')
    f.write('='*100 + '\n')
    dias_pt = {'Monday':'Seg', 'Tuesday':'Ter', 'Wednesday':'Qua', 'Thursday':'Qui', 'Friday':'Sex', 'Saturday':'Sab', 'Sunday':'Dom'}
    df_dec['DiaPT'] = df_dec['DiaSemana'].map(dias_pt)
    f.write(f'{"Dia":<8} | Ap |   Volume |    Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    for dia in ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sab', 'Dom']:
        df_d = df_dec[df_dec['DiaPT'] == dia]
        if len(df_d) == 0: continue
        sd_d = stats_basic(df_d)
        f.write(f'{dia:<8} | {sd_d["ap"]:3d} | R$ {sd_d["vol"]:7.2f} | R$ {sd_d["luc"]:7.2f} | {sd_d["roi"]:5.1f}% | {sd_d["tx"]:4.1f}%\n')
    
    # ===================== 10. POR HORARIO =====================
    f.write('\n10. DESEMPENHO POR HORARIO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Hora":<6} | Ap |   Volume |    Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    for h in sorted(df_dec['Hora'].dropna().unique()):
        df_h = df_dec[df_dec['Hora'] == h]
        if len(df_h) < 2: continue
        sh = stats_basic(df_h)
        f.write(f'{int(h):02d}:00h | {sh["ap"]:3d} | R$ {sh["vol"]:7.2f} | R$ {sh["luc"]:7.2f} | {sh["roi"]:5.1f}% | {sh["tx"]:4.1f}%\n')
    
    # ===================== 11. POR DIA ESPECIFICO =====================
    f.write('\n11. DESEMPENHO POR DIA ESPECIFICO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Dia":<12} | Ap |   Volume |    Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    for dia in sorted(df_dec['Dia'].unique()):
        df_d = df_dec[df_dec['Dia'] == dia]
        sd_d = stats_basic(df_d)
        f.write(f'{str(dia):<12} | {sd_d["ap"]:3d} | R$ {sd_d["vol"]:7.2f} | R$ {sd_d["luc"]:7.2f} | {sd_d["roi"]:5.1f}% | {sd_d["tx"]:4.1f}%\n')
    
    # ===================== 12. LUCRO ACUMULADO =====================
    f.write('\n12. LUCRO ACUMULADO AO LONGO DO TEMPO\n')
    f.write('='*100 + '\n')
    df_dec['Lucro_acum'] = df_dec['Lucro'].cumsum()
    pico = df_dec['Lucro_acum'].max()
    pico_idx = df_dec['Lucro_acum'].idxmax()
    pico_data = df_dec.loc[pico_idx, 'Date']
    atual = df_dec['Lucro_acum'].iloc[-1]
    pico_ap = pico_idx + 1
    
    f.write(f'Pico de lucro:     R$ {pico:,.2f} em {pico_data} (apos {pico_ap} apostas)\n')
    f.write(f'Lucro atual:       R$ {atual:,.2f}\n')
    f.write(f'Drawdown do pico:  R$ {pico - atual:,.2f}\n')
    f.write(f'Drawdown %:        {(pico - atual) / pico * 100:.1f}%\n')
    
    # Primeiros 50 vs ultimos 50
    if len(df_dec) >= 50:
        primeiros = df_dec.iloc[:50]['Lucro'].sum()
        ultimos = df_dec.iloc[-50:]['Lucro'].sum()
        f.write(f'\nLucro primeiras 50 apostas: R$ {primeiros:,.2f}\n')
        f.write(f'Lucro ultimas 50 apostas:   R$ {ultimos:,.2f}\n')
        if ultimos > primeiros:
            f.write('Tendencia: MELHORANDO ao longo do tempo\n')
        elif ultimos < primeiros * 0.7:
            f.write('Tendencia: PIORANDO ao longo do tempo\n')
        else:
            f.write('Tendencia: ESTAVEL ao longo do tempo\n')
    
    # ===================== 13. SEQUENCIAS =====================
    f.write('\n13. ANALISE DE SEQUENCIAS\n')
    f.write('='*100 + '\n')
    estados = df_dec['State'].tolist()
    def get_seqs(states):
        seqs = []; cur = states[0]; cnt = 1
        for s in states[1:]:
            if s == cur: cnt += 1
            else: seqs.append((cur, cnt)); cur = s; cnt = 1
        seqs.append((cur, cnt))
        return seqs
    seqs = get_seqs(estados)
    red_seqs = [l for s, l in seqs if s == 'L']
    green_seqs = [l for s, l in seqs if s == 'W']
    f.write(f'Total sequencias:     {len(seqs)}\n')
    f.write(f'Maior seq Perdida:    {max(red_seqs) if red_seqs else 0}\n')
    f.write(f'Maior seq Ganha:      {max(green_seqs) if green_seqs else 0}\n')
    f.write(f'Media seq Perdida:    {np.mean(red_seqs):.2f}\n')
    f.write(f'Media seq Ganha:      {np.mean(green_seqs):.2f}\n')
    
    # Runs test
    binary = [1 if s == 'W' else 0 for s in estados]
    n1, n2 = sum(binary), len(binary) - sum(binary)
    n = n1 + n2
    runs = 1
    for i in range(1, len(binary)):
        if binary[i] != binary[i-1]: runs += 1
    mu = (2 * n1 * n2) / n + 1
    sigma = np.sqrt((2 * n1 * n2 * (2 * n1 * n2 - n)) / (n**2 * (n - 1)))
    z_runs = (runs - mu) / sigma if sigma > 0 else 0
    f.write(f'\nRuns Test: Z = {z_runs:.2f}\n')
    f.write(f'Resultado: {"Aleatorio" if abs(z_runs) < 1.96 else "NAO aleatorio"}\n')
    
    # ===================== 14. TILT =====================
    f.write('\n14. ANALISE DE TILT\n')
    f.write('='*100 + '\n')
    stakes = df_dec['Stake'].values
    est_arr = df_dec['State'].values
    sr = [stakes[i] for i in range(1, len(stakes)) if est_arr[i-1] == 'L']
    sg = [stakes[i] for i in range(1, len(stakes)) if est_arr[i-1] == 'W']
    sm = stakes.mean()
    f.write(f'Stake media apos RED:   R$ {np.mean(sr):.2f}\n')
    f.write(f'Stake media apos GREEN: R$ {np.mean(sg):.2f}\n')
    f.write(f'Stake media geral:      R$ {sm:.2f}\n')
    diff_red = np.mean(sr) - sm
    diff_green = np.mean(sg) - sm
    if abs(diff_red) > sm * 0.15:
        f.write(f'[ALERTA] Aumenta stake em R$ {diff_red:.2f} apos red (TILT)\n')
    else:
        f.write(f'[OK] Stake estavel apos red (diff R$ {diff_red:.2f})\n')
    if abs(diff_green) > sm * 0.15:
        f.write(f'[ALERTA] Aumenta stake em R$ {diff_green:.2f} apos green\n')
    else:
        f.write(f'[OK] Stake estavel apos green (diff R$ {diff_green:.2f})\n')
    
    # ===================== 15. STAKES E BANCA =====================
    f.write('\n15. STAKES E GESTAO DE BANCA\n')
    f.write('='*100 + '\n')
    f.write(f'Maior stake:    R$ {df_dec["Stake"].max():.2f}\n')
    f.write(f'Menor stake:    R$ {df_dec["Stake"].min():.2f}\n')
    f.write(f'Media:          R$ {df_dec["Stake"].mean():.2f}\n')
    f.write(f'Mediana:        R$ {df_dec["Stake"].median():.2f}\n')
    f.write(f'Desvio padrao:  R$ {df_dec["Stake"].std():.2f}\n')
    for p in [10, 25, 50, 75, 90, 95, 99]:
        f.write(f'P{p}:            R$ {df_dec["Stake"].quantile(p/100):.2f}\n')
    
    bins_s = [0, 10, 20, 30, 40, 50, 75, 100, 150, 200, float('inf')]
    labels_s = ['<10', '10-20', '20-30', '30-40', '40-50', '50-75', '75-100', '100-150', '150-200', '200+']
    df_dec['Stake_bin'] = pd.cut(df_dec['Stake'], bins=bins_s, labels=labels_s)
    f.write(f'\nDistribuicao de stakes:\n')
    for idx, val in df_dec['Stake_bin'].value_counts().sort_index().items():
        f.write(f'  {idx:>8s}: {val:4d} ({val/len(df_dec)*100:5.2f}%)\n')
    
    # Stake como % da banca
    banca_est = 1500
    f.write(f'\nStake como % da banca (est. R$ {banca_est}):\n')
    f.write(f'  Media: {(df_dec["Stake"].mean()/banca_est)*100:.2f}%\n')
    f.write(f'  Max:   {(df_dec["Stake"].max()/banca_est)*100:.2f}%\n')
    f.write(f'  P95:   {(df_dec["Stake"].quantile(0.95)/banca_est)*100:.2f}%\n')
    
    # ===================== 16. TOP 10 LUCROS/PREJUIZOS =====================
    f.write('\n16. TOP 10 MAIORES LUCROS\n')
    f.write('='*100 + '\n')
    top10 = df_dec.nlargest(10, 'Lucro')[['Date', 'Tipster_fix', 'Sport', 'Odds', 'Stake', 'Lucro', 'Label']]
    for i, (_, row) in enumerate(top10.iterrows(), 1):
        label = str(row['Label'])[:40]
        f.write(f'#{i:2d} | {row["Date"]} | {row["Tipster_fix"]:12s} | {row["Sport"]:8s} | Odd {row["Odds"]:5.2f} | Stake R$ {row["Stake"]:6.2f} | Lucro R$ {row["Lucro"]:7.2f} | {label}\n')
    
    f.write('\n17. TOP 10 MAIORES PREJUIZOS\n')
    f.write('='*100 + '\n')
    bot10 = df_dec.nsmallest(10, 'Lucro')[['Date', 'Tipster_fix', 'Sport', 'Odds', 'Stake', 'Lucro', 'Label']]
    for i, (_, row) in enumerate(bot10.iterrows(), 1):
        label = str(row['Label'])[:40]
        f.write(f'#{i:2d} | {row["Date"]} | {row["Tipster_fix"]:12s} | {row["Sport"]:8s} | Odd {row["Odds"]:5.2f} | Stake R$ {row["Stake"]:6.2f} | Preju R$ {row["Lucro"]:7.2f} | {label}\n')
    
    # ===================== 18. CUSTO OPORTUNIDADE =====================
    f.write('\n18. CUSTO DA OPORTUNIDADE (vs Peixe Real)\n')
    f.write('='*100 + '\n')
    custo_total = 0
    f.write(f'{"Esporte":<20} | Seu Vol | Seu ROI | Px ROI | Custo\n')
    f.write('-'*65 + '\n')
    for esp, se in esportes_sorted:
        ep_map = {'Futebol': 'Futebol', 'Basquetebol': 'Basquete', 'Ténis': 'Ténis', 'Beisebol': 'Beisebol', 'MMA': 'MMA', 'Hóquei no gelo': 'Hóquei No Gelo'}
        p_roi = peixe_esportes.get(ep_map.get(esp, esp), {}).get('roi', None)
        if p_roi:
            custo = (p_roi - se['roi']) / 100 * se['vol']
            custo_total += max(custo, 0)
            f.write(f'{esp:<20} | R$ {se["vol"]:7.2f} | {se["roi"]:5.1f}% | {p_roi:5.1f}% | R$ {custo:7.2f}\n')
    f.write(f'\nCusto total (dinheiro deixado de ganhar): R$ {custo_total:.2f}\n')
    
    # ===================== 19. PROJECOES =====================
    f.write('\n19. PROJECOES FINANCEIRAS\n')
    f.write('='*100 + '\n')
    ap_dia = len(df_dec) / max((df['Date_dt'].max() - df['Date_dt'].min()).days + 1, 1)
    vol_dia = df_dec['Stake'].sum() / max((df['Date_dt'].max() - df['Date_dt'].min()).days + 1, 1)
    
    f.write(f'Dados atuais:\n')
    f.write(f'  Apostas/dia: {ap_dia:.1f}\n')
    f.write(f'  Volume/dia:  R$ {vol_dia:.2f}\n')
    f.write(f'  ROI atual:   {sd["roi"]:.2f}%\n')
    f.write(f'  ROI Peixe:   7.43%\n')
    
    for dias_mes, label in [(30, 'mes'), (365, 'ano')]:
        vol_proj = vol_dia * dias_mes
        luc_atual = vol_proj * (sd['roi'] / 100)
        luc_peixe = vol_proj * (7.43 / 100)
        f.write(f'\nProjecao por {label}:\n')
        f.write(f'  Volume: R$ {vol_proj:,.2f}\n')
        f.write(f'  Lucro (seu ROI): R$ {luc_atual:,.2f}\n')
        f.write(f'  Lucro (ROI Peixe): R$ {luc_peixe:,.2f}\n')
    
    # ===================== 20. FATOS RELEVANTES =====================
    f.write('\n20. FATOS RELEVANTES E INSIGHTS\n')
    f.write('='*100 + '\n')
    
    # Melhor dia
    dias_lucro = df_dec.groupby('Dia')['Lucro'].sum().sort_values(ascending=False)
    f.write(f'\nMelhor dia:  {dias_lucro.index[0]} | R$ {dias_lucro.iloc[0]:+.2f}\n')
    f.write(f'Pior dia:    {dias_lucro.index[-1]} | R$ {dias_lucro.iloc[-1]:+.2f}\n')
    
    # Melhor hora
    horas_roi = {}
    for h in sorted(df_dec['Hora'].dropna().unique()):
        df_h = df_dec[df_dec['Hora'] == h]
        if len(df_h) >= 3:
            vol = df_h['Stake'].sum()
            luc = df_h['Lucro'].sum()
            horas_roi[h] = luc / vol * 100 if vol > 0 else 0
    if horas_roi:
        melhor_h = max(horas_roi, key=horas_roi.get)
        pior_h = min(horas_roi, key=horas_roi.get)
        f.write(f'Melhor horario:  {int(melhor_h):02d}:00h | ROI {horas_roi[melhor_h]:.1f}%\n')
        f.write(f'Pior horario:    {int(pior_h):02d}:00h | ROI {horas_roi[pior_h]:.1f}%\n')
    
    # Melhor odd
    if len(odds_lucro) > 0:
        melhor_odd = odds_lucro.iloc[0]
        f.write(f'\nMelhor odd (3+ apostas): @{melhor_odd["Odd"]:.2f} | {int(melhor_odd["Apostas"])} ap | R$ {melhor_odd["Lucro"]:+.2f}\n')
    
    # Distribuicao lucro/prejuizo
    f.write(f'\nDistribuicao de resultados:\n')
    for lim in [50, 100, 200]:
        grandes_lucros = len(df_dec[df_dec['Lucro'] > lim])
        grandes_prej = len(df_dec[df_dec['Lucro'] < -lim])
        f.write(f'  Lucros > R$ {lim}:   {grandes_lucros} apostas\n')
        f.write(f'  Prejuizos > R$ {lim}: {grandes_prej} apostas\n')
    
    # Reembolsos e Cashouts
    f.write(f'\nReembolsos (R): {len(df_conc[df_conc["State"]=="R"])} apostas\n')
    f.write(f'Cashouts (CASH): {len(df_conc[df_conc["State"]=="CASH"])} apostas\n')
    
    # Tipster mais lucrativo
    f.write(f'\nTipster mais lucrativo:\n')
    for tip in ['PeixeEsperto', 'Casebre']:
        df_t = df_dec[df_dec['Tipster_fix'] == tip]
        if len(df_t) > 0:
            luc = df_t['Lucro'].sum()
            f.write(f'  {tip}: R$ {luc:+.2f} em {len(df_t)} apostas\n')
    
    # Conclusao
    f.write('\n' + '='*100 + '\n')
    f.write('CONCLUSAO\n')
    f.write('='*100 + '\n')
    f.write(f'Voce tem {len(df_dec)} apostas concluidas com ROI {sd["roi"]:.2f}%.\n')
    f.write(f'Sua taxa de acerto ({sd["tx"]:.1f}%) e {"acima" if sd["tx"] > 34.7 else "abaixo"} da do Peixe (34.7%).\n')
    f.write(f'Sua stake media (R$ {sd["stake"]:.2f}) e {"acima" if sd["stake"] > 52.45 else "abaixo"} da do Peixe (R$ 52.45).\n')
    if sd['roi'] > 7.43:
        f.write(f'Voce esta ACIMA do Peixe em {sd["roi"]-7.43:.2f}% — aproveite, mas espere regressao.\n')
    else:
        f.write(f'Voce esta ABAIXO do Peixe em {7.43-sd["roi"]:.2f}% — investigate gaps.\n')

print('Arquivo relatorio_bankroll_completo.txt gerado com sucesso.')
