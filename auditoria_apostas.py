import pandas as pd
import numpy as np
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

# =============================================================================
# 1. LEITURA E PREPARAÇÃO DOS DADOS
# =============================================================================

print("=" * 80)
print("AUDITORIA DE REGISTRO MANUAL DE APOSTAS - ABRIL/2026")
print("=" * 80)

df = pd.read_csv('Relatorio_gratuito_20260501.csv', sep=';', encoding='latin1', low_memory=False)

# Converter Data para datetime
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df['AnoMes'] = df['Data_dt'].dt.to_period('M')

# Filtrar apenas Abril/2026
df_abr = df[df['AnoMes'] == '2026-04'].copy()

print(f"\nTotal de registros no arquivo: {len(df)}")
print(f"Registros de Abril/2026: {len(df_abr)}")

if len(df_abr) == 0:
    print("ERRO: Nenhum registro de Abril/2026 encontrado!")
    print("Meses disponíveis:", df['AnoMes'].value_counts().sort_index())
    exit(1)

# Converter colunas numéricas (substituir vírgula por ponto)
def to_float(x):
    if pd.isna(x):
        return np.nan
    if isinstance(x, str):
        x = x.replace(',', '.').replace('R$', '').strip()
        try:
            return float(x)
        except:
            return np.nan
    return float(x)

df_abr['Odd_num'] = df_abr['Odd'].apply(to_float)
df_abr['Valor_num'] = df_abr['Valor'].apply(to_float)
df_abr['Lucro_num'] = df_abr['Lucro'].apply(to_float)
df_abr['Stake_num'] = df_abr['Stake'].apply(to_float)

print(f"\nDistribuição de Estado em Abril/2026:")
print(df_abr['Estado'].value_counts())

# Apenas apostas concluídas (Ganha/Perdida)
df_conc = df_abr[df_abr['Estado'].isin(['Ganha', 'Perdida'])].copy()
print(f"\nApostas concluídas (Green/Red): {len(df_conc)}")

# =============================================================================
# 2. CONSISTÊNCIA DE CÁLCULO MANUAL
# =============================================================================

print("\n" + "=" * 80)
print("2. CONSISTÊNCIA DE CÁLCULO MANUAL (LINHA A LINHA)")
print("=" * 80)

df_conc['Lucro_esperado'] = np.where(
    df_conc['Estado'] == 'Ganha',
    df_conc['Valor_num'] * (df_conc['Odd_num'] - 1),
    -df_conc['Valor_num']
)

mask_freebet = df_conc['Freebet'].astype(str).str.lower().str.contains('sim|yes|true', na=False)
mask_red_free = (df_conc['Estado'] == 'Perdida') & mask_freebet
df_conc.loc[mask_red_free, 'Lucro_esperado'] = 0

df_conc['Diferenca'] = df_conc['Lucro_num'] - df_conc['Lucro_esperado']
df_conc['Diferenca_abs'] = df_conc['Diferenca'].abs()

consistentes = df_conc[df_conc['Diferenca_abs'] < 0.01]
inconsistentes = df_conc[df_conc['Diferenca_abs'] >= 0.01]

print(f"\nTotal de apostas concluídas analisadas: {len(df_conc)}")
print(f"Apostas com cálculo CONSISTENTE (dif < R$ 0,01): {len(consistentes)} ({len(consistentes)/len(df_conc)*100:.2f}%)")
print(f"Apostas com cálculo INCONSISTENTE (dif >= R$ 0,01): {len(inconsistentes)} ({len(inconsistentes)/len(df_conc)*100:.2f}%)")

if len(inconsistentes) > 0:
    print(f"\n--- Exemplos de INCONSISTÊNCIAS (top 15 maiores diferenças) ---")
    top_inc = inconsistentes.nlargest(15, 'Diferenca_abs')[['Data', 'Jogo', 'Estado', 'Odd_num', 'Valor_num', 'Lucro_num', 'Lucro_esperado', 'Diferenca']]
    for idx, row in top_inc.iterrows():
        print(f"  {row['Data']} | {row['Jogo'][:40]:<40} | {row['Estado']:<5} | Odd:{row['Odd_num']:<6.2f} | Valor:R${row['Valor_num']:<8.2f} | Lucro Registrado:R${row['Lucro_num']:<10.2f} | Esperado:R${row['Lucro_esperado']:<10.2f} | Dif:R${row['Diferenca']:<10.2f}")

print(f"\n--- Análise de arredondamentos ---")
lucros_green = df_conc[df_conc['Estado'] == 'Ganha']['Lucro_num'].dropna()
def arredondamento(val):
    if pd.isna(val):
        return 'N/A'
    dec = abs(val) % 1
    if dec < 0.001 or dec > 0.999:
        return 'Inteiro'
    elif abs(dec - 0.5) < 0.001:
        return 'Meio'
    elif abs(dec - 0.25) < 0.001 or abs(dec - 0.75) < 0.001:
        return 'Quarter'
    else:
        return 'Outro'

lucros_green_arred = lucros_green.apply(arredondamento)
print("Distribuição de arredondamentos em lucros GREEN:")
print(lucros_green_arred.value_counts(normalize=True) * 100)

# =============================================================================
# 3. ANÁLISE DE FREQUÊNCIA DE ODDS
# =============================================================================

print("\n" + "=" * 80)
print("3. ANÁLISE DE FREQUÊNCIA DE ODDS")
print("=" * 80)

odds = df_conc['Odd_num'].dropna()

def is_round_odd(odd):
    if pd.isna(odd):
        return False
    dec = odd % 1
    return dec < 0.01 or abs(dec - 0.5) < 0.01 or abs(dec - 0.25) < 0.01 or abs(dec - 0.75) < 0.01

round_odds = odds.apply(is_round_odd)
print(f"\nTotal de odds analisadas: {len(odds)}")
print(f"Odds 'redondas' (inteiro, .50, .25, .75): {round_odds.sum()} ({round_odds.mean()*100:.2f}%)")
print(f"Odds 'naturais' (outros valores): {(~round_odds).sum()} ({(~round_odds).mean()*100:.2f}%)")

print(f"\nTop 20 odds mais frequentes:")
print(odds.value_counts().head(20))

decimals = odds.apply(lambda x: len(str(x).split('.')[1]) if '.' in str(x) and pd.notna(x) else 0)
print(f"\nDistribuição de casas decimais nas odds:")
print(decimals.value_counts(normalize=True).sort_index() * 100)

int_odds = odds[odds == odds.astype(int)]
print(f"\nOdds exatamente inteiras: {len(int_odds)} ({len(int_odds)/len(odds)*100:.2f}%)")
if len(int_odds) > 0:
    print("Distribuição das odds inteiras:")
    print(int_odds.value_counts().head(10))

# =============================================================================
# 4. VALIDAÇÃO DE RESULTADOS GERAIS (RESUMO DO MÊS)
# =============================================================================

print("\n" + "=" * 80)
print("4. VALIDAÇÃO DO RESUMO DO MÊS")
print("=" * 80)

total_apostas = len(df_conc)
total_valor = df_conc['Valor_num'].sum()
total_lucro = df_conc['Lucro_num'].sum()
greens = len(df_conc[df_conc['Estado'] == 'Ganha'])
reds = len(df_conc[df_conc['Estado'] == 'Perdida'])
taxa_acerto = greens / total_apostas * 100 if total_apostas > 0 else 0
roi = (total_lucro / total_valor * 100) if total_valor > 0 else 0
odd_media = df_conc['Odd_num'].mean()

print(f"\n--- Dados calculados do arquivo ---")
print(f"Total de apostas: {total_apostas}")
print(f"Volume apostado (soma dos valores): R$ {total_valor:,.2f}")
print(f"Lucro/Prejuízo total: R$ {total_lucro:,.2f}")
print(f"Greens: {greens}")
print(f"Reds: {reds}")
print(f"Taxa de acerto: {taxa_acerto:.2f}%")
print(f"ROI: {roi:.2f}%")
print(f"Odd média: {odd_media:.2f}")

print(f"\n--- Dados informados pelo usuário ---")
print(f"Lucro informado: R$ 5.195,25")
print(f"ROI informado: 8,11%")
print(f"Taxa de acerto informada: 33,28%")
print(f"Número de apostas informado: 1.304")

print(f"\n--- COMPARAÇÃO ---")
print(f"Diferença no lucro: R$ {total_lucro - 5195.25:,.2f}")
print(f"Diferença no ROI: {roi - 8.11:.2f} pontos percentuais")
print(f"Diferença na taxa de acerto: {taxa_acerto - 33.28:.2f} pontos percentuais")
print(f"Diferença no número de apostas: {total_apostas - 1304}")

# =============================================================================
# 5. LEI DE NEWCOMB-BENFORD NOS VALORES DE LUCRO
# =============================================================================

print("\n" + "=" * 80)
print("5. LEI DE NEWCOMB-BENFORD (Primeiro Dígito dos Lucros)")
print("=" * 80)

lucros_abs = df_conc['Lucro_num'].dropna().abs()
lucros_abs = lucros_abs[lucros_abs > 0]

def first_digit(n):
    s = str(n).replace('.', '').replace('-', '').lstrip('0')
    return int(s[0]) if s else None

first_digits = lucros_abs.apply(first_digit)
first_digits = first_digits.dropna().astype(int)

observed = first_digits.value_counts().sort_index()
observed_pct = observed / observed.sum() * 100

benford = {d: np.log10(1 + 1/d) * 100 for d in range(1, 10)}

print(f"\nDígito | Observado (%) | Benford Esperado (%) | Diferença")
print("-" * 60)
chi2 = 0
for d in range(1, 10):
    obs = observed.get(d, 0)
    obs_pct = obs / observed.sum() * 100 if observed.sum() > 0 else 0
    esp_pct = benford[d]
    diff = obs_pct - esp_pct
    print(f"  {d}    |   {obs_pct:6.2f}%    |      {esp_pct:6.2f}%       |  {diff:+6.2f}%")
    chi2 += ((obs - benford[d]/100 * observed.sum()) ** 2) / (benford[d]/100 * observed.sum()) if benford[d] > 0 else 0

print(f"\nEstatística qui-quadrado: {chi2:.2f}")
print(f"(Valores > 15,5 para 8 graus de liberdade indicam desvio significativo do p=0,05)")

# =============================================================================
# 6. PADRÃO DE VARIÂNCIA - SEQUÊNCIAS DE RED
# =============================================================================

print("\n" + "=" * 80)
print("6. PADRÃO DE VARIÂNCIA - SEQUÊNCIAS DE RED")
print("=" * 80)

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
red_seqs = [length for state, length in seqs if state == 'Perdida']
green_seqs = [length for state, length in seqs if state == 'Ganha']

print(f"\nTotal de sequências: {len(seqs)}")
print(f"Sequências de Red: {len(red_seqs)}")
print(f"Sequências de Green: {len(green_seqs)}")

print(f"\n--- Distribuição de tamanhos de sequências RED ---")
red_seq_counter = Counter(red_seqs)
for length in sorted(red_seq_counter.keys()):
    print(f"  {length} Red(s) seguido(s): {red_seq_counter[length]} ocorrência(s)")

print(f"\n--- Distribuição de tamanhos de sequências GREEN ---")
green_seq_counter = Counter(green_seqs)
for length in sorted(green_seq_counter.keys()):
    print(f"  {length} Green(s) seguido(s): {green_seq_counter[length]} ocorrência(s)")

max_red = max(red_seqs) if red_seqs else 0
max_green = max(green_seqs) if green_seqs else 0
print(f"\nMaior sequência de Red consecutivo: {max_red}")
print(f"Maior sequência de Green consecutivo: {max_green}")

p_green_teorico = 1 / odd_media if odd_media > 0 else 0.25
p_red_teorico = 1 - p_green_teorico

print(f"\n--- Expectativa Teórica (odd média = {odd_media:.2f}) ---")
print(f"Prob. teórica de Green (assumindo odds justas): {p_green_teorico*100:.2f}%")
print(f"Prob. teórica de Red: {p_red_teorico*100:.2f}%")
print(f"Taxa de acerto observada: {taxa_acerto:.2f}%")

print(f"\n--- Probabilidade de sequências de Red (teórico vs observado) ---")
for n in [3, 5, 7, 10, 15]:
    prob_teorica = p_red_teorico ** n
    esperado_teorico = len(red_seqs) * prob_teorica
    observado = sum(1 for s in red_seqs if s >= n)
    print(f"  Seq. >= {n} Reds: Observado={observado}, Teórico≈{esperado_teorico:.1f}, P(teórica)={prob_teorica*100:.4f}%")

# =============================================================================
# 7. ANÁLISE DE ALEATORIEDADE - RUNS TEST
# =============================================================================

print("\n" + "=" * 80)
print("7. TESTE DE ALEATORIEDADE (RUNS TEST)")
print("=" * 80)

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

print(f"\nNúmero total de apostas: {n}")
print(f"Greens (n1): {n1}")
print(f"Reds (n2): {n2}")
print(f"Número de runs (sequências) observado: {runs}")
print(f"Número esperado de runs (mu): {mu_runs:.2f}")
print(f"Desvio padrão de runs: {sigma_runs:.2f}")
print(f"Estatística Z: {z_runs:.2f}")
print(f"|Z| < 1,96 => aleatório ao nível de 5%")
if abs(z_runs) < 1.96:
    print("RESULTADO: Padrão ALEATÓRIO (não rejeita H0)")
else:
    print("RESULTADO: Padrão NÃO ALEATÓRIO (rejeita H0)")

# =============================================================================
# 8. ANÁLISE ADICIONAL: DISTRIBUIÇÃO TEMPORAL
# =============================================================================

print("\n" + "=" * 80)
print("8. ANÁLISE DE DISTRIBUIÇÃO TEMPORAL")
print("=" * 80)

df_seq['DiaSemana'] = df_seq['Data_dt'].dt.day_name()
print(f"\nDistribuição de apostas por dia da semana:")
print(df_seq['DiaSemana'].value_counts())

df_seq['Hora'] = df_seq['Data_dt'].dt.hour
print(f"\nDistribuição de apostas por hora do dia:")
print(df_seq['Hora'].value_counts().sort_index())

# =============================================================================
# 9. CONCLUSÃO FINAL
# =============================================================================

print("\n" + "=" * 80)
print("10. CONCLUSÃO DA AUDITORIA")
print("=" * 80)

suspeitas = []

pct_inconsistentes = len(inconsistentes) / len(df_conc) * 100 if len(df_conc) > 0 else 0
if pct_inconsistentes > 5:
    suspeitas.append(f"ALTA: {pct_inconsistentes:.1f}% dos cálculos estão inconsistentes")
elif pct_inconsistentes > 1:
    suspeitas.append(f"MODERADA: {pct_inconsistentes:.1f}% dos cálculos estão inconsistentes")

pct_round = round_odds.mean() * 100
if pct_round > 40:
    suspeitas.append(f"ALTA: {pct_round:.1f}% das odds são 'redondas' (excesso)")
elif pct_round > 25:
    suspeitas.append(f"MODERADA: {pct_round:.1f}% das odds são 'redondas'")

if chi2 > 15.5:
    suspeitas.append(f"ALTA: Desvio significativo na Lei de Benford (χ²={chi2:.1f})")
elif chi2 > 10:
    suspeitas.append(f"MODERADA: Desvio na Lei de Benford (χ²={chi2:.1f})")

if max_red < 5 and len(df_conc) > 500:
    suspeitas.append(f"ALTA: Máxima sequência de Red é apenas {max_red} (muito curta para odd {odd_media:.2f})")
elif max_red < 7 and len(df_conc) > 500:
    suspeitas.append(f"MODERADA: Máxima sequência de Red é {max_red} (abaixo do esperado)")

if abs(z_runs) < 1.96:
    pass
else:
    suspeitas.append(f"ALERTA: Runs Test indica não-aleatoriedade (Z={z_runs:.2f})")

if abs(total_apostas - 1304) > 50:
    suspeitas.append(f"ALTA: Número de apostas ({total_apostas}) difere do informado (1.304)")
if abs(roi - 8.11) > 1:
    suspeitas.append(f"ALTA: ROI calculado ({roi:.2f}%) difere do informado (8,11%)")
if abs(taxa_acerto - 33.28) > 2:
    suspeitas.append(f"ALTA: Taxa de acerto ({taxa_acerto:.2f}%) difere do informado (33,28%)")
if abs(total_lucro - 5195.25) > 100:
    suspeitas.append(f"ALTA: Lucro total (R${total_lucro:,.2f}) difere do informado (R$ 5.195,25)")

print(f"\nPontos de atenção identificados:")
if suspeitas:
    for s in suspeitas:
        print(f"  • {s}")
else:
    print("  • Nenhum ponto crítico de suspeita identificado")

alta_count = sum(1 for s in suspeitas if s.startswith("ALTA"))
mod_count = sum(1 for s in suspeitas if s.startswith("MODERADA"))

print(f"\n{'='*80}")
print("VEREDICTO FINAL:")
print(f"{'='*80}")
if alta_count >= 2:
    print("CLASSIFICAÇÃO: FORTE INDÍCIO DE FABRICAÇÃO")
    print("A matemática NÃO fecha de forma orgânica. Múltiplos padrões sugerem")
    print("manipulação manual dos dados para atingir metas predefinidas.")
elif alta_count == 1 or mod_count >= 2:
    print("CLASSIFICAÇÃO: SUSPEITA MODERADA DE FABRICAÇÃO")
    print("Há inconsistências significativas que merecem investigação adicional.")
    print("Alguns padrões são atípicos para registros orgânicos de mercado.")
else:
    print("CLASSIFICAÇÃO: DADOS APARENTEMENTE ORGÂNICOS")
    print("Os padrões observados são consistentes com registros reais de apostas.")
    print("A matemática fecha dentro de limites razoáveis.")

print(f"\n{'='*80}")
