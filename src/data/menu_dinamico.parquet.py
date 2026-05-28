"""
Data loader: Menu Dinâmico

Gera um Parquet (formato eficiente, binário, comprimido) com dados de receita
e despesa pré-agregados em granularidade suficiente para filtros interativos.

Saída: Parquet em stdout (binário, capturado pelo Observable Framework).
"""

import sys
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent

READ_OPTS = {
    "sep": ";",
    "compression": "gzip",
    "decimal": ",",
    "low_memory": False,
}


def carregar_despesa() -> pd.DataFrame:
    cols = [
        "ANO", "MES_COD", "UO_COD", "UO_SIGLA", "UO_PODER",
        "FUNCAO_DESC", "FONTE_DESC", "FONTE_CATEGORIA",
        "GRUPO_DESC", "MODALIDADE_DESC",
        "PRIMARIO", "MDE", "ASPS", "FAPEMIG",
        "VL_EMP", "VL_LIQ", "VL_PAGO_FIN",
    ]
    df = pd.read_csv(DATA_DIR / "exec_desp_csv.gz", usecols=cols, **READ_OPTS)
    df["ANO"] = df["ANO"].astype(float).astype(int)
    df["MES_COD"] = df["MES_COD"].astype(float).astype(int)

    # Agrega para reduzir tamanho — granularidade que ainda permite filtros úteis
    agrupado = df.groupby(
        ["ANO", "MES_COD", "UO_SIGLA", "UO_PODER", "FUNCAO_DESC",
         "FONTE_CATEGORIA", "GRUPO_DESC", "PRIMARIO"],
        dropna=False, as_index=False
    ).agg({"VL_EMP": "sum", "VL_LIQ": "sum", "VL_PAGO_FIN": "sum"})

    agrupado["TIPO"] = "Despesa"
    agrupado = agrupado.rename(columns={"VL_EMP": "valor"})
    return agrupado[["ANO", "MES_COD", "UO_SIGLA", "UO_PODER", "FUNCAO_DESC",
                     "FONTE_CATEGORIA", "GRUPO_DESC", "PRIMARIO", "TIPO", "valor"]]


def carregar_receita() -> pd.DataFrame:
    cols = [
        "ANO", "MES_COD", "UO_COD", "UO_SIGLA", "UO_PODER",
        "FONTE_DESC", "FONTE_CATEGORIA",
        "PRIMARIO", "MDE", "ASPS",
        "VL_EFET_AJUST",
    ]
    df = pd.read_csv(DATA_DIR / "exec_rec_csv.gz", usecols=cols, **READ_OPTS)
    df["ANO"] = df["ANO"].astype(float).astype(int)
    df["MES_COD"] = df["MES_COD"].astype(float).astype(int)

    agrupado = df.groupby(
        ["ANO", "MES_COD", "UO_SIGLA", "UO_PODER",
         "FONTE_CATEGORIA", "PRIMARIO"],
        dropna=False, as_index=False
    ).agg({"VL_EFET_AJUST": "sum"})

    # Adiciona colunas vazias para alinhar com despesa (schema único)
    agrupado["FUNCAO_DESC"] = None
    agrupado["GRUPO_DESC"] = None
    agrupado["TIPO"] = "Receita"
    agrupado = agrupado.rename(columns={"VL_EFET_AJUST": "valor"})
    return agrupado[["ANO", "MES_COD", "UO_SIGLA", "UO_PODER", "FUNCAO_DESC",
                     "FONTE_CATEGORIA", "GRUPO_DESC", "PRIMARIO", "TIPO", "valor"]]


def main():
    despesa = carregar_despesa()
    receita = carregar_receita()
    consolidado = pd.concat([despesa, receita], ignore_index=True)

    # Escreve Parquet em stdout (binário) — formato muito mais eficiente que JSON
    consolidado.to_parquet(sys.stdout.buffer, index=False, compression="zstd")


if __name__ == "__main__":
    main()
