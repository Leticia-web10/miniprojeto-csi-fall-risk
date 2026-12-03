"""Carrega a aba de CSI de um arquivo Excel como uma tabela em memória."""

from collections.abc import Callable
from pathlib import Path

import pandas as pd


# O caminho parte da pasta do script e funciona a partir de qualquer pasta do terminal.
EXCEL_FILE_PATH = Path(__file__).resolve().parent / "data" / "fall_risk_free.xlsx"
CSI_SHEET_NAME = "csi_subportadoras_calculado"


def create_excel_reader(file_path: Path) -> Callable[[], pd.DataFrame]:
    """Cria uma função de leitura que guarda o caminho do Excel."""

    def read_excel() -> pd.DataFrame:
        # O pandas usa openpyxl para abrir o XLSX e lê a aba indicada pelo nome.
        return pd.read_excel(file_path, sheet_name=CSI_SHEET_NAME, engine="openpyxl")

    # A fábrica devolve a função para que a leitura possa ser feita quando for necessária.
    return read_excel


# Ao importar o módulo, este bloco é pulado e a fábrica pode ser usada em outro código.
if __name__ == "__main__":
    read_excel = create_excel_reader(EXCEL_FILE_PATH)

    # O DataFrame mantém as linhas e colunas da aba disponíveis para uso em memória.
    dataframe = read_excel()
    row_count, column_count = dataframe.shape
    print(f"{EXCEL_FILE_PATH.name} carregado com {row_count} linhas e {column_count} colunas.")
