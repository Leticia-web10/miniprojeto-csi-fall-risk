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

    # 1. Compara as subportadoras sempre zeradas entre os dois CSVs
    zeradas_sem = [col for col in sc_cols if (df_sem[col].fillna(0) == 0).all()]
    zeradas_com = [col for col in sc_cols if (df_com[col].fillna(0) == 0).all()]
    print("\n--- Detalhes da Investigação ---")
    print("Subportadoras zeradas (Sem Risco):", zeradas_sem)
    print("Subportadoras zeradas (Com Risco):", zeradas_com)

    # 2. Verifica quantas linhas têm pelo menos um valor nulo
    linhas_nulas_sem = int(df_sem.isna().any(axis=1).sum())
    linhas_nulas_com = int(df_com.isna().any(axis=1).sum())
    print(f"Linhas com nulos -> Sem Risco: {linhas_nulas_sem} | Com Risco: {linhas_nulas_com}")

    # 3. Mostra as primeiras e últimas colunas do XLSX para entender o formato
    cols_xlsx = df_xlsx.columns.tolist()
    print("Primeiras 10 colunas do XLSX:", cols_xlsx[:10])
    print("Últimas 5 colunas do XLSX:", cols_xlsx[-5:])


if __name__ == "__main__":
    df_sem_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_sem_risco.csv")()
    df_com_risco = create_csv_reader(Path(DATA_DIRECTORY) / "coleta_com_risco.csv")()
    df_xlsx = create_excel_reader(Path(EXCEL_FILE_PATH))()

    resumir_base("CSV - Sem Risco", df_sem_risco)
    resumir_base("CSV - Com Risco", df_com_risco)
    resumir_base("XLSX - csi_subportadoras_calculado", df_xlsx)

    investigar_detalhes(df_sem_risco, df_com_risco, df_xlsx)
