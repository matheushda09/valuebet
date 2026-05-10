import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# ===================== DADOS DO PEIXE REAL =====================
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

peixe_casas = {
    'Superbet': {'roi': 8.88, 'txac': 37.86},
    'Betano': {'roi': 9.71, 'txac': 30.83},
    'Sportingbet': {'roi': 11.65, 'txac': 30.55},
    'Bet365': {'roi': 22.37, 'txac': 51.13},
    'Esportiva': {'roi': 8.89, 'txac': 33.23},
    'Betnacional': {'roi': 8.74, 'txac': 34.94},
    'Novibet': {'roi': 2.06, 'txac': 31.01},
    'Kto': {'roi': 0.63, 'txac': 33.23},
    'Betsson': {'roi': 0.59, 'txac': 30.46},
    'Esportes Da Sorte': {'roi': 0.61, 'txac': 22.03},
}

def load_user_data(filename, user_name):
    df = pd.read_csv(filename, sep=';', encoding='latin1', low_memory=False)
    df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
    df['Dia'] = df['Data_dt'].dt.date
    df['Hora'] = df['Data_dt'].dt.hour
    df['DiaSemana'] = df['Data_dt'].dt.day_name()
    df['Semana'] = df['Data_dt'].dt.isocalendar().week
    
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
    df['User'] = user_name
    
    return df

def analyze_user(df, user_name):
    df_conc = df[df['Estado'].isin(['Ganha', 'Perdida'])].copy()
    df_conc = df_conc.sort_values('Data_dt').reset_index(drop=True)
    
    # Geral
    total_ap = len(df_conc)
    total_vol = df_conc['Valor_num'].sum()
    total_luc = df_conc['Lucro_num'].sum()
    roi = total_luc / total_vol * 100 if total_vol > 0 else 0
    greens = len(df_conc[df_conc['Estado']=='Ganha'])
    reds = len(df_conc[df_conc['Estado']=='Perdida'])
    tx_acerto = greens / total_ap * 100 if total_ap > 0 else 0
    odd_media = df_conc['Odd_num'].mean()
    stake_media = df_conc['Valor_num'].mean()
    
    # Por tipster
    peixe = df_conc[df_conc['Tipster_fix'] == 'PeixeEsperto']
    casebre = df_conc[df_conc['Tipster_fix'] == 'Casebre']
    
    def tipster_stats(df_t):
        if len(df_t) == 0:
            return {}
        vol = df_t['Valor_num'].sum()
        luc = df_t['Lucro_num'].sum()
        return {
            'apostas': len(df_t),
            'greens': len(df_t[df_t['Estado']=='Ganha']),
            'reds': len(df_t[df_t['Estado']=='Perdida']),
            'volume': vol,
            'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
            'tx_acerto': len(df_t[df_t['Estado']=='Ganha']) / len(df_t) * 100,
            'odd_media': df_t['Odd_num'].mean(),
            'stake_media': df_t['Valor_num'].mean(),
        }
    
    stats_peixe = tipster_stats(peixe)
    stats_casebre = tipster_stats(casebre)
    
    # Por esporte
    esportes = {}
    for esp in df_conc['Esporte'].value_counts().index:
        df_e = df_conc[df_conc['Esporte'] == esp]
        vol = df_e['Valor_num'].sum()
        luc = df_e['Lucro_num'].sum()
        esportes[esp] = {
            'apostas': len(df_e),
            'volume': vol,
            'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
            'tx_acerto': len(df_e[df_e['Estado']=='Ganha']) / len(df_e) * 100,
            'odd_media': df_e['Odd_num'].mean(),
        }
    
    # Por casa
    casas = {}
    for casa in df_conc['Casa de apostas'].value_counts().index:
        df_c = df_conc[df_conc['Casa de apostas'] == casa]
        vol = df_c['Valor_num'].sum()
        luc = df_c['Lucro_num'].sum()
        casas[casa] = {
            'apostas': len(df_c),
            'volume': vol,
            'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
            'tx_acerto': len(df_c[df_c['Estado']=='Ganha']) / len(df_c) * 100,
        }
    
    # Sequencias
    estados = df_conc['Estado'].tolist()
    def get_sequences(states):
        seqs = []
        current = states[0] if states else None
        count = 0
        for s in states:
            if s == current:
                count += 1
            else:
                seqs.append((current, count))
                current = s
                count = 1
        if current:
            seqs.append((current, count))
        return seqs
    
    seqs = get_sequences(estados)
    red_seqs = [l for s, l in seqs if s == 'Perdida']
    green_seqs = [l for s, l in seqs if s == 'Ganha']
    
    # Runs test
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
    
    # Tilt analysis
    stakes = df_conc['Valor_num'].values
    estados_arr = df_conc['Estado'].values
    stakes_apos_red = []
    stakes_apos_green = []
    for i in range(1, len(stakes)):
        if estados_arr[i-1] == 'Perdida':
            stakes_apos_red.append(stakes[i])
        elif estados_arr[i-1] == 'Ganha':
            stakes_apos_green.append(stakes[i])
    
    # Por hora
    horarios = {}
    df_conc['Hora'] = df_conc['Data_dt'].dt.hour
    for h in sorted(df_conc['Hora'].dropna().unique()):
        df_h = df_conc[df_conc['Hora'] == h]
        vol = df_h['Valor_num'].sum()
        luc = df_h['Lucro_num'].sum()
        horarios[h] = {
            'apostas': len(df_h),
            'volume': vol,
            'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
        }
    
    # ROI por aposta individual (lucro / stake)
    df_conc['ROI_aposta'] = df_conc['Lucro_num'] / df_conc['Valor_num'] * 100
    
    # Distribuicao de stakes
    p10 = df_conc['Valor_num'].quantile(0.10)
    p25 = df_conc['Valor_num'].quantile(0.25)
    p50 = df_conc['Valor_num'].quantile(0.50)
    p75 = df_conc['Valor_num'].quantile(0.75)
    p90 = df_conc['Valor_num'].quantile(0.90)
    p95 = df_conc['Valor_num'].quantile(0.95)
    
    # Distribuicao de odds
    o10 = df_conc['Odd_num'].quantile(0.10)
    o25 = df_conc['Odd_num'].quantile(0.25)
    o50 = df_conc['Odd_num'].quantile(0.50)
    o75 = df_conc['Odd_num'].quantile(0.75)
    o90 = df_conc['Odd_num'].quantile(0.90)
    
    # Pendentes
    df_pend = df[df['Estado'] == 'Pendente']
    
    return {
        'user': user_name,
        'total_ap': total_ap,
        'total_vol': total_vol,
        'total_luc': total_luc,
        'roi': roi,
        'greens': greens,
        'reds': reds,
        'tx_acerto': tx_acerto,
        'odd_media': odd_media,
        'stake_media': stake_media,
        'peixe': stats_peixe,
        'casebre': stats_casebre,
        'esportes': esportes,
        'casas': casas,
        'maior_seq_red': max(red_seqs) if red_seqs else 0,
        'maior_seq_green': max(green_seqs) if green_seqs else 0,
        'media_seq_red': np.mean(red_seqs) if red_seqs else 0,
        'media_seq_green': np.mean(green_seqs) if green_seqs else 0,
        'z_runs': z_runs,
        'stake_apos_red': np.mean(stakes_apos_red) if stakes_apos_red else 0,
        'stake_apos_green': np.mean(stakes_apos_green) if stakes_apos_green else 0,
        'horarios': horarios,
        'roi_aposta_median': df_conc['ROI_aposta'].median(),
        'roi_aposta_mean': df_conc['ROI_aposta'].mean(),
        'roi_aposta_std': df_conc['ROI_aposta'].std(),
        'stake_p10': p10, 'stake_p25': p25, 'stake_p50': p50, 'stake_p75': p75, 'stake_p90': p90, 'stake_p95': p95,
        'odd_p10': o10, 'odd_p25': o25, 'odd_p50': o50, 'odd_p75': o75, 'odd_p90': o90,
        'pendentes': len(df_pend),
        'vol_pendentes': df_pend['Valor_num'].sum() if len(df_pend) > 0 else 0,
        'dias': (df_conc['Data_dt'].max() - df_conc['Data_dt'].min()).days + 1 if len(df_conc) > 0 else 0,
        'ap_dia': total_ap / max((df_conc['Data_dt'].max() - df_conc['Data_dt'].min()).days + 1, 1) if len(df_conc) > 0 else 0,
    }

# Carregar dados
df_matheus = load_user_data('Export_Bet-Analytix.csv', 'Matheus')
df_gustavo = load_user_data('Gustavo.csv', 'Gustavo')

# Analisar
stats_matheus = analyze_user(df_matheus, 'Matheus')
stats_gustavo = analyze_user(df_gustavo, 'Gustavo')

with open('relatorio_gustavo_completo.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('RELATORIO COMPLETO: GUSTAVO vs MATHEUS vs PEIXE REAL\n')
    f.write('='*100 + '\n')
    
    # ===================== RESUMO GERAL =====================
    f.write('\n1. RESUMO GERAL COMPARATIVO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"Gustavo":>15} | {"Matheus":>15} | {"Peixe Real":>15}\n')
    f.write('-'*85 + '\n')
    f.write(f'{"Apostas":<25} | {stats_gustavo["total_ap"]:>15} | {stats_matheus["total_ap"]:>15} | {16000:>15}\n')
    f.write(f'{"Volume Total":<25} | R$ {stats_gustavo["total_vol"]:>11,.2f} | R$ {stats_matheus["total_vol"]:>11,.2f} | {"~581k (fut)":>15}\n')
    f.write(f'{"Lucro Total":<25} | R$ {stats_gustavo["total_luc"]:>11,.2f} | R$ {stats_matheus["total_luc"]:>11,.2f} | R$ {"53.339 (fut)":>12}\n')
    f.write(f'{"ROI":<25} | {stats_gustavo["roi"]:>14.2f}% | {stats_matheus["roi"]:>14.2f}% | {9.17:>14.2f}%\n')
    f.write(f'{"Taxa Acerto":<25} | {stats_gustavo["tx_acerto"]:>14.2f}% | {stats_matheus["tx_acerto"]:>14.2f}% | {34.58:>14.2f}%\n')
    f.write(f'{"Odd Media":<25} | {stats_gustavo["odd_media"]:>15.2f} | {stats_matheus["odd_media"]:>15.2f} | {"~3.5":>15}\n')
    f.write(f'{"Stake Media":<25} | R$ {stats_gustavo["stake_media"]:>11.2f} | R$ {stats_matheus["stake_media"]:>11.2f} | R$ {52.45:>11.2f}\n')
    f.write(f'{"Apostas/Dia":<25} | {stats_gustavo["ap_dia"]:>15.1f} | {stats_matheus["ap_dia"]:>15.1f} | {30.4:>15.1f}\n')
    f.write(f'{"Dias de dados":<25} | {stats_gustavo["dias"]:>15} | {stats_matheus["dias"]:>15} | {365:>15}\n')
    f.write(f'{"Pendentes":<25} | {stats_gustavo["pendentes"]:>15} | {stats_matheus["pendentes"]:>15} | {"N/A":>15}\n')
    f.write(f'{"Vol Pendentes":<25} | R$ {stats_gustavo["vol_pendentes"]:>11,.2f} | R$ {stats_matheus["vol_pendentes"]:>11,.2f} | {"N/A":>15}\n')
    
    # ===================== PEIXEESPERTO COMPARATIVO =====================
    f.write('\n2. PEIXEESPERTO (incluindo nan) - GUSTAVO vs MATHEUS\n')
    f.write('='*100 + '\n')
    
    for user, stats in [('Gustavo', stats_gustavo), ('Matheus', stats_matheus)]:
        p = stats['peixe']
        if not p:
            f.write(f'\n{user}: Sem apostas PeixeEsperto\n')
            continue
        f.write(f'\n{user} - PeixeEsperto:\n')
        f.write(f'  Apostas: {p["apostas"]} ({p["greens"]}G / {p["reds"]}R)\n')
        f.write(f'  Volume: R$ {p["volume"]:,.2f}\n')
        f.write(f'  Lucro: R$ {p["lucro"]:,.2f}\n')
        f.write(f'  ROI: {p["roi"]:.2f}%\n')
        f.write(f'  Taxa Acerto: {p["tx_acerto"]:.2f}%\n')
        f.write(f'  Odd Media: {p["odd_media"]:.2f}\n')
        f.write(f'  Stake Media: R$ {p["stake_media"]:.2f}\n')
    
    # Comparativo Peixe
    pg = stats_gustavo['peixe']
    pm = stats_matheus['peixe']
    if pg and pm:
        f.write(f'\n--- Comparativo PeixeEsperto ---\n')
        f.write(f'{"Metrica":<20} | {"Gustavo":>12} | {"Matheus":>12} | {"Peixe Real":>12}\n')
        f.write('-'*65 + '\n')
        f.write(f'{"ROI":<20} | {pg["roi"]:>11.2f}% | {pm["roi"]:>11.2f}% | {7.43:>11.2f}%\n')
        f.write(f'{"Taxa Acerto":<20} | {pg["tx_acerto"]:>11.2f}% | {pm["tx_acerto"]:>11.2f}% | {34.70:>11.2f}%\n')
        f.write(f'{"Odd Media":<20} | {pg["odd_media"]:>12.2f} | {pm["odd_media"]:>12.2f} | {3.52:>12.2f}\n')
        f.write(f'{"Stake Media":<20} | R$ {pg["stake_media"]:>8.2f} | R$ {pm["stake_media"]:>8.2f} | R$ {52.45:>8.2f}\n')
        f.write(f'{"Apostas":<20} | {pg["apostas"]:>12} | {pm["apostas"]:>12} | {16000:>12}\n')
    
    # ===================== CASEBRE COMPARATIVO =====================
    f.write('\n3. CASEBRE - GUSTAVO vs MATHEUS\n')
    f.write('='*100 + '\n')
    
    for user, stats in [('Gustavo', stats_gustavo), ('Matheus', stats_matheus)]:
        c = stats['casebre']
        if not c:
            f.write(f'\n{user}: Sem apostas Casebre\n')
            continue
        f.write(f'\n{user} - Casebre:\n')
        f.write(f'  Apostas: {c["apostas"]} ({c["greens"]}G / {c["reds"]}R)\n')
        f.write(f'  Volume: R$ {c["volume"]:,.2f}\n')
        f.write(f'  Lucro: R$ {c["lucro"]:,.2f}\n')
        f.write(f'  ROI: {c["roi"]:.2f}%\n')
        f.write(f'  Taxa Acerto: {c["tx_acerto"]:.2f}%\n')
        f.write(f'  Odd Media: {c["odd_media"]:.2f}\n')
        f.write(f'  Stake Media: R$ {c["stake_media"]:.2f}\n')
    
    # ===================== ESPORTES =====================
    f.write('\n4. DESEMPENHO POR ESPORTE\n')
    f.write('='*100 + '\n')
    f.write(f'{"Esporte":<18} | {"G Ap":>4} | {"G ROI":>7} | {"M Ap":>4} | {"M ROI":>7} | {"P ROI":>7} | {"G Gap":>7} | {"M Gap":>7}\n')
    f.write('-'*85 + '\n')
    
    esporte_map = {
        'Futebol': 'Futebol', 'Basquetebol': 'Basquete', 'Ténis': 'Ténis',
        'Beisebol': 'Beisebol', 'MMA': 'MMA', 'Hóquei no gelo': 'Hóquei No Gelo',
        'Futebol Americano': 'Futebol Americano', 'Vôlei': 'Vôlei', 'Esports': 'Esports',
        'Dardos': 'Dardos',
    }
    
    todos_esportes = set(list(stats_gustavo['esportes'].keys()) + list(stats_matheus['esportes'].keys()))
    for esp in sorted(todos_esportes):
        g = stats_gustavo['esportes'].get(esp, {})
        m = stats_matheus['esportes'].get(esp, {})
        esp_peixe = esporte_map.get(esp, esp)
        p_roi = peixe_esportes.get(esp_peixe, {}).get('roi', None)
        
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        g_gap = g_roi - p_roi if p_roi is not None else None
        m_gap = m_roi - p_roi if p_roi is not None else None
        
        f.write(f'{esp:<18} | {g_ap:>4} | {g_roi:>6.1f}% | {m_ap:>4} | {m_roi:>6.1f}% | {p_roi if p_roi else "N/A":>6} | {f"{g_gap:+.1f}%" if g_gap is not None else "N/A":>7} | {f"{m_gap:+.1f}%" if m_gap is not None else "N/A":>7}\n')
    
    # ===================== CASAS =====================
    f.write('\n5. DESEMPENHO POR CASA\n')
    f.write('='*100 + '\n')
    f.write(f'{"Casa":<20} | {"G Ap":>4} | {"G ROI":>7} | {"M Ap":>4} | {"M ROI":>7} | {"P ROI":>7} | {"G Gap":>7} | {"M Gap":>7}\n')
    f.write('-'*85 + '\n')
    
    todas_casas = set(list(stats_gustavo['casas'].keys()) + list(stats_matheus['casas'].keys()))
    for casa in sorted(todas_casas):
        g = stats_gustavo['casas'].get(casa, {})
        m = stats_matheus['casas'].get(casa, {})
        
        p_roi = None
        for casa_peixe, dados in peixe_casas.items():
            if casa.lower() in casa_peixe.lower() or casa_peixe.lower() in casa.lower():
                p_roi = dados['roi']
                break
        
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        g_gap = g_roi - p_roi if p_roi is not None else None
        m_gap = m_roi - p_roi if p_roi is not None else None
        
        if g_ap >= 3 or m_ap >= 3:
            f.write(f'{casa:<20} | {g_ap:>4} | {g_roi:>6.1f}% | {m_ap:>4} | {m_roi:>6.1f}% | {p_roi if p_roi else "N/A":>6} | {f"{g_gap:+.1f}%" if g_gap is not None else "N/A":>7} | {f"{m_gap:+.1f}%" if m_gap is not None else "N/A":>7}\n')
    
    # ===================== SEQUENCIAS E TILT =====================
    f.write('\n6. SEQUENCIAS E COMPORTAMENTO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<30} | {"Gustavo":>15} | {"Matheus":>15}\n')
    f.write('-'*70 + '\n')
    f.write(f'{"Maior sequencia Red":<30} | {stats_gustavo["maior_seq_red"]:>15} | {stats_matheus["maior_seq_red"]:>15}\n')
    f.write(f'{"Maior sequencia Green":<30} | {stats_gustavo["maior_seq_green"]:>15} | {stats_matheus["maior_seq_green"]:>15}\n')
    f.write(f'{"Media sequencia Red":<30} | {stats_gustavo["media_seq_red"]:>15.2f} | {stats_matheus["media_seq_red"]:>15.2f}\n')
    f.write(f'{"Media sequencia Green":<30} | {stats_gustavo["media_seq_green"]:>15.2f} | {stats_matheus["media_seq_green"]:>15.2f}\n')
    f.write(f'{"Runs Test Z-score":<30} | {stats_gustavo["z_runs"]:>15.2f} | {stats_matheus["z_runs"]:>15.2f}\n')
    f.write(f'{"Stake apos Red":<30} | R$ {stats_gustavo["stake_apos_red"]:>11.2f} | R$ {stats_matheus["stake_apos_red"]:>11.2f}\n')
    f.write(f'{"Stake apos Green":<30} | R$ {stats_gustavo["stake_apos_green"]:>11.2f} | R$ {stats_matheus["stake_apos_green"]:>11.2f}\n')
    f.write(f'{"Stake media geral":<30} | R$ {stats_gustavo["stake_media"]:>11.2f} | R$ {stats_matheus["stake_media"]:>11.2f}\n')
    
    # Tilt
    for user, stats in [('Gustavo', stats_gustavo), ('Matheus', stats_matheus)]:
        diff_red = stats['stake_apos_red'] - stats['stake_media']
        diff_green = stats['stake_apos_green'] - stats['stake_media']
        f.write(f'\n{user}:\n')
        if abs(diff_red) > stats['stake_media'] * 0.15:
            f.write(f'  {"Aumenta" if diff_red > 0 else "Diminui"} stake em R$ {abs(diff_red):.2f} apos red\n')
        else:
            f.write(f'  [OK] Stake estavel apos red\n')
        if abs(diff_green) > stats['stake_media'] * 0.15:
            f.write(f'  {"Aumenta" if diff_green > 0 else "Diminui"} stake em R$ {abs(diff_green):.2f} apos green\n')
        else:
            f.write(f'  [OK] Stake estavel apos green\n')
    
    # ===================== HORARIOS =====================
    f.write('\n7. DESEMPENHO POR HORARIO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Hora":<6} | {"G Ap":>4} | {"G ROI":>7} | {"M Ap":>4} | {"M ROI":>7}\n')
    f.write('-'*45 + '\n')
    todas_horas = set(list(stats_gustavo['horarios'].keys()) + list(stats_matheus['horarios'].keys()))
    for h in sorted(todas_horas):
        g = stats_gustavo['horarios'].get(h, {})
        m = stats_matheus['horarios'].get(h, {})
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        if g_ap >= 3 or m_ap >= 3:
            f.write(f'{h:02d}:00h | {g_ap:>4} | {g_roi:>6.1f}% | {m_ap:>4} | {m_roi:>6.1f}%\n')
    
    # ===================== DISTRIBUICAO STAKE/ODD =====================
    f.write('\n8. DISTRIBUICAO DE STAKES E ODDS\n')
    f.write('='*100 + '\n')
    f.write(f'{"Percentil":<12} | {"G Stake":>10} | {"M Stake":>10} | {"G Odd":>8} | {"M Odd":>8}\n')
    f.write('-'*60 + '\n')
    for p, label in [(10, 'P10'), (25, 'P25'), (50, 'P50'), (75, 'P75'), (90, 'P90')]:
        f.write(f'{label:<12} | R$ {stats_gustavo.get(f"stake_p{p}", 0):>7.2f} | R$ {stats_matheus.get(f"stake_p{p}", 0):>7.2f} | {stats_gustavo.get(f"odd_p{p}", 0):>7.2f} | {stats_matheus.get(f"odd_p{p}", 0):>7.2f}\n')
    
    # ===================== ROI POR APOSTA =====================
    f.write('\n9. ANALISE DE ROI POR APOSTA INDIVIDUAL\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"Gustavo":>15} | {"Matheus":>15}\n')
    f.write('-'*65 + '\n')
    f.write(f'{"ROI/aposta (media)":<25} | {stats_gustavo["roi_aposta_mean"]:>14.2f}% | {stats_matheus["roi_aposta_mean"]:>14.2f}%\n')
    f.write(f'{"ROI/aposta (mediana)":<25} | {stats_gustavo["roi_aposta_median"]:>14.2f}% | {stats_matheus["roi_aposta_median"]:>14.2f}%\n')
    f.write(f'{"Desvio padrao":<25} | {stats_gustavo["roi_aposta_std"]:>14.2f}% | {stats_matheus["roi_aposta_std"]:>14.2f}%\n')
    
    # Modelo similar ao Peixe?
    f.write(f'\n--- Modelo vs Peixe Real ---\n')
    f.write(f'O Peixe real tem ROI ~7.43% em 16k apostas.\n')
    f.write(f'Gustavo: {stats_gustavo["roi"]:.2f}% em {stats_gustavo["total_ap"]} apostas\n')
    f.write(f'Matheus: {stats_matheus["roi"]:.2f}% em {stats_matheus["total_ap"]} apostas\n')
    
    # EV
    for user, stats in [('Gustavo', stats_gustavo), ('Matheus', stats_matheus)]:
        tx = stats['tx_acerto'] / 100
        odd = stats['odd_media']
        ev = tx * (odd - 1) - (1 - tx)
        f.write(f'\n{user} EV por unidade stake: {ev:.3f}x\n')
        if ev > 0.05:
            f.write(f'  ✅ Modelo com edge positivo (similar ao Peixe)\n')
        elif ev > 0:
            f.write(f'  ⚠️ Edge positivo, mas baixo\n')
        else:
            f.write(f'  ❌ Edge negativo\n')
    
    # ===================== INSIGHTS =====================
    f.write('\n10. INSIGHTS E RECOMENDACOES\n')
    f.write('='*100 + '\n')
    
    # Gustavo melhor que Matheus?
    f.write('\n--- Gustavo vs Matheus ---\n')
    if stats_gustavo['roi'] > stats_matheus['roi']:
        f.write(f'✅ Gustavo tem ROI {stats_gustavo["roi"]:.2f}% vs {stats_matheus["roi"]:.2f}% de Matheus\n')
    else:
        f.write(f'⚠️ Gustavo tem ROI {stats_gustavo["roi"]:.2f}% vs {stats_matheus["roi"]:.2f}% de Matheus\n')
    
    if stats_gustavo['stake_media'] > stats_matheus['stake_media']:
        f.write(f'✅ Gustavo aposta stakes maiores (R$ {stats_gustavo["stake_media"]:.2f} vs R$ {stats_matheus["stake_media"]:.2f})\n')
    else:
        f.write(f'⚠️ Gustavo aposta stakes menores (R$ {stats_gustavo["stake_media"]:.2f} vs R$ {stats_matheus["stake_media"]:.2f})\n')
    
    if stats_gustavo['ap_dia'] > stats_matheus['ap_dia']:
        f.write(f'✅ Gustavo faz mais apostas/dia ({stats_gustavo["ap_dia"]:.1f} vs {stats_matheus["ap_dia"]:.1f})\n')
    else:
        f.write(f'⚠️ Gustavo faz menos apostas/dia ({stats_gustavo["ap_dia"]:.1f} vs {stats_matheus["ap_dia"]:.1f})\n')
    
    # Melhores esportes de cada um
    f.write(f'\n--- Melhores esportes ---\n')
    g_esportes_sorted = sorted(stats_gustavo['esportes'].items(), key=lambda x: x[1]['roi'], reverse=True)
    m_esportes_sorted = sorted(stats_matheus['esportes'].items(), key=lambda x: x[1]['roi'], reverse=True)
    
    f.write('Gustavo: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in g_esportes_sorted[:3]]) + '\n')
    f.write('Matheus: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in m_esportes_sorted[:3]]) + '\n')
    
    # Piores esportes
    f.write(f'\n--- Piores esportes ---\n')
    f.write('Gustavo: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in g_esportes_sorted[-3:]]) + '\n')
    f.write('Matheus: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in m_esportes_sorted[-3:]]) + '\n')

print('Arquivo relatorio_gustavo_completo.txt gerado com sucesso.')
