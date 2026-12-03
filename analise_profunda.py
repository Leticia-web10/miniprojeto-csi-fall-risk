"""
Análise aprofundada dos dados CSI (CSVs e XLSX):
1. Janelas de tempo: verifica se o sinal muda ao longo dos ~20 minutos de coleta.
2. Extremos e percentis: identifica picos mínimos/máximos e dispersão real.
3. Correlação entre subportadoras: mostra quais frequências variam juntas.
4. Comparação LLTF vs HTLTF: analisa os dois grupos de subportadoras do arquivo Excel.
"""

from pathlib import Path
import numpy as np
import pandas as pd

from LerCSI import DATA_DIRECTORY, create_csv_reader
from LerCSIXLSX import EXCEL_FILE_PATH, create_excel_reader


def obter_subportadoras_ativas(df_sem: pd.DataFrame, df_com: pd.DataFrame) -> list[str]:
    """Retorna apenas as subportadoras csi_sc_* que não são sempre zero em ambas as bases."""
    sc_cols = [c for c in df_sem.columns if c.startswith("csi_sc_")]
    return [
        c for c in sc_cols
        if not ((df_sem[c].fillna(0) == 0).all() and (df_com[c].fillna(0) == 0).all())
    ]


# --- 1. JANELAS DE TEMPO ---
def analisar_janelas_tempo(
    nome: str,
    df: pd.DataFrame,
    subportadoras: list[str],
    n_blocos: int = 10,
) -> None:
    """Divide a coleta em blocos sequenciais para ver evolução de média e desvio."""
    blocos = np.array_split(df[subportadoras].dropna(), n_blocos)
    print(f"\n=== [1] Evolução em {n_blocos} blocos ao longo do tempo - {nome} ===")
    print("Legenda: Média = nível geral do sinal | Std médio = agitação/variação no trecho")
    for i, bloco in enumerate(blocos, start=1):
        print(f"Bloco {i:02d} | média: {bloco.mean().mean():.4f} | std médio: {bloco.std().mean():.4f}")


# --- 2. EXTREMOS E PERCENTIS ---
def inspecionar_extremos(nome: str, df: pd.DataFrame, top_n: int = 8) -> None:
    """Mostra amplitude mínima/máxima e percentis nas subportadoras mais variáveis."""
    sc_cols = [c for c in df.columns if c.startswith("csi_sc_")]
    ativas = [c for c in sc_cols if not (df[c].fillna(0) == 0).all()]
    destaques = df[ativas].std().sort_values(ascending=False).head(top_n).index.tolist()

    resumo = df[destaques].describe(percentiles=[0.05, 0.5, 0.95]).T[["min", "5%", "50%", "95%", "max"]]
    print(f"\n=== [2] Extremos e percentis (top {top_n} maior std) - {nome} ===")
    print("Legenda: 50% = mediana | 5% e 95% = faixa normal sem outliers | min/max = picos absolutos")
    print(resumo.round(3))


# --- 3. CORRELAÇÃO ENTRE SUBPORTADORAS ---
def analisar_correlacao_top(
    nome: str,
    df: pd.DataFrame,
    subportadoras: list[str],
    top_pares: int = 8,
) -> None:
    """Lista os pares de subportadoras ativas com maior correlação linear."""
    corr = df[subportadoras].corr().abs()
    pares = []
    cols = corr.columns.tolist()
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pares.append((cols[i], cols[j], corr.iloc[i, j]))

    pares.sort(key=lambda x: x[2], reverse=True)
    print(f"\n=== [3] Top {top_pares} correlações entre subportadoras - {nome} ===")
    print("Legenda: Valores próximos de 1.0000 indicam subportadoras que sobem e descem juntas")
    for a, b, val in pares[:top_pares]:
        print(f"{a} <-> {b}: {val:.4f}")


# --- 4. COMPARAÇÃO LLTF vs HTLTF NO XLSX ---
def comparar_lltf_htltf(df_xlsx: pd.DataFrame) -> None:
    """Compara estatísticas gerais entre colunas LLTF_ e HTLTF_ no XLSX."""
    lltf = [c for c in df_xlsx.columns if c.startswith("LLTF_")]
    htltf = [c for c in df_xlsx.columns if c.startswith("HTLTF_")]

    print("\n=== [4] XLSX: Comparação LLTF_ vs HTLTF_ ===")
    print("Legenda: LLTF = campo legado (64 subportadoras) | HTLTF = campo high-throughput (64 subportadoras)")
    if lltf:
        print(
            f"LLTF_ ({len(lltf)} cols) -> média: {df_xlsx[lltf].mean().mean():.4f} "
            f"| std médio: {df_xlsx[lltf].std().mean():.4f}"
        )
    if htltf:
        print(
            f"HTLTF_ ({len(htltf)} cols) -> média: {df_xlsx[htltf].mean().mean():.4f} "
            f"| std médio: {df_xlsx[htltf].std().mean():.4f}"
        )


if __name__ == "__main__":
    # Carrega os três datasets
    df_sem_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_sem_risco.csv")()
    df_com_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_com_risco.csv")()
    df_xlsx = create_excel_reader(Path(EXCEL_FILE_PATH))()

    subportadoras_ativas = obter_subportadoras_ativas(df_sem_risco, df_com_risco)

    # Executa as 4 análises
    analisar_janelas_tempo("CSV - Sem Risco", df_sem_risco, subportadoras_ativas)
    analisar_janelas_tempo("CSV - Com Risco", df_com_risco, subportadoras_ativas)

    inspecionar_extremos("CSV - Sem Risco", df_sem_risco)
    inspecionar_extremos("CSV - Com Risco", df_com_risco)

    analisar_correlacao_top("CSV - Sem Risco", df_sem_risco, subportadoras_ativas)
    analisar_correlacao_top("CSV - Com Risco", df_com_risco, subportadoras_ativas)

    comparar_lltf_htltf(df_xlsx)