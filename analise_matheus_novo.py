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
    'Basquete': {'apostas': 2383, 'roi': 0.98, 'txac': 33.91},
    'Hóquei No Gelo': {'apostas': 376, 'roi': -3.46, 'txac': 23.66},
}

peixe_casas = {
    'Superbet': {'roi': 8.88}, 'Betano': {'roi': 9.71}, 'Sportingbet': {'roi': 11.65},
    'Bet365': {'roi': 22.37}, 'Esportiva': {'roi': 8.89}, 'Betnacional': {'roi': 8.74},
    'Novibet': {'roi': 2.06}, 'Esportes Da Sorte': {'roi': 0.61},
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
    df['Tipster_fix'] = df['Tipster'].fillna('PeixeEsperto')
    df = df[df['Tipster_fix'] == 'PeixeEsperto'].copy()
    df['Dia'] = df['Data_dt'].dt.date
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
    
    esportes = {}
    for esp in df_conc['Esporte'].value_counts().index:
        df_e = df_conc[df_conc['Esporte'] == esp]
        vol = df_e['Valor_num'].sum()
        luc = df_e['Lucro_num'].sum()
        esportes[esp] = {'apostas': len(df_e), 'volume': vol, 'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0, 'tx_acerto': len(df_e[df_e['Estado']=='Ganha']) / len(df_e) * 100}
    
    casas = {}
    for casa in df_conc['Casa de apostas'].value_counts().index:
        df_c = df_conc[df_conc['Casa de apostas'] == casa]
        vol = df_c['Valor_num'].sum()
        luc = df_c['Lucro_num'].sum()
        casas[casa] = {'apostas': len(df_c), 'volume': vol, 'lucro': luc,
            'roi': luc / vol * 100 if vol > 0 else 0}
    
    # Sequencias
    estados = df_conc['Estado'].tolist()
    def get_seqs(states):
        seqs = []; cur = states[0] if states else None; cnt = 0
        for s in states:
            if s == cur: cnt += 1
            else: seqs.append((cur, cnt)); cur = s; cnt = 1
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
    
    # Por dia
    dias_stats = {}
    for dia in sorted(df_conc['Dia'].unique()):
        df_d = df_conc[df_conc['Dia'] == dia]
        vol = df_d['Valor_num'].sum()
        luc = df_d['Lucro_num'].sum()
        dias_stats[dia] = {'apostas': len(df_d), 'volume': vol, 'lucro': luc, 'roi': luc / vol * 100 if vol > 0 else 0, 'greens': len(df_d[df_d['Estado']=='Ganha'])}
    
    # EV
    ev = (tx_acerto/100) * (odd_media - 1) - (1 - tx_acerto/100)
    
    dias = (df_conc['Data_dt'].max() - df_conc['Data_dt'].min()).days + 1 if len(df_conc) > 0 else 0
    
    return {
        'user': user_name, 'total_ap': total_ap, 'total_vol': total_vol, 'total_luc': total_luc,
        'roi': roi, 'greens': greens, 'reds': reds, 'tx_acerto': tx_acerto,
        'odd_media': odd_media, 'stake_media': stake_media,
        'esportes': esportes, 'casas': casas,
        'maior_seq_red': max(red_seqs) if red_seqs else 0, 'maior_seq_green': max(green_seqs) if green_seqs else 0,
        'media_seq_red': np.mean(red_seqs) if red_seqs else 0, 'media_seq_green': np.mean(green_seqs) if green_seqs else 0,
        'z_runs': z_runs, 'stake_apos_red': np.mean(sr) if sr else 0, 'stake_apos_green': np.mean(sg) if sg else 0,
        'dias_stats': dias_stats, 'ev': ev, 'dias': dias, 'ap_dia': total_ap / max(dias, 1),
        'pendentes': len(df[df['Estado'] == 'Pendente']),
        'vol_pendentes': df[df['Estado'] == 'Pendente']['Valor_num'].sum() if len(df[df['Estado'] == 'Pendente']) > 0 else 0,
    }

# Carregar todos
df_m_velho = load_peixe_only('Export_Bet-Analytix.csv', 'Matheus_Velho')
df_m_novo = load_peixe_only('Export_Bet-Analytix (1).csv', 'Matheus_Novo')
df_g = load_peixe_only('Gustavo.csv', 'Gustavo')

s_m_velho = analyze_peixe(df_m_velho, 'Matheus_Velho')
s_m_novo = analyze_peixe(df_m_novo, 'Matheus_Novo')
s_g = analyze_peixe(df_g, 'Gustavo')

with open('relatorio_matheus_novo.txt', 'w', encoding='utf-8') as f:
    f.write('='*100 + '\n')
    f.write('ANALISE: MATHEUS NOVO (2 DIAS DEPOIS) vs VELHO vs GUSTAVO vs PEIXE REAL\n')
    f.write('='*100 + '\n')
    
    # 1. RESUMO GERAL
    f.write('\n1. RESUMO GERAL - SÓ PEIXEESPERTO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"M Velho":>12} | {"M Novo":>12} | {"Gustavo":>12} | {"Peixe":>12}\n')
    f.write('-'*85 + '\n')
    f.write(f'{"Apostas":<25} | {s_m_velho["total_ap"]:>12} | {s_m_novo["total_ap"]:>12} | {s_g["total_ap"]:>12} | {16000:>12}\n')
    f.write(f'{"Volume":<25} | R$ {s_m_velho["total_vol"]:>8,.2f} | R$ {s_m_novo["total_vol"]:>8,.2f} | R$ {s_g["total_vol"]:>8,.2f} | {"~581k":>12}\n')
    f.write(f'{"Lucro":<25} | R$ {s_m_velho["total_luc"]:>8,.2f} | R$ {s_m_novo["total_luc"]:>8,.2f} | R$ {s_g["total_luc"]:>8,.2f} | {"~53k":>12}\n')
    f.write(f'{"ROI":<25} | {s_m_velho["roi"]:>11.2f}% | {s_m_novo["roi"]:>11.2f}% | {s_g["roi"]:>11.2f}% | {7.43:>11.2f}%\n')
    f.write(f'{"Tx Acerto":<25} | {s_m_velho["tx_acerto"]:>11.2f}% | {s_m_novo["tx_acerto"]:>11.2f}% | {s_g["tx_acerto"]:>11.2f}% | {34.70:>11.2f}%\n')
    f.write(f'{"Odd Media":<25} | {s_m_velho["odd_media"]:>12.2f} | {s_m_novo["odd_media"]:>12.2f} | {s_g["odd_media"]:>12.2f} | {"~3.5":>12}\n')
    f.write(f'{"Stake Media":<25} | R$ {s_m_velho["stake_media"]:>8.2f} | R$ {s_m_novo["stake_media"]:>8.2f} | R$ {s_g["stake_media"]:>8.2f} | R$ {52.45:>8.2f}\n')
    f.write(f'{"Apostas/Dia":<25} | {s_m_velho["ap_dia"]:>12.1f} | {s_m_novo["ap_dia"]:>12.1f} | {s_g["ap_dia"]:>12.1f} | {30.4:>12.1f}\n')
    f.write(f'{"Dias":<25} | {s_m_velho["dias"]:>12} | {s_m_novo["dias"]:>12} | {s_g["dias"]:>12} | {365:>12}\n')
    f.write(f'{"Pendentes":<25} | {s_m_velho["pendentes"]:>12} | {s_m_novo["pendentes"]:>12} | {s_g["pendentes"]:>12} | {"N/A":>12}\n')
    f.write(f'{"Vol Pendentes":<25} | R$ {s_m_velho["vol_pendentes"]:>8,.2f} | R$ {s_m_novo["vol_pendentes"]:>8,.2f} | R$ {s_g["vol_pendentes"]:>8,.2f} | {"N/A":>12}\n')
    
    # 2. EVOLUCAO MATHEUS
    f.write('\n2. EVOLUCAO DO MATHEUS (V1 vs V2 - 2 dias depois)\n')
    f.write('='*100 + '\n')
    
    delta_ap = s_m_novo['total_ap'] - s_m_velho['total_ap']
    delta_vol = s_m_novo['total_vol'] - s_m_velho['total_vol']
    delta_luc = s_m_novo['total_luc'] - s_m_velho['total_luc']
    delta_roi = s_m_novo['roi'] - s_m_velho['roi']
    
    f.write(f'\nDiferenca em 2 dias:\n')
    f.write(f'  Novas apostas: {delta_ap}\n')
    f.write(f'  Novo volume: R$ {delta_vol:,.2f}\n')
    f.write(f'  Novo lucro: R$ {delta_luc:+.2f}\n')
    f.write(f'  Mudanca ROI: {delta_roi:+.2f}%\n')
    f.write(f'  Mudanca stake: R$ {s_m_novo["stake_media"] - s_m_velho["stake_media"]:+.2f}\n')
    f.write(f'  Mudanca odd: {s_m_novo["odd_media"] - s_m_velho["odd_media"]:+.2f}\n')
    
    if delta_luc > 0:
        f.write(f'\n  ✅ Lucro AUMENTOU em R$ {delta_luc:.2f}\n')
    else:
        f.write(f'\n  ❌ Lucro DIMINUIU em R$ {abs(delta_luc):.2f}\n')
    
    if s_m_novo['roi'] > s_m_velho['roi']:
        f.write(f'  ✅ ROI MELHOROU de {s_m_velho["roi"]:.2f}% para {s_m_novo["roi"]:.2f}%\n')
    else:
        f.write(f'  ⚠️ ROI PIOROU de {s_m_velho["roi"]:.2f}% para {s_m_novo["roi"]:.2f}%\n')
    
    # 3. POR DIA - DETALHAMENTO
    f.write('\n3. DESEMPENHO POR DIA - MATHEUS NOVO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Dia":<12} | Ap | Volume | Lucro | ROI | TxAc\n')
    f.write('-'*55 + '\n')
    for dia, d in sorted(s_m_novo['dias_stats'].items()):
        f.write(f'{str(dia):<12} | {d["apostas"]:>3} | R$ {d["volume"]:>7.2f} | R$ {d["lucro"]:>7.2f} | {d["roi"]:>5.1f}% | {d["greens"]/d["apostas"]*100 if d["apostas"] > 0 else 0:>4.1f}%\n')
    
    # Comparar dias
    if len(s_m_novo['dias_stats']) >= 2:
        dias_list = sorted(s_m_novo['dias_stats'].items())
        f.write(f'\n--- Comparacao primeiro vs ultimo dia ---\n')
        f.write(f'  Primeiro dia: {dias_list[0][1]["apostas"]} apostas, ROI {dias_list[0][1]["roi"]:.1f}%\n')
        f.write(f'  Ultimo dia:   {dias_list[-1][1]["apostas"]} apostas, ROI {dias_list[-1][1]["roi"]:.1f}%\n')
    
    # 4. SORTE OU NORMAL?
    f.write('\n4. FOI SORTE OU NORMAL? (Analise estatistica)\n')
    f.write('='*100 + '\n')
    
    # Novas apostas - usar chave composta Data+Valor+Lucro+Estado
    df_m_velho['key'] = df_m_velho['Data'].astype(str) + '_' + df_m_velho['Valor_num'].astype(str) + '_' + df_m_velho['Lucro_num'].astype(str) + '_' + df_m_velho['Estado'].astype(str)
    df_m_novo['key'] = df_m_novo['Data'].astype(str) + '_' + df_m_novo['Valor_num'].astype(str) + '_' + df_m_novo['Lucro_num'].astype(str) + '_' + df_m_novo['Estado'].astype(str)
    df_apenas_novas = df_m_novo[~df_m_novo['key'].isin(df_m_velho['key'])].copy()
    
    if len(df_apenas_novas) > 0:
        df_novas_conc = df_apenas_novas[df_apenas_novas['Estado'].isin(['Ganha', 'Perdida'])].copy()
        if len(df_novas_conc) > 0:
            luc_novas = df_novas_conc['Lucro_num'].sum()
            vol_novas = df_novas_conc['Valor_num'].sum()
            roi_novas = luc_novas / vol_novas * 100 if vol_novas > 0 else 0
            ap_novas = len(df_novas_conc)
            greens_novas = len(df_novas_conc[df_novas_conc['Estado']=='Ganha'])
            tx_novas = greens_novas / ap_novas * 100
            
            f.write(f'\n  Novas apostas (2 dias): {ap_novas}\n')
            f.write(f'  Volume novo: R$ {vol_novas:,.2f}\n')
            f.write(f'  Lucro novo: R$ {luc_novas:+.2f}\n')
            f.write(f'  ROI novo: {roi_novas:.2f}%\n')
            f.write(f'  Taxa acerto novo: {tx_novas:.1f}%\n')
            
            # Comparar com amostra antiga
            roi_velho = s_m_velho['roi']
            f.write(f'\n  ROI amostra antiga: {roi_velho:.2f}%\n')
            f.write(f'  ROI novas apostas:  {roi_novas:.2f}%\n')
            
            if roi_novas > roi_velho + 10:
                f.write(f'\n  ⚠️ As novas apostas tiveram ROI MUITO MAIOR que a media.\n')
                f.write(f'     Isso sugere VARIACAO POSITIVA (sorte) nos ultimos 2 dias.\n')
            elif roi_novas < roi_velho - 10:
                f.write(f'\n  ⚠️ As novas apostas tiveram ROI MUITO MENOR que a media.\n')
                f.write(f'     Isso sugere VARIACAO NEGATIVA (azar) nos ultimos 2 dias.\n')
            else:
                f.write(f'\n  ✅ As novas apostas tiveram ROI CONDIZENTE com a media.\n')
                f.write(f'     Nao houve sorte/azar anormal nos ultimos 2 dias.\n')
    
    # 5. GUSTAVO vs MATHEUS NOVO
    f.write('\n5. MATHEUS NOVO vs GUSTAVO (DIRETO)\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<25} | {"M Novo":>12} | {"Gustavo":>12} | {"Diferenca":>12}\n')
    f.write('-'*75 + '\n')
    f.write(f'{"ROI":<25} | {s_m_novo["roi"]:>11.2f}% | {s_g["roi"]:>11.2f}% | {s_m_novo["roi"] - s_g["roi"]:>+11.2f}%\n')
    f.write(f'{"Tx Acerto":<25} | {s_m_novo["tx_acerto"]:>11.2f}% | {s_g["tx_acerto"]:>11.2f}% | {s_m_novo["tx_acerto"] - s_g["tx_acerto"]:>+11.2f}%\n')
    f.write(f'{"Odd Media":<25} | {s_m_novo["odd_media"]:>12.2f} | {s_g["odd_media"]:>12.2f} | {s_m_novo["odd_media"] - s_g["odd_media"]:>+12.2f}\n')
    f.write(f'{"Stake Media":<25} | R$ {s_m_novo["stake_media"]:>8.2f} | R$ {s_g["stake_media"]:>8.2f} | R$ {s_m_novo["stake_media"] - s_g["stake_media"]:>+8.2f}\n')
    f.write(f'{"Apostas":<25} | {s_m_novo["total_ap"]:>12} | {s_g["total_ap"]:>12} | {s_m_novo["total_ap"] - s_g["total_ap"]:>+12}\n')
    f.write(f'{"Volume":<25} | R$ {s_m_novo["total_vol"]:>8,.2f} | R$ {s_g["total_vol"]:>8,.2f} | R$ {s_m_novo["total_vol"] - s_g["total_vol"]:>+8,.2f}\n')
    f.write(f'{"Lucro":<25} | R$ {s_m_novo["total_luc"]:>8,.2f} | R$ {s_g["total_luc"]:>8,.2f} | R$ {s_m_novo["total_luc"] - s_g["total_luc"]:>+8,.2f}\n')
    
    # 6. ESPORTES
    f.write('\n6. ESPORTES - MATHEUS NOVO vs GUSTAVO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Esporte":<18} | MN Ap | MN ROI | MN Vol | G Ap | G ROI | G Vol | P ROI\n')
    f.write('-'*95 + '\n')
    todos = set(list(s_m_novo['esportes'].keys()) + list(s_g['esportes'].keys()))
    for esp in sorted(todos):
        mn = s_m_novo['esportes'].get(esp, {})
        g = s_g['esportes'].get(esp, {})
        ep = {'Futebol':'Futebol','Basquetebol':'Basquete','Ténis':'Ténis','Beisebol':'Beisebol','MMA':'MMA','Hóquei no gelo':'Hóquei No Gelo'}
        p_roi = peixe_esportes.get(ep.get(esp, esp), {}).get('roi', None)
        f.write(f'{esp:<18} | {mn.get("apostas",0):>5} | {mn.get("roi",0):>6.1f}% | R$ {mn.get("volume",0):>7.2f} | {g.get("apostas",0):>4} | {g.get("roi",0):>6.1f}% | R$ {g.get("volume",0):>7.2f} | {p_roi if p_roi else "N/A":>6}\n')
    
    # 7. CASAS
    f.write('\n7. CASAS - MATHEUS NOVO vs GUSTAVO\n')
    f.write('='*100 + '\n')
    f.write(f'{"Casa":<20} | MN Ap | MN ROI | G Ap | G ROI | P ROI\n')
    f.write('-'*75 + '\n')
    todas_casas = set(list(s_m_novo['casas'].keys()) + list(s_g['casas'].keys()))
    for casa in sorted(todas_casas):
        mn = s_m_novo['casas'].get(casa, {})
        g = s_g['casas'].get(casa, {})
        p_roi = None
        for cp, dados in peixe_casas.items():
            if casa.lower() in cp.lower() or cp.lower() in casa.lower():
                p_roi = dados['roi']; break
        if mn.get('apostas',0) >= 3 or g.get('apostas',0) >= 3:
            f.write(f'{casa:<20} | {mn.get("apostas",0):>5} | {mn.get("roi",0):>6.1f}% | {g.get("apostas",0):>4} | {g.get("roi",0):>6.1f}% | {p_roi if p_roi else "N/A":>6}\n')
    
    # 8. COMPORTAMENTO
    f.write('\n8. COMPORTAMENTO E SEQUENCIAS\n')
    f.write('='*100 + '\n')
    f.write(f'{"Metrica":<30} | M Velho | M Novo | Gustavo\n')
    f.write('-'*65 + '\n')
    f.write(f'{"Maior seq Red":<30} | {s_m_velho["maior_seq_red"]:>7} | {s_m_novo["maior_seq_red"]:>6} | {s_g["maior_seq_red"]:>7}\n')
    f.write(f'{"Maior seq Green":<30} | {s_m_velho["maior_seq_green"]:>7} | {s_m_novo["maior_seq_green"]:>6} | {s_g["maior_seq_green"]:>7}\n')
    f.write(f'{"Runs Test Z":<30} | {s_m_velho["z_runs"]:>7.2f} | {s_m_novo["z_runs"]:>6.2f} | {s_g["z_runs"]:>7.2f}\n')
    f.write(f'{"Stake apos Red":<30} | R$ {s_m_velho["stake_apos_red"]:>5.2f} | R$ {s_m_novo["stake_apos_red"]:>4.2f} | R$ {s_g["stake_apos_red"]:>5.2f}\n')
    f.write(f'{"Stake apos Green":<30} | R$ {s_m_velho["stake_apos_green"]:>5.2f} | R$ {s_m_novo["stake_apos_green"]:>4.2f} | R$ {s_g["stake_apos_green"]:>5.2f}\n')
    f.write(f'{"EV/unidade":<30} | {s_m_velho["ev"]:>7.3f} | {s_m_novo["ev"]:>6.3f} | {s_g["ev"]:>7.3f}\n')
    
    # 9. CONCLUSAO
    f.write('\n9. CONCLUSAO - MATHEUS NOVO: SORTE OU NORMAL?\n')
    f.write('='*100 + '\n')
    
    f.write(f'\n📊 EVOLUCAO MATHEUS:\n')
    f.write(f'  Lucro: R$ {s_m_velho["total_luc"]:.2f} → R$ {s_m_novo["total_luc"]:.2f} (Δ R$ {delta_luc:+.2f})\n')
    f.write(f'  ROI: {s_m_velho["roi"]:.2f}% → {s_m_novo["roi"]:.2f}%\n')
    f.write(f'  Apostas: {s_m_velho["total_ap"]} → {s_m_novo["total_ap"]} (+{delta_ap})\n')
    f.write(f'  Dias: {s_m_velho["dias"]} → {s_m_novo["dias"]}\n')
    
    f.write(f'\n📊 COMPARATIVO COM GUSTAVO:\n')
    f.write(f'  Matheus ROI: {s_m_novo["roi"]:.2f}% vs Gustavo {s_g["roi"]:.2f}%\n')
    f.write(f'  Matheus Stake: R$ {s_m_novo["stake_media"]:.2f} vs Gustavo R$ {s_g["stake_media"]:.2f}\n')
    f.write(f'  Matheus Apostas: {s_m_novo["total_ap"]} vs Gustavo {s_g["total_ap"]}\n')
    
    if s_m_novo['roi'] > s_g['roi']:
        f.write(f'\n  ✅ Matheus NOVO tem ROI MAIOR que Gustavo!\n')
    else:
        f.write(f'\n  ⚠️ Matheus NOVO tem ROI MENOR que Gustavo.\n')
    
    if s_m_novo['stake_media'] > s_g['stake_media']:
        f.write(f'  ✅ Matheus NOVO aposta stakes MAIORES que Gustavo.\n')
    else:
        f.write(f'  ⚠️ Matheus NOVO aposta stakes MENORES que Gustavo.\n')
    
    # Distancia do Peixe
    gap_m_novo = abs(s_m_novo['roi'] - 7.43)
    gap_m_velho = abs(s_m_velho['roi'] - 7.43)
    gap_g = abs(s_g['roi'] - 7.43)
    
    f.write(f'\n📊 DISTANCIA DO PEIXE REAL:\n')
    f.write(f'  M Velho: gap {gap_m_velho:.2f}%\n')
    f.write(f'  M Novo:  gap {gap_m_novo:.2f}%\n')
    f.write(f'  Gustavo: gap {gap_g:.2f}%\n')
    
    if gap_m_novo < gap_m_velho and gap_m_novo < gap_g:
        f.write(f'\n  ✅ Matheus NOVO esta MAIS PROXIMO do Peixe que todos!\n')
    elif gap_m_novo < gap_g:
        f.write(f'\n  ✅ Matheus NOVO esta mais proximo do Peixe que Gustavo.\n')
    elif gap_m_novo < gap_m_velho:
        f.write(f'\n  ✅ Matheus NOVO melhorou em relacao a versao anterior.\n')
    else:
        f.write(f'\n  ⚠️ Matheus NOVO se afastou do Peixe com as novas apostas.\n')
    
    # Veredicto sorte
    f.write(f'\n🎯 VEREDICTO FINAL:\n')
    if roi_novas > 20 and delta_luc > 200:
        f.write(f'  Os ultimos 2 dias parecem ter sido SORTE (ROI {roi_novas:.1f}% nas novas apostas).\n')
        f.write(f'  Prepare-se para regressao ao normal (~7-9% ROI).\n')
    elif roi_novas < -10:
        f.write(f'  Os ultimos 2 dias foram AZAR (ROI {roi_novas:.1f}% nas novas apostas).\n')
        f.write(f'  Nao mude nada, a longo prazo normaliza.\n')
    else:
        f.write(f'  Os ultimos 2 dias foram NORMAIS (ROI {roi_novas:.1f}% nas novas apostas).\n')
        f.write(f'  Dentro da variacao esperada.\n')

print('Arquivo relatorio_matheus_novo.txt gerado com sucesso.')
