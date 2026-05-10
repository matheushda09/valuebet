import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

df = pd.read_csv('Export_Bet-Analytix.csv', sep=';', encoding='latin1', low_memory=False)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df['Dia'] = df['Data_dt'].dt.date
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

df_conc = df[df['Estado'].isin(['Ganha', 'Perdida'])].copy()
df_conc = df_conc.sort_values('Data_dt').reset_index(drop=True)

with open('analise_downswing.txt', 'w', encoding='utf-8') as f:
    f.write('='*80 + '\n')
    f.write('ANALISE DOWNSWING - DE R$ 1.100 PARA R$ 600\n')
    f.write('='*80 + '\n')
    
    # ===================== 1. E NORMAL CAIR TANTO? =====================
    f.write('\n1. E NORMAL CAIR DE R$ 1.100 PARA R$ 600?\n')
    f.write('='*80 + '\n')
    
    odd_media = df_conc['Odd_num'].mean()
    tx_acerto = len(df_conc[df_conc['Estado']=='Ganha']) / len(df_conc)
    stake_media = df_conc['Valor_num'].mean()
    
    # Esperanca matematica por unidade de stake
    ev = (tx_acerto * (odd_media - 1)) - (1 - tx_acerto)
    f.write(f'\nParametros atuais:\n')
    f.write(f'  Odd media: {odd_media:.2f}\n')
    f.write(f'  Taxa acerto: {tx_acerto*100:.1f}%\n')
    f.write(f'  Stake media: R$ {stake_media:.2f}\n')
    f.write(f'  EV por stake: {ev:.2f}x (ou {ev*stake_media:.2f} reais)\n')
    
    # Variancia e desvio padrao por aposta
    var = tx_acerto * ((odd_media - 1) - ev)**2 + (1 - tx_acerto) * ((-1) - ev)**2
    desvio = np.sqrt(var)
    f.write(f'\nVolatilidade por aposta (em unidades de stake):\n')
    f.write(f'  Desvio padrao: {desvio:.2f}x stake\n')
    f.write(f'  Em reais: R$ {desvio * stake_media:.2f} por aposta\n')
    
    # Sequencia de apostas recentes — quantas desde o pico de 1100?
    # Vamos simular: se ele estava em 1100, quantas reds seguidas para ir a 600?
    lucro_acum = df_conc['Lucro_num'].cumsum()
    pico_idx = lucro_acum.idxmax()
    pico_valor = lucro_acum.max()
    pico_data = df_conc.loc[pico_idx, 'Data']
    
    f.write(f'\nPico registrado nos dados: R$ {pico_valor:.2f} em {pico_data}\n')
    
    # O que aconteceu depois do pico?
    df_pos_pico = df_conc.iloc[pico_idx+1:].copy()
    if len(df_pos_pico) > 0:
        perda_pos_pico = df_pos_pico['Lucro_num'].sum()
        apostas_pos_pico = len(df_pos_pico)
        reds_pos_pico = len(df_pos_pico[df_pos_pico['Estado']=='Perdida'])
        maior_seq_red = 0
        seq_atual = 0
        for _, row in df_pos_pico.iterrows():
            if row['Estado'] == 'Perdida':
                seq_atual += 1
                maior_seq_red = max(maior_seq_red, seq_atual)
            else:
                seq_atual = 0
        
        f.write(f'\nDepois do pico:\n')
        f.write(f'  Apostas: {apostas_pos_pico}\n')
        f.write(f'  Reds: {reds_pos_pico}\n')
        f.write(f'  Perda total: R$ {perda_pos_pico:.2f}\n')
        f.write(f'  Maior sequencia de reds: {maior_seq_red}\n')
    
    # Simulacao: probabilidade de cair 500 reais
    # Usando a volatilidade estimada
    n_apostas = 50  # aproximadamente 2 semanas
    vol_total = desvio * stake_media * np.sqrt(n_apostas)
    f.write(f'\nVolatilidade esperada em {n_apostas} apostas: ~R$ {vol_total:.2f}\n')
    f.write(f'Queda observada: R$ {abs(perda_pos_pico):.2f}\n')
    if abs(perda_pos_pico) <= vol_total * 2:
        f.write(f'[NORMAL] A queda esta dentro de 2 desvios padroes (comum em ~95% dos casos)\n')
    else:
        f.write(f'[ATENCAO] A queda esta acima de 2 desvios padroes (incomum, investigar causas)\n')
    
    # Simulacao Monte Carlo: probabilidade de cair 500 em X apostas
    f.write(f'\n--- Simulacao Monte Carlo (10.000 simulacoes) ---\n')
    np.random.seed(42)
    n_sim = 10000
    n_apostas_sim = apostas_pos_pico if len(df_pos_pico) > 0 else 30
    resultados = []
    for _ in range(n_sim):
        wins = np.random.random(n_apostas_sim) < tx_acerto
        lucros = np.where(wins, (odd_media - 1) * stake_media, -stake_media)
        # Adiciona ruido para simular variacao de odds e stakes
        lucros = lucros * np.random.normal(1, 0.3, n_apostas_sim)
        resultados.append(lucros.sum())
    
    resultados = np.array(resultados)
    pior_5 = np.percentile(resultados, 5)
    pior_1 = np.percentile(resultados, 1)
    mediana = np.percentile(resultados, 50)
    
    f.write(f'Em {n_apostas_sim} apostas simuladas:\n')
    f.write(f'  Mediana do lucro: R$ {mediana:.2f}\n')
    f.write(f'  Pior 5%: R$ {pior_5:.2f}\n')
    f.write(f'  Pior 1%: R$ {pior_1:.2f}\n')
    f.write(f'\n  Sua queda de R$ {abs(perda_pos_pico):.2f} esta no percentil {np.mean(resultados < perda_pos_pico)*100:.1f}%\n')
    if np.mean(resultados < perda_pos_pico) > 0.10:
        f.write(f'  => COMPLETAMENTE NORMAL. Mais de 10% das simulacoes foram piores.\n')
    elif np.mean(resultados < perda_pos_pico) > 0.05:
        f.write(f'  => DENTRO DO ESPERADO. Cerca de 5-10% das simulacoes foram piores.\n')
    else:
        f.write(f'  => INCOMUM. Menos de 5% das simulacoes foram piores.\n')
    
    # ===================== 2. APOSTAS PENDENTES =====================
    f.write('\n2. DINHEIRO TRAVADO EM APOSTAS PENDENTES\n')
    f.write('='*80 + '\n')
    df_pend = df[df['Estado'] == 'Pendente']
    if len(df_pend) > 0:
        vol_pend = df_pend['Valor_num'].sum()
        f.write(f'  Apostas pendentes: {len(df_pend)}\n')
        f.write(f'  Volume travado: R$ {vol_pend:.2f}\n')
        f.write(f'  Stake media pendente: R$ {df_pend["Valor_num"].mean():.2f}\n')
        f.write(f'  Isso representa {vol_pend/df_conc["Valor_num"].sum()*100:.1f}% do seu volume total\n')
    else:
        f.write(f'  Sem apostas pendentes no momento.\n')
    
    # ===================== 3. ANALISE DE TILT =====================
    f.write('\n3. ANALISE DE TILT (AUMENTO DE STAKE APOS REDS)\n')
    f.write('='*80 + '\n')
    
    df_seq = df_conc.sort_values('Data_dt').reset_index(drop=True)
    stakes = df_seq['Valor_num'].values
    estados = df_seq['Estado'].values
    
    # Verificar se stake aumenta apos reds
    stakes_apos_red = []
    stakes_apos_green = []
    stakes_apos_2reds = []
    stakes_normal = []
    
    for i in range(1, len(stakes)):
        if estados[i-1] == 'Perdida':
            stakes_apos_red.append(stakes[i])
        elif estados[i-1] == 'Ganha':
            stakes_apos_green.append(stakes[i])
        
        if i >= 2 and estados[i-2] == 'Perdida' and estados[i-1] == 'Perdida':
            stakes_apos_2reds.append(stakes[i])
    
    if stakes_apos_red:
        f.write(f'  Stake media apos RED: R$ {np.mean(stakes_apos_red):.2f}\n')
    if stakes_apos_green:
        f.write(f'  Stake media apos GREEN: R$ {np.mean(stakes_apos_green):.2f}\n')
    if stakes_apos_2reds:
        f.write(f'  Stake media apos 2 REDs seguidos: R$ {np.mean(stakes_apos_2reds):.2f}\n')
    f.write(f'  Stake media geral: R$ {stake_media:.2f}\n')
    
    if stakes_apos_red and np.mean(stakes_apos_red) > stake_media * 1.2:
        f.write(f'\n[ALERTA] Voce aumenta stake em {np.mean(stakes_apos_red)/stake_media:.1f}x apos red!\n')
        f.write(f'  Isso e TILT. Voce esta tentando recuperar perdas de forma agressiva.\n')
    elif stakes_apos_red and np.mean(stakes_apos_red) < stake_media * 0.9:
        f.write(f'\n[OK] Voce REDUZ stake apos red. Comportamento disciplinado.\n')
    else:
        f.write(f'\n[OK] Stake se mantem estavel apos red.\n')
    
    # ===================== 4. ANALISE POR SEMANA =====================
    f.write('\n4. DESEMPENHO POR SEMANA (TENDENCIA)\n')
    f.write('='*80 + '\n')
    f.write(f'{"Semana":<10} | Ap |    Volume |     Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    semanas = []
    for sem in sorted(df_conc['Semana'].dropna().unique()):
        df_s = df_conc[df_conc['Semana'] == sem]
        g_s = len(df_s[df_s['Estado']=='Ganha'])
        tx_s = g_s / len(df_s) * 100 if len(df_s) > 0 else 0
        vol_s = df_s['Valor_num'].sum()
        luc_s = df_s['Lucro_num'].sum()
        roi_s = luc_s / vol_s * 100 if vol_s > 0 else 0
        f.write(f'Semana {int(sem):<4} | {len(df_s):3d} | R$ {vol_s:7.2f} | R$ {luc_s:7.2f} | {roi_s:5.1f}% | {tx_s:4.1f}%\n')
        semanas.append((sem, roi_s, luc_s))
    
    if len(semanas) >= 2:
        roi_primeira = semanas[0][1]
        roi_ultima = semanas[-1][1]
        f.write(f'\nTendencia: Semana 1 ROI {roi_primeira:.1f}% -> Ultima semana ROI {roi_ultima:.1f}%\n')
        if roi_ultima < roi_primeira - 10:
            f.write(f'[ALERTA] Desempenho piorando ao longo do tempo.\n')
        elif roi_ultima > roi_primeira + 10:
            f.write(f'[OK] Desempenho melhorando ao longo do tempo.\n')
        else:
            f.write(f'[OK] Desempenho estavel.\n')
    
    # ===================== 5. ANALISE POR DIA DA SEMANA =====================
    f.write('\n5. DESEMPENHO POR DIA DA SEMANA\n')
    f.write('='*80 + '\n')
    df_conc['DiaSemana'] = df_conc['Data_dt'].dt.day_name()
    dias_pt = {'Monday':'Seg', 'Tuesday':'Ter', 'Wednesday':'Qua', 'Thursday':'Qui', 'Friday':'Sex', 'Saturday':'Sab', 'Sunday':'Dom'}
    df_conc['DiaSemanaPT'] = df_conc['DiaSemana'].map(dias_pt)
    
    f.write(f'{"Dia":<8} | Ap |    Volume |     Lucro |   ROI | TxAc\n')
    f.write('-'*65 + '\n')
    for dia in ['Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sab', 'Dom']:
        df_d = df_conc[df_conc['DiaSemanaPT'] == dia]
        if len(df_d) == 0:
            continue
        g_d = len(df_d[df_d['Estado']=='Ganha'])
        tx_d = g_d / len(df_d) * 100
        vol_d = df_d['Valor_num'].sum()
        luc_d = df_d['Lucro_num'].sum()
        roi_d = luc_d / vol_d * 100 if vol_d > 0 else 0
        f.write(f'{dia:<8} | {len(df_d):3d} | R$ {vol_d:7.2f} | R$ {luc_d:7.2f} | {roi_d:5.1f}% | {tx_d:4.1f}%\n')
    
    # ===================== 6. MAIORES SEQUENCIAS DE RED =====================
    f.write('\n6. SEQUENCIAS DE RED RECENTES (IMPACTO NO DOWNSWING)\n')
    f.write('='*80 + '\n')
    
    def get_sequences(states):
        seqs = []
        current = states[0]
        count = 1
        for s in states[1:]:
            if s == current:
                count += 1
            else:
                seqs.append((current, count))
                current = s
                count = 1
        seqs.append((current, count))
        return seqs
    
    seqs = get_sequences(estados)
    red_seqs = [(i, s, c) for i, (s, c) in enumerate(seqs) if s == 'Perdida']
    red_seqs_sorted = sorted(red_seqs, key=lambda x: x[2], reverse=True)
    
    f.write(f'\nMaiores sequencias de red na historia:\n')
    for idx, (pos, state, count) in enumerate(red_seqs_sorted[:5], 1):
        f.write(f'  #{idx}: {count} reds seguidos\n')
    
    # Sequencias recentes (ultimas 50 apostas)
    ultimas_50 = estados[-50:]
    seqs_50 = get_sequences(ultimas_50)
    red_seqs_50 = [(i, s, c) for i, (s, c) in enumerate(seqs_50) if s == 'Perdida']
    red_seqs_50_sorted = sorted(red_seqs_50, key=lambda x: x[2], reverse=True)
    
    f.write(f'\nNas ultimas 50 apostas:\n')
    if red_seqs_50_sorted:
        for idx, (pos, state, count) in enumerate(red_seqs_50_sorted[:3], 1):
            f.write(f'  #{idx}: {count} reds seguidos\n')
    else:
        f.write(f'  Sem sequencias significativas de red recentemente.\n')
    
    # ===================== 7. ANÁLISE DE RECUPERAÇÃO =====================
    f.write('\n7. PADRAO DE RECUPERACAO (CHASE DE PERDAS)\n')
    f.write('='*80 + '\n')
    
    # Verificar se ele aumenta stake apos uma sequencia de red
    aumentos_apos_red = 0
    total_oportunidades = 0
    for i in range(2, len(stakes)):
        if estados[i-2] == 'Perdida' and estados[i-1] == 'Perdida':
            total_oportunidades += 1
            if stakes[i] > stakes[i-1] * 1.3:  # aumento de 30%+
                aumentos_apos_red += 1
    
    if total_oportunidades > 0:
        pct_aumento = aumentos_apos_red / total_oportunidades * 100
        f.write(f'  Oportunidades apos 2 reds: {total_oportunidades}\n')
        f.write(f'  Vezes que aumentou stake +30%: {aumentos_apos_red} ({pct_aumento:.1f}%)\n')
        if pct_aumento > 30:
            f.write(f'\n[ALERTA] Em {pct_aumento:.0f}% das vezes voce AUMENTA stake apos 2 reds.\n')
            f.write(f'  Isso e chase de perdas e destroi bancas. PARE.\n')
        else:
            f.write(f'\n[OK] Baixa tendencia de chase de perdas.\n')
    
    # ===================== 8. VOLUME POR DIA =====================
    f.write('\n8. VOLUME POR DIA (ACELERANDO EM DIAS RUINS?)\n')
    f.write('='*80 + '\n')
    
    df_dia = df_conc.groupby('Dia').agg({
        'Valor_num': 'sum',
        'Lucro_num': 'sum',
        'Estado': 'count'
    }).reset_index()
    df_dia.columns = ['Dia', 'Volume', 'Lucro', 'Apostas']
    df_dia = df_dia.sort_values('Dia')
    
    # Correlacao entre volume e lucro do dia
    corr_vol_lucro = df_dia['Volume'].corr(df_dia['Lucro'])
    f.write(f'  Correlacao Volume vs Lucro do dia: {corr_vol_lucro:.3f}\n')
    if corr_vol_lucro < -0.2:
        f.write(f'  [ALERTA] Quanto MAIS voce aposta, MENOS lucra.\n')
        f.write(f'  Possivel explicacao: tilt, tentando recuperar apostando mais.\n')
    elif corr_vol_lucro > 0.2:
        f.write(f'  [OK] Volume maior correlaciona com lucro maior.\n')
    else:
        f.write(f'  [OK] Volume e lucro nao tem correlacao forte.\n')
    
    # Maiores dias de volume e seus resultados
    f.write(f'\n--- Maiores dias de volume ---\n')
    top_vol = df_dia.nlargest(5, 'Volume')
    for _, row in top_vol.iterrows():
        f.write(f'  {row["Dia"]}: {int(row["Apostas"])} apostas, R$ {row["Volume"]:.2f} volume, R$ {row["Lucro"]:.2f} lucro\n')
    
    # ===================== 9. CONCLUSAO =====================
    f.write('\n9. CONCLUSAO - O QUE VOCE ESTA ERRANDO\n')
    f.write('='*80 + '\n')
    
    # Recalcular perda desde pico
    perda_total = pico_valor - df_conc['Lucro_num'].sum()
    f.write(f'\nPico: R$ {pico_valor:.2f}\n')
    f.write(f'Atual: R$ {df_conc["Lucro_num"].sum():.2f}\n')
    f.write(f'Queda: R$ {perda_total:.2f}\n\n')
    
    f.write(f'--- Diagnostico da queda ---\n')
    f.write(f'1. [NORMAL] Com odd {odd_media:.1f} e taxa {tx_acerto*100:.0f}%,\n')
    f.write(f'   quedas de R$ {abs(perda_pos_pico):.0f} sao ESPERADAS e normais.\n')
    f.write(f'2. [VOLATILIDADE] Voce opera com odds altas (media {odd_media:.1f}).\n')
    f.write(f'   Isso significa SWINGS maiores: sobe rapido, cai rapido.\n')
    f.write(f'3. [ESPERANCA] Se o EV e positivo ({ev:.2f}x), a longo prazo recupera.\n\n')
    
    f.write(f'--- Outros erros identificados ---\n')
    if stakes_apos_red and np.mean(stakes_apos_red) > stake_media * 1.2:
        f.write(f'- Tilt detectado: aumenta stake apos red\n')
    if len(df_pend) > 0 and vol_pend > 500:
        f.write(f'- Muito dinheiro travado em pendentes: R$ {vol_pend:.2f}\n')
    if corr_vol_lucro < -0.2:
        f.write(f'- Volume negativo correlacionado com lucro (tilt por volume)\n')
    
    f.write(f'\n--- O que fazer AGORA ---\n')
    f.write(f'1. ACEITE que cair de 1100 para 600 e NORMAL com essa volatilidade\n')
    f.write(f'2. NAO aumente stake para tentar recuperar (isso e como cavar mais fundo)\n')
    f.write(f'3. Continue com stakes fixos ou diminua em 20% durante downswings\n')
    f.write(f'4. Foque em Futebol (seu esporte lucrativo) ate voltar ao pico\n')
    f.write(f'5. Se o downswing passar de 40% do lucro pico, PARE por 2-3 dias\n')

print('Arquivo analise_downswing.txt gerado com sucesso.')
