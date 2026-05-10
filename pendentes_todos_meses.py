import pandas as pd

cols = ['message_id', 'Data', 'Casa', 'Esporte', 'Jogo', 'Aposta', 'Odd', 'Valor', 'Freebet', 'Estado', 'Lucro', 'Stake', 'chat_premiado', 'Tipster']
df = pd.read_csv('Relatorio_gratuito_20260501.csv', sep=';', encoding='latin1', low_memory=False, header=None, names=cols)
df['Data_dt'] = pd.to_datetime(df['Data'], format='%d/%m/%Y %H:%M', errors='coerce')
df['AnoMes'] = df['Data_dt'].dt.to_period('M')

with open('pendentes_todos_meses.txt', 'w', encoding='utf-8') as f:
    f.write('ANALISE DE APOSTAS PENDENTES POR MES\n')
    f.write('='*100 + '\n\n')
    
    f.write('Meses disponiveis:\n')
    f.write(str(df['AnoMes'].value_counts().sort_index()) + '\n\n')
    
    for mes in sorted(df['AnoMes'].dropna().unique()):
        df_mes = df[df['AnoMes'] == mes]
        pendentes = df_mes[df_mes['Estado'] == 'Pendente']
        anuladas = df_mes[df_mes['Estado'] == 'Empate/Anulada']
        ganhas = len(df_mes[df_mes['Estado'] == 'Ganha'])
        perdidas = len(df_mes[df_mes['Estado'] == 'Perdida'])
        
        f.write(f'MES {mes}:\n')
        f.write(f'  Total: {len(df_mes)} | Ganha: {ganhas} | Perdida: {perdidas} | Pendente: {len(pendentes)} | Anulada: {len(anuladas)}\n')
        
        if len(pendentes) > 0:
            f.write(f'  --- LISTA DE PENDENTES ---\n')
            for _, row in pendentes.iterrows():
                f.write(f'    {row["Data"]} | {row["Casa"]:<12} | {row["Esporte"]:<10} | {row["Jogo"][:35]:<35} | {row["Aposta"][:35]:<35} | Odd {row["Odd"]:<5} | R$ {row["Valor"]}\n')
        f.write('\n')

print('Arquivo pendentes_todos_meses.txt gerado.')
