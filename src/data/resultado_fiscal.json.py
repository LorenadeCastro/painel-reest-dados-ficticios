"""
Data loader: Resultado Fiscal

Lê os arquivos .csv.gz e gera um JSON com receita e despesa agregadas por ano,
distinguindo Execução (real), LOA (lei orçamentária) e Reestimativa.

Saída: JSON impresso em stdout (capturado pelo Observable Framework).
"""

import sys
import json
from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).parent

# Configuração padrão de leitura — os CSVs usam ; como separador e vírgula como decimal
READ_OPTS = {
    "sep": ";",
    "compression": "gzip",
    "decimal": ",",
    "low_memory": False,
}


def carregar(nome_arquivo: str, colunas: list[str]) -> pd.DataFrame:
    """Lê um .csv.gz selecionando apenas as colunas necessárias (economiza memória)."""
    caminho = DATA_DIR / nome_arquivo
    return pd.read_csv(caminho, usecols=colunas, **READ_OPTS)


def agregar_por_ano(df: pd.DataFrame, col_valor: str, filtro_primario: bool = True) -> dict:
    """Agrupa por ano e soma o valor. Opcionalmente filtra apenas primário."""
    if filtro_primario and "PRIMARIO" in df.columns:
        df = df[df["PRIMARIO"].astype(str).str.upper() == "TRUE"]
    df["ANO"] = df["ANO"].astype(float).astype(int)
    agrupado = df.groupby("ANO")[col_valor].sum().sort_index()
    return {int(k): float(v) for k, v in agrupado.items()}


def main():
    # === EXECUÇÃO ===
    # Receita executada
    rec_exec = carregar("exec_rec_csv.gz", ["ANO", "VL_EFET_AJUST", "PRIMARIO"])
    receita_exec = agregar_por_ano(rec_exec, "VL_EFET_AJUST")

    # Despesa executada (usando VL_EMP = empenhado)
    desp_exec = carregar("exec_desp_csv.gz", ["ANO", "VL_EMP", "VL_LIQ", "VL_PAGO_FIN", "PRIMARIO"])
    despesa_exec_emp = agregar_por_ano(desp_exec, "VL_EMP")
    despesa_exec_liq = agregar_por_ano(desp_exec, "VL_LIQ")
    despesa_exec_pago = agregar_por_ano(desp_exec, "VL_PAGO_FIN")

    # === LOA ===
    rec_loa = carregar("loa_rec_csv.gz", ["ANO", "VL_LOA_REC", "PRIMARIO"])
    rec_loa["ANO"] = rec_loa["ANO"].astype(float).astype(int)
    receita_loa = agregar_por_ano(rec_loa, "VL_LOA_REC")

    desp_loa = carregar("loa_desp_csv.gz", ["ANO", "VL_LOA_DESP", "PRIMARIO"])
    desp_loa["ANO"] = desp_loa["ANO"].astype(float).astype(int)
    despesa_loa = agregar_por_ano(desp_loa, "VL_LOA_DESP")

    # === REESTIMATIVA ===
    rec_reest = carregar("reest_rec_csv.gz", ["ANO", "VL_REEST_REC", "PRIMARIO"])
    receita_reest = agregar_por_ano(rec_reest, "VL_REEST_REC")

    desp_reest = carregar("reest_desp_csv.gz", ["ANO", "VL_REEST_DESP", "PRIMARIO"])
    despesa_reest = agregar_por_ano(desp_reest, "VL_REEST_DESP")

    # === ESTRUTURA FINAL ===
    # Coleta todos os anos presentes em qualquer série
    todos_anos = sorted(set(
        list(receita_exec.keys())
        + list(despesa_exec_emp.keys())
        + list(receita_loa.keys())
        + list(despesa_loa.keys())
        + list(receita_reest.keys())
        + list(despesa_reest.keys())
    ))

    series = []
    for ano in todos_anos:
        rec_e = receita_exec.get(ano, 0)
        desp_e = despesa_exec_emp.get(ano, 0)
        rec_l = receita_loa.get(ano, 0)
        desp_l = despesa_loa.get(ano, 0)
        rec_r = receita_reest.get(ano, 0)
        desp_r = despesa_reest.get(ano, 0)

        series.append({
            "ano": ano,
            "receita_exec": rec_e,
            "despesa_exec_emp": desp_e,
            "despesa_exec_liq": despesa_exec_liq.get(ano, 0),
            "despesa_exec_pago": despesa_exec_pago.get(ano, 0),
            "resultado_exec": rec_e - desp_e,
            "receita_loa": rec_l,
            "despesa_loa": desp_l,
            "resultado_loa": rec_l - desp_l,
            "receita_reest": rec_r,
            "despesa_reest": desp_r,
            "resultado_reest": rec_r - desp_r,
        })

    json.dump({"anos": todos_anos, "series": series}, sys.stdout, ensure_ascii=False)


if __name__ == "__main__":
    main()
