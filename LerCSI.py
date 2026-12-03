"""Carrega uma coleta CSI em CSV como uma tabela em memória."""

from argparse import ArgumentParser
from collections.abc import Callable
from pathlib import Path

import pandas as pd


# A pasta data fica ao lado deste script, mesmo quando o terminal está em outra pasta.
DATA_DIRECTORY = Path(__file__).resolve().parent / "data"
DEFAULT_CSV_NAME = "coleta_sem_risco.csv"


def create_csv_reader(file_path: Path) -> Callable[[], pd.DataFrame]:
    """Cria uma função de leitura que guarda o caminho do CSV."""

    def read_csv() -> pd.DataFrame:
        # O pandas usa a primeira linha como cabeçalho e separa os campos por vírgula.
        return pd.read_csv(file_path)

    # A fábrica devolve a função. O arquivo só é aberto quando ela é chamada.
    return read_csv


# Este bloco roda ao executar o script diretamente. A importação só define a fábrica.
if __name__ == "__main__":
    parser = ArgumentParser(description="Carrega um CSV de CSI da pasta data.")
    parser.add_argument(
        "file_name",
        nargs="?",
        default=DEFAULT_CSV_NAME,
        help=f"Nome do CSV na pasta data. O padrão é {DEFAULT_CSV_NAME}.",
    )
    arguments = parser.parse_args()
    file_path = DATA_DIRECTORY / arguments.file_name
    read_csv = create_csv_reader(file_path)

    # O DataFrame é uma tabela em memória que pode ser usada nas próximas etapas.
    dataframe = read_csv()
    row_count, column_count = dataframe.shape
    print(f"{file_path.name} carregado com {row_count} linhas e {column_count} colunas.")
