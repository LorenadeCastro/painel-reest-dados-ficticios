"""
Data loader: Fechamento por Fonte

Para o ano corrente (2026), compara Receita LOA vs Receita Reestimativa vs Receita Execução,
e o mesmo para Despesa, agrupado por fonte de recursos.

Saída: JSON em stdout.
"""

import sys
import json
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent

READ_OPTS = {
    "sep": ";",
    "compression": "gzip",
    "decimal": ",",
    "low_memory": False,
}

ANO_CORRENTE = 2026


def agregar_por_fonte(caminho: str, col_valor: str, ano_col: str = "ANO") -> dict[str, float]:
    """Lê um .gz e agrega o valor por FONTE_DESC para o ano corrente."""
    df = pd.read_csv(
        DATA_DIR / caminho,
        usecols=[ano_col, "FONTE_DESC", col_valor],
        **READ_OPTS,
    )
    df[ano_col] = df[ano_col].astype(float).astype(int)
    df = df[df[ano_col] == ANO_CORRENTE]
    agrupado = df.groupby("FONTE_DESC")[col_valor].sum()
    return {str(k): float(v) for k, v in agrupado.items()}


def main():
    # RECEITAS
    rec_loa = agregar_por_fonte("loa_rec_csv.gz", "VL_LOA_REC")
    rec_reest = agregar_por_fonte("reest_rec_csv.gz", "VL_REEST_REC")
    rec_exec = agregar_por_fonte("exec_rec_csv.gz", "VL_EFET_AJUST")

    # DESPESAS
    desp_loa = agregar_por_fonte("loa_desp_csv.gz", "VL_LOA_DESP")
    desp_reest = agregar_por_fonte("reest_desp_csv.gz", "VL_REEST_DESP")
    desp_exec = agregar_por_fonte("exec_desp_csv.gz", "VL_EMP")

    # União de todas as fontes
    todas_fontes = sorted(set(
        list(rec_loa.keys()) + list(rec_reest.keys()) + list(rec_exec.keys())
        + list(desp_loa.keys()) + list(desp_reest.keys()) + list(desp_exec.keys())
    ))

    linhas = []
    for fonte in todas_fontes:
        r_loa = rec_loa.get(fonte, 0)
        r_reest = rec_reest.get(fonte, 0)
        r_exec = rec_exec.get(fonte, 0)
        d_loa = desp_loa.get(fonte, 0)
        d_reest = desp_reest.get(fonte, 0)
        d_exec = desp_exec.get(fonte, 0)

        linhas.append({
            "fonte": fonte,
            "receita_loa": r_loa,
            "receita_reest": r_reest,
            "receita_exec": r_exec,
            "despesa_loa": d_loa,
            "despesa_reest": d_reest,
            "despesa_exec": d_exec,
            "resultado_loa": r_loa - d_loa,
            "resultado_reest": r_reest - d_reest,
            "resultado_exec": r_exec - d_exec,
        })

    # Ordena por valor total da reestimativa (descendente)
    linhas.sort(key=lambda x: abs(x["receita_reest"]) + abs(x["despesa_reest"]), reverse=True)

    json.dump({"ano": ANO_CORRENTE, "linhas": linhas}, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
