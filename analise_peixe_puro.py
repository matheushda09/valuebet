import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

# Dados do Peixe Real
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

def load_peixe_only(filename, user_name):
    df = pd.read_csv(filename, sep=';', encoding='latin1', low_memory=False)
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
    
    # SO PEIXEESPERTO (incluindo nan)
    df['Tipster_fix'] = df['Tipster'].fillna('PeixeEsperto')
    df = df[df['Tipster_fix'] == 'PeixeEsperto'].copy()
    
    df['User'] = user_name
    return df

def analyze_peixe(df, user_name):
    df_conc = df[df['Estado'].isin(['Ganha', 'Perdida'])].copy()
    df_conc = df_conc.sort_values('Data_dt').reset_index(drop=True)
    
    total_ap = len(df_conc)
    total_vol = df_conc['Valor_num'].sum()
    total_luc = df_conc['Lucro_num'].sum()
    roi = total_luc / total_vol * 100 if total_vol > 0 else 0
    greens = len(df_conc[df_conc['Estado']=='Ganha'])
    reds = len(df_conc[df_conc['Estado']=='Perdida'])
    tx_acerto = greens / total_ap * 100 if total_ap > 0 else 0
    odd_media = df_conc['Odd_num'].mean()
    stake_media = df_conc['Valor_num'].mean()
    
    # Esportes
    esportes = {}
    for esp in df_conc['Esporte'].value_counts().index:
        df_e = df_conc[df_conc['Esporte'] == esp]
        vol = df_e['Valor_num'].sum()
        luc = df_e['Lucro_num'].sum()
        esportes[esp] = {
            'apostas': len(df_e), 'volume': vol, 'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
            'tx_acerto': len(df_e[df_e['Estado']=='Ganha']) / len(df_e) * 100,
            'odd_media': df_e['Odd_num'].mean(),
        }
    
    # Casas
    casas = {}
    for casa in df_conc['Casa de apostas'].value_counts().index:
        df_c = df_conc[df_conc['Casa de apostas'] == casa]
        vol = df_c['Valor_num'].sum()
        luc = df_c['Lucro_num'].sum()
        casas[casa] = {
            'apostas': len(df_c), 'volume': vol, 'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0,
            'tx_acerto': len(df_c[df_c['Estado']=='Ganha']) / len(df_c) * 100,
        }
    
    # Sequencias
    estados = df_conc['Estado'].tolist()
    def get_seqs(states):
        seqs = []
        cur = states[0] if states else None
        cnt = 0
        for s in states:
            if s == cur:
                cnt += 1
            else:
                seqs.append((cur, cnt))
                cur = s
                cnt = 1
        if cur: seqs.append((cur, cnt))
        return seqs
    
    seqs = get_seqs(estados)
    red_seqs = [l for s, l in seqs if s == 'Perdida']
    green_seqs = [l for s, l in seqs if s == 'Ganha']
    
    # Runs test
    binary = [1 if s == 'Ganha' else 0 for s in estados]
    n1, n2 = sum(binary), len(binary) - sum(binary)
    n = n1 + n2
    runs = 1
    for i in range(1, len(binary)):
        if binary[i] != binary[i-1]: runs += 1
    mu = (2 * n1 * n2) / n + 1
    sigma = np.sqrt((2 * n1 * n2 * (2 * n1 * n2 - n)) / (n**2 * (n - 1)))
    z_runs = (runs - mu) / sigma if sigma > 0 else 0
    
    # Tilt
    stakes = df_conc['Valor_num'].values
    est_arr = df_conc['Estado'].values
    sr = [stakes[i] for i in range(1, len(stakes)) if est_arr[i-1] == 'Perdida']
    sg = [stakes[i] for i in range(1, len(stakes)) if est_arr[i-1] == 'Ganha']
    
    # Horarios
    df_conc['Hora'] = df_conc['Data_dt'].dt.hour
    horarios = {}
    for h in sorted(df_conc['Hora'].dropna().unique()):
        df_h = df_conc[df_conc['Hora'] == h]
        vol = df_h['Valor_num'].sum()
        luc = df_h['Lucro_num'].sum()
        horarios[h] = {'apostas': len(df_h), 'volume': vol, 'lucro': luc, 'roi': luc / vol * 100 if vol > 0 else 0}
    
    # ROI por aposta
    df_conc['ROI_aposta'] = df_conc['Lucro_num'] / df_conc['Valor_num'] * 100
    
    # Stake percentis
    sp = {p: df_conc['Valor_num'].quantile(p/100) for p in [10, 25, 50, 75, 90, 95]}
    op = {p: df_conc['Odd_num'].quantile(p/100) for p in [10, 25, 50, 75, 90]}
    
    # Pendentes
    df_pend = df[df['Estado'] == 'Pendente']
    
    dias = (df_conc['Data_dt'].max() - df_conc['Data_dt'].min()).days + 1 if len(df_conc) > 0 else 0
    
    return {
        'user': user_name, 'total_ap': total_ap, 'total_vol': total_vol, 'total_luc': total_luc,
        'roi': roi, 'greens': greens, 'reds': reds, 'tx_acerto': tx_acerto,
        'odd_media': odd_media, 'stake_media': stake_media,
        'esportes': esportes, 'casas': casas,
        'maior_seq_red': max(red_seqs) if red_seqs else 0,
        'maior_seq_green': max(green_seqs) if green_seqs else 0,
        'media_seq_red': np.mean(red_seqs) if red_seqs else 0,
        'media_seq_green': np.mean(green_seqs) if green_seqs else 0,
        'z_runs': z_runs,
        'stake_apos_red': np.mean(sr) if sr else 0,
        'stake_apos_green': np.mean(sg) if sg else 0,
        'horarios': horarios,
        'roi_aposta_mean': df_conc['ROI_aposta'].mean(),
        'roi_aposta_median': df_conc['ROI_aposta'].median(),
        'roi_aposta_std': df_conc['ROI_aposta'].std(),
        'stake_p': sp, 'odd_p': op,
        'pendentes': len(df_pend), 'vol_pendentes': df_pend['Valor_num'].sum() if len(df_pend) > 0 else 0,
        'dias': dias, 'ap_dia': total_ap / max(dias, 1),
    }

df_g = load_peixe_only('Gustavo.csv', 'Gustavo')
df_m = load_peixe_only('Export_Bet-Analytix.csv', 'Matheus')

sg = analyze_peixe(df_g, 'Gustavo')
sm = analyze_peixe(df_m, 'Matheus')

with open('relatorio_peixe_puro.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('ANALISE PEIXEESPERTO PURO (sem Casebre) - GUSTAVO vs MATHEUS vs PEIXE REAL\n')
    f.write('='*100 + '\n')
    
    # 1. RESUMO
    f.write('\n1. RESUMO GERAL - SÓ PEIXEESPERTO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"Gustavo":>15} | {"Matheus":>15} | {"Peixe Real":>15}\n')
    f.write('-'*85 + '\n')
    f.write(f'{"Apostas":<25} | {sg["total_ap"]:>15} | {sm["total_ap"]:>15} | {16000:>15}\n')
    f.write(f'{"Volume Total":<25} | R$ {sg["total_vol"]:>11,.2f} | R$ {sm["total_vol"]:>11,.2f} | {"~581k (fut)":>15}\n')
    f.write(f'{"Lucro Total":<25} | R$ {sg["total_luc"]:>11,.2f} | R$ {sm["total_luc"]:>11,.2f} | R$ {"53.339 (fut)":>12}\n')
    f.write(f'{"ROI":<25} | {sg["roi"]:>14.2f}% | {sm["roi"]:>14.2f}% | {7.43:>14.2f}%\n')
    f.write(f'{"Taxa Acerto":<25} | {sg["tx_acerto"]:>14.2f}% | {sm["tx_acerto"]:>14.2f}% | {34.70:>14.2f}%\n')
    f.write(f'{"Odd Media":<25} | {sg["odd_media"]:>15.2f} | {sm["odd_media"]:>15.2f} | {"~3.5":>15}\n')
    f.write(f'{"Stake Media":<25} | R$ {sg["stake_media"]:>11.2f} | R$ {sm["stake_media"]:>11.2f} | R$ {52.45:>11.2f}\n')
    f.write(f'{"Apostas/Dia":<25} | {sg["ap_dia"]:>15.1f} | {sm["ap_dia"]:>15.1f} | {30.4:>15.1f}\n')
    f.write(f'{"Dias de dados":<25} | {sg["dias"]:>15} | {sm["dias"]:>15} | {365:>15}\n')
    f.write(f'{"Pendentes":<25} | {sg["pendentes"]:>15} | {sm["pendentes"]:>15} | {"N/A":>15}\n')
    f.write(f'{"Vol Pendentes":<25} | R$ {sg["vol_pendentes"]:>11,.2f} | R$ {sm["vol_pendentes"]:>11,.2f} | {"N/A":>15}\n')
    
    # 2. PEIXE COMPARATIVO DIRETO
    f.write('\n2. COMPARATIVO PEIXEESPERTO DIRETO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<20} | {"Gustavo":>12} | {"Matheus":>12} | {"Peixe Real":>12}\n')
    f.write('-'*65 + '\n')
    f.write(f'{"ROI":<20} | {sg["roi"]:>11.2f}% | {sm["roi"]:>11.2f}% | {7.43:>11.2f}%\n')
    f.write(f'{"Taxa Acerto":<20} | {sg["tx_acerto"]:>11.2f}% | {sm["tx_acerto"]:>11.2f}% | {34.70:>11.2f}%\n')
    f.write(f'{"Odd Media":<20} | {sg["odd_media"]:>12.2f} | {sm["odd_media"]:>12.2f} | {3.52:>12.2f}\n')
    f.write(f'{"Stake Media":<20} | R$ {sg["stake_media"]:>8.2f} | R$ {sm["stake_media"]:>8.2f} | R$ {52.45:>8.2f}\n')
    f.write(f'{"Apostas":<20} | {sg["total_ap"]:>12} | {sm["total_ap"]:>12} | {16000:>12}\n')
    
    # Distancia do Peixe
    f.write(f'\n--- Distancia do Peixe Real ---\n')
    f.write(f'  Gustavo: ROI {sg["roi"]:.2f}% vs Peixe 7.43% → gap {sg["roi"] - 7.43:+.2f}%\n')
    f.write(f'  Matheus: ROI {sm["roi"]:.2f}% vs Peixe 7.43% → gap {sm["roi"] - 7.43:+.2f}%\n')
    f.write(f'  Gustavo odd: {sg["odd_media"]:.2f} vs Peixe ~3.52 → gap {sg["odd_media"] - 3.52:+.2f}\n')
    f.write(f'  Matheus odd: {sm["odd_media"]:.2f} vs Peixe ~3.52 → gap {sm["odd_media"] - 3.52:+.2f}\n')
    
    # 3. ESPORTES
    f.write('\n3. DESEMPENHO POR ESPORTE (SÓ PEIXEESPERTO)\n')
    f.write('='*100 + '\n')
    f.write(f'{"Esporte":<18} | {"G Ap":>4} | {"G ROI":>7} | {"G Vol":>10} | {"M Ap":>4} | {"M ROI":>7} | {"M Vol":>10} | {"P ROI":>7}\n')
    f.write('-'*95 + '\n')
    
    esporte_map = {'Futebol': 'Futebol', 'Basquetebol': 'Basquete', 'Ténis': 'Ténis', 'Beisebol': 'Beisebol', 'MMA': 'MMA',
                   'Hóquei no gelo': 'Hóquei No Gelo', 'Futebol Americano': 'Futebol Americano', 'Vôlei': 'Vôlei',
                   'Esports': 'Esports', 'Dardos': 'Dardos'}
    
    todos = set(list(sg['esportes'].keys()) + list(sm['esportes'].keys()))
    for esp in sorted(todos):
        g = sg['esportes'].get(esp, {})
        m = sm['esportes'].get(esp, {})
        ep = esporte_map.get(esp, esp)
        p_roi = peixe_esportes.get(ep, {}).get('roi', None)
        
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        g_vol = g.get('volume', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        m_vol = m.get('volume', 0)
        
        f.write(f'{esp:<18} | {g_ap:>4} | {g_roi:>6.1f}% | R$ {g_vol:>7.2f} | {m_ap:>4} | {m_roi:>6.1f}% | R$ {m_vol:>7.2f} | {p_roi if p_roi else "N/A":>6}\n')
    
    # 4. CASAS
    f.write('\n4. DESEMPENHO POR CASA (SÓ PEIXEESPERTO)\n')
    f.write('='*100 + '\n')
    f.write(f'{"Casa":<20} | {"G Ap":>4} | {"G ROI":>7} | {"G Vol":>10} | {"M Ap":>4} | {"M ROI":>7} | {"M Vol":>10} | {"P ROI":>7}\n')
    f.write('-'*95 + '\n')
    
    todas_casas = set(list(sg['casas'].keys()) + list(sm['casas'].keys()))
    for casa in sorted(todas_casas):
        g = sg['casas'].get(casa, {})
        m = sm['casas'].get(casa, {})
        
        p_roi = None
        for cp, dados in peixe_casas.items():
            if casa.lower() in cp.lower() or cp.lower() in casa.lower():
                p_roi = dados['roi']
                break
        
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        g_vol = g.get('volume', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        m_vol = m.get('volume', 0)
        
        if g_ap >= 3 or m_ap >= 3:
            f.write(f'{casa:<20} | {g_ap:>4} | {g_roi:>6.1f}% | R$ {g_vol:>7.2f} | {m_ap:>4} | {m_roi:>6.1f}% | R$ {m_vol:>7.2f} | {p_roi if p_roi else "N/A":>6}\n')
    
    # 5. SEQUENCIAS E TILT
    f.write('\n5. COMPORTAMENTO E SEQUENCIAS\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<30} | {"Gustavo":>15} | {"Matheus":>15}\n')
    f.write('-'*70 + '\n')
    f.write(f'{"Maior seq Red":<30} | {sg["maior_seq_red"]:>15} | {sm["maior_seq_red"]:>15}\n')
    f.write(f'{"Maior seq Green":<30} | {sg["maior_seq_green"]:>15} | {sm["maior_seq_green"]:>15}\n')
    f.write(f'{"Media seq Red":<30} | {sg["media_seq_red"]:>15.2f} | {sm["media_seq_red"]:>15.2f}\n')
    f.write(f'{"Media seq Green":<30} | {sg["media_seq_green"]:>15.2f} | {sm["media_seq_green"]:>15.2f}\n')
    f.write(f'{"Runs Test Z":<30} | {sg["z_runs"]:>15.2f} | {sm["z_runs"]:>15.2f}\n')
    f.write(f'{"Stake apos Red":<30} | R$ {sg["stake_apos_red"]:>11.2f} | R$ {sm["stake_apos_red"]:>11.2f}\n')
    f.write(f'{"Stake apos Green":<30} | R$ {sg["stake_apos_green"]:>11.2f} | R$ {sm["stake_apos_green"]:>11.2f}\n')
    f.write(f'{"Stake media":<30} | R$ {sg["stake_media"]:>11.2f} | R$ {sm["stake_media"]:>11.2f}\n')
    
    for user, stats in [('Gustavo', sg), ('Matheus', sm)]:
        diff_red = stats['stake_apos_red'] - stats['stake_media']
        diff_green = stats['stake_apos_green'] - stats['stake_media']
        f.write(f'\n{user}:\n')
        if abs(diff_red) > stats['stake_media'] * 0.15:
            f.write(f'  {"AUMENTA" if diff_red > 0 else "DIMINUI"} stake em R$ {abs(diff_red):.2f} apos red (TILT)\n')
        else:
            f.write(f'  [OK] Stake estavel apos red (diff R$ {diff_red:.2f})\n')
        if abs(diff_green) > stats['stake_media'] * 0.15:
            f.write(f'  {"AUMENTA" if diff_green > 0 else "DIMINUI"} stake em R$ {abs(diff_green):.2f} apos green\n')
        else:
            f.write(f'  [OK] Stake estavel apos green (diff R$ {diff_green:.2f})\n')
    
    # 6. HORARIOS
    f.write('\n6. DESEMPENHO POR HORARIO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Hora":<6} | {"G Ap":>4} | {"G ROI":>7} | {"M Ap":>4} | {"M ROI":>7}\n')
    f.write('-'*45 + '\n')
    todas_horas = set(list(sg['horarios'].keys()) + list(sm['horarios'].keys()))
    for h in sorted(todas_horas):
        g = sg['horarios'].get(h, {})
        m = sm['horarios'].get(h, {})
        g_ap = g.get('apostas', 0)
        g_roi = g.get('roi', 0)
        m_ap = m.get('apostas', 0)
        m_roi = m.get('roi', 0)
        if g_ap >= 3 or m_ap >= 3:
            f.write(f'{h:02d}:00h | {g_ap:>4} | {g_roi:>6.1f}% | {m_ap:>4} | {m_roi:>6.1f}%\n')
    
    # 7. DISTRIBUICAO STAKE/ODD
    f.write('\n7. DISTRIBUICAO DE STAKES E ODDS\n')
    f.write('='*100 + '\n')
    f.write(f'{"Pct":<6} | {"G Stake":>10} | {"M Stake":>10} | {"G Odd":>8} | {"M Odd":>8}\n')
    f.write('-'*55 + '\n')
    for p in [10, 25, 50, 75, 90]:
        f.write(f'P{p:<4} | R$ {sg["stake_p"][p]:>7.2f} | R$ {sm["stake_p"][p]:>7.2f} | {sg["odd_p"][p]:>7.2f} | {sm["odd_p"][p]:>7.2f}\n')
    
    # 8. ROI POR APOSTA
    f.write('\n8. ROI POR APOSTA INDIVIDUAL\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"Gustavo":>15} | {"Matheus":>15}\n')
    f.write('-'*65 + '\n')
    f.write(f'{"ROI/aposta media":<25} | {sg["roi_aposta_mean"]:>14.2f}% | {sm["roi_aposta_mean"]:>14.2f}%\n')
    f.write(f'{"ROI/aposta mediana":<25} | {sg["roi_aposta_median"]:>14.2f}% | {sm["roi_aposta_median"]:>14.2f}%\n')
    f.write(f'{"Desvio padrao":<25} | {sg["roi_aposta_std"]:>14.2f}% | {sm["roi_aposta_std"]:>14.2f}%\n')
    
    # EV
    f.write(f'\n--- Modelo vs Peixe Real ---\n')
    for user, stats in [('Gustavo', sg), ('Matheus', sm)]:
        tx = stats['tx_acerto'] / 100
        odd = stats['odd_media']
        ev = tx * (odd - 1) - (1 - tx)
        f.write(f'{user} EV/unidade: {ev:.3f}x → ')
        if ev > 0.05: f.write('✅ Edge positivo (similar ao Peixe)\n')
        elif ev > 0: f.write('⚠️ Edge positivo, baixo\n')
        else: f.write('❌ Edge negativo\n')
    
    # 9. INSIGHTS
    f.write('\n9. INSIGHTS E RECOMENDACOES\n')
    f.write('='*100 + '\n')
    
    f.write('\n--- Gustavo vs Matheus (Peixe puro) ---\n')
    if sg['roi'] > sm['roi']:
        f.write(f'✅ Gustavo ROI {sg["roi"]:.2f}% vs Matheus {sm["roi"]:.2f}%\n')
    else:
        f.write(f'⚠️ Gustavo ROI {sg["roi"]:.2f}% vs Matheus {sm["roi"]:.2f}%\n')
    
    if sg['stake_media'] > sm['stake_media']:
        f.write(f'✅ Gustavo stake maior (R$ {sg["stake_media"]:.2f} vs R$ {sm["stake_media"]:.2f})\n')
    else:
        f.write(f'⚠️ Gustavo stake menor (R$ {sg["stake_media"]:.2f} vs R$ {sm["stake_media"]:.2f})\n')
    
    if sg['ap_dia'] > sm['ap_dia']:
        f.write(f'✅ Gustavo mais apostas/dia ({sg["ap_dia"]:.1f} vs {sm["ap_dia"]:.1f})\n')
    else:
        f.write(f'⚠️ Gustavo menos apostas/dia ({sg["ap_dia"]:.1f} vs {sm["ap_dia"]:.1f})\n')
    
    # Gap do Peixe
    f.write(f'\n--- Gap vs Peixe Real ---\n')
    gap_g = abs(sg['roi'] - 7.43)
    gap_m = abs(sm['roi'] - 7.43)
    if gap_g < gap_m:
        f.write(f'✅ Gustavo esta MAIS PROXIMO do Peixe (gap {gap_g:.2f}% vs {gap_m:.2f}%)\n')
    else:
        f.write(f'⚠️ Matheus esta mais proximo do Peixe (gap {gap_m:.2f}% vs {gap_g:.2f}%)\n')
    
    odd_gap_g = abs(sg['odd_media'] - 3.52)
    odd_gap_m = abs(sm['odd_media'] - 3.52)
    if odd_gap_g < odd_gap_m:
        f.write(f'✅ Gustavo odd mais proxima do Peixe ({sg["odd_media"]:.2f} vs {sm["odd_media"]:.2f})\n')
    else:
        f.write(f'⚠️ Matheus odd mais proxima do Peixe ({sm["odd_media"]:.2f} vs {sg["odd_media"]:.2f})\n')
    
    # Melhores/piores
    g_esp = sorted(sg['esportes'].items(), key=lambda x: x[1]['roi'], reverse=True)
    m_esp = sorted(sm['esportes'].items(), key=lambda x: x[1]['roi'], reverse=True)
    f.write('\nMelhores esportes Gustavo: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in g_esp[:3]]) + '\n')
    f.write('Melhores esportes Matheus: ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in m_esp[:3]]) + '\n')
    f.write('Piores esportes Gustavo:   ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in g_esp[-3:]]) + '\n')
    f.write('Piores esportes Matheus:   ' + ', '.join([f"{e} ({d['roi']:.1f}%)" for e, d in m_esp[-3:]]) + '\n')
    
    # Modelo assemelha Peixe?
    f.write(f'\n10. MODELO SE ASSEMELHA AO PEIXE?\n')
    f.write('='*100 + '\n')
    f.write(f'Critério          | Gustavo          | Matheus          | Peixe\n')
    f.write('-'*70 + '\n')
    f.write(f'ROI próximo       | {sg["roi"]:.1f}% (gap {sg["roi"]-7.43:+.1f}%)  | {sm["roi"]:.1f}% (gap {sm["roi"]-7.43:+.1f}%)  | 7.43%\n')
    f.write(f'TxAcerto próxima  | {sg["tx_acerto"]:.1f}% (gap {sg["tx_acerto"]-34.70:+.1f}%) | {sm["tx_acerto"]:.1f}% (gap {sm["tx_acerto"]-34.70:+.1f}%) | 34.70%\n')
    f.write(f'Stake próxima     | R$ {sg["stake_media"]:.2f} (gap {sg["stake_media"]-52.45:+.2f}) | R$ {sm["stake_media"]:.2f} (gap {sm["stake_media"]-52.45:+.2f}) | R$ 52.45\n')
    f.write(f'Odd próxima       | {sg["odd_media"]:.2f} (gap {sg["odd_media"]-3.52:+.2f})   | {sm["odd_media"]:.2f} (gap {sm["odd_media"]-3.52:+.2f})   | ~3.52\n')
    f.write(f'EV positivo       | {"SIM ✅" if sg["tx_acerto"]/100 * (sg["odd_media"]-1) - (1-sg["tx_acerto"]/100) > 0 else "NAO"}          | {"SIM ✅" if sm["tx_acerto"]/100 * (sm["odd_media"]-1) - (1-sm["tx_acerto"]/100) > 0 else "NAO"}          | SIM\n')
    
    # Score
    score_g = 0
    score_m = 0
    if abs(sg['roi'] - 7.43) < abs(sm['roi'] - 7.43): score_g += 1
    else: score_m += 1
    if abs(sg['tx_acerto'] - 34.70) < abs(sm['tx_acerto'] - 34.70): score_g += 1
    else: score_m += 1
    if abs(sg['stake_media'] - 52.45) < abs(sm['stake_media'] - 52.45): score_g += 1
    else: score_m += 1
    if abs(sg['odd_media'] - 3.52) < abs(sm['odd_media'] - 3.52): score_g += 1
    else: score_m += 1
    
    f.write(f'\nSCORE (quem mais se assemelha ao Peixe):\n')
    f.write(f'  Gustavo: {score_g}/4 critérios\n')
    f.write(f'  Matheus: {score_m}/4 critérios\n')
    f.write(f'\nVEREDICTO: {"Gustavo" if score_g > score_m else "Matheus"} tem o modelo MAIS PROXIMO do Peixe Real.\n')

print('Arquivo relatorio_peixe_puro.txt gerado com sucesso.')
