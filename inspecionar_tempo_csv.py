"""Explora e compara as coletas CSI (CSV e XLSX) para o projeto de extensão."""

from pathlib import Path
import pandas as pd

from LerCSI import DATA_DIRECTORY, create_csv_reader
from LerCSIXLSX import EXCEL_FILE_PATH, create_excel_reader


def resumir_base(nome: str, df: pd.DataFrame) -> None:
    """Imprime um resumo estatístico básico do DataFrame."""
    sc_cols = [col for col in df.columns if col.startswith("csi_sc_")]
    total_nulos = int(df.isna().sum().sum())

    print(f"=== {nome} ===")
    print(f"Linhas: {len(df)} | Colunas: {len(df.columns)} | Subportadoras: {len(sc_cols)}")
    print(f"Total de valores nulos: {total_nulos}")

    if "fall_risk" in df.columns:
        print(f"Contagem fall_risk: {df['fall_risk'].value_counts(dropna=False).to_dict()}")

    if sc_cols:
        zeradas = [col for col in sc_cols if (df[col].fillna(0) == 0).all()]
        medias = df[sc_cols].mean()
        desvios = df[sc_cols].std()

        print(f"Subportadoras sempre zero: {len(zeradas)}")
        print(f"Média das médias das subportadoras: {medias.mean():.4f}")
        print(f"Média dos desvios padrão: {desvios.mean():.4f}")
        print("Top 5 subportadoras com maior variação (std):")
        print(desvios.sort_values(ascending=False).head(5))


def investigar_detalhes(
    df_sem: pd.DataFrame,
    df_com: pd.DataFrame,
    df_xlsx: pd.DataFrame,
) -> None:
    """Inspeciona subportadoras zeradas, linhas com nulos e estrutura do Excel."""
    sc_cols = [col for col in df_sem.columns if col.startswith("csi_sc_")]

    zeradas_sem = [col for col in sc_cols if (df_sem[col].fillna(0) == 0).all()]
    zeradas_com = [col for col in sc_cols if (df_com[col].fillna(0) == 0).all()]
    print("\n--- Detalhes da Investigação ---")
    print("Subportadoras zeradas (Sem Risco):", zeradas_sem)
    print("Subportadoras zeradas (Com Risco):", zeradas_com)

    linhas_nulas_sem = int(df_sem.isna().any(axis=1).sum())
    linhas_nulas_com = int(df_com.isna().any(axis=1).sum())
    print(f"Linhas com nulos -> Sem Risco: {linhas_nulas_sem} | Com Risco: {linhas_nulas_com}")

    cols_xlsx = df_xlsx.columns.tolist()
    print("Primeiras 10 colunas do XLSX:", cols_xlsx[:10])
    print("Últimas 5 colunas do XLSX:", cols_xlsx[-5:])


def comparar_subportadoras(df_sem: pd.DataFrame, df_com: pd.DataFrame) -> None:
    """Compara média e desvio padrão de cada subportadora entre os dois CSVs."""
    sc_cols = [c for c in df_sem.columns if c.startswith("csi_sc_")]
    ativas = [
        c for c in sc_cols
        if not ((df_sem[c].fillna(0) == 0).all() and (df_com[c].fillna(0) == 0).all())
    ]

    diff_media = (df_sem[ativas].mean() - df_com[ativas].mean()).abs().sort_values(ascending=False)
    diff_std = (df_sem[ativas].std() - df_com[ativas].std()).abs().sort_values(ascending=False)

    print("\n=== Top 10 subportadoras com maior diferença de MÉDIA (|Sem - Com|) ===")
    print(diff_media.head(10).round(4))

    print("\n=== Top 10 subportadoras com maior diferença de DESVIO PADRÃO (|Sem - Com|) ===")
    print(diff_std.head(10).round(4))


def inspecionar_xlsx(df_xlsx: pd.DataFrame) -> None:
    """Inspeciona rótulos, tempo, MAC e grupos de colunas do arquivo XLSX."""
    print("\n=== Detalhes do XLSX ===")
    if "Label" in df_xlsx.columns:
        print("Valores únicos em 'Label':", df_xlsx["Label"].value_counts(dropna=False).to_dict())
    if "Time" in df_xlsx.columns:
        print("Intervalo de 'Time':", df_xlsx["Time"].iloc[0], "até", df_xlsx["Time"].iloc[-1])
    if "MAC" in df_xlsx.columns:
        print("MACs únicos:", df_xlsx["MAC"].value_counts(dropna=False).to_dict())

    lltf_cols = [c for c in df_xlsx.columns if c.startswith("LLTF_")]
    htltf_cols = [c for c in df_xlsx.columns if c.startswith("HTLTF_")]
    print(f"Qtd colunas LLTF_: {len(lltf_cols)} | Qtd colunas HTLTF_: {len(htltf_cols)}")


def inspecionar_tempo_csv(nome: str, df: pd.DataFrame) -> None:
    """Verifica período de coleta, duração e densidade de linhas por segundo."""
    print(f"\n=== Tempo e amostragem - {nome} ===")
    if {"date", "time"}.issubset(df.columns):
        dt = pd.to_datetime(
            df["date"].astype(str) + " " + df["time"].astype(str),
            errors="coerce",
        )
        validos = dt.dropna()
        print("Início:", validos.min(), "| Fim:", validos.max())
        print("Duração total:", validos.max() - validos.min())
        por_segundo = validos.dt.floor("s").value_counts()
        print(f"Amostras por segundo -> média: {por_segundo.mean():.2f}, máx: {por_segundo.max()}")


def inspecionar_nulos(nome: str, df: pd.DataFrame) -> None:
    """Mostra quais colunas concentram valores nulos."""
    nulos_por_col = df.isna().sum()
    nulos_por_col = nulos_por_col[nulos_por_col > 0].sort_values(ascending=False)
    print(f"\n=== Colunas com nulos - {nome} ===")
    print(nulos_por_col if not nulos_por_col.empty else "Nenhum valor nulo.")


if __name__ == "__main__":
    df_sem_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_sem_risco.csv")()
    df_com_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_com_risco.csv")()
    df_xlsx = create_excel_reader(Path(EXCEL_FILE_PATH))()

    resumir_base("CSV - Sem Risco", df_sem_risco)
    resumir_base("CSV - Com Risco", df_com_risco)
    resumir_base("XLSX - csi_subportadoras_calculado", df_xlsx)

    investigar_detalhes(df_sem_risco, df_com_risco, df_xlsx)
    comparar_subportadoras(df_sem_risco, df_com_risco)
    inspecionar_xlsx(df_xlsx)
    inspecionar_tempo_csv("CSV - Sem Risco", df_sem_risco)
    inspecionar_tempo_csv("CSV - Com Risco", df_com_risco)
    inspecionar_nulos("CSV - Sem Risco", df_sem_risco)
    inspecionar_nulos("CSV - Com Risco", df_com_risco)