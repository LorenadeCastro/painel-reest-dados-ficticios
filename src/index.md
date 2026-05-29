---
title: Resultado Fiscal
toc: false
---

# Resultado Fiscal

<div class="muted">Comparação entre Execução, LOA e Reestimativa por ano. Dados anonimizados.</div>

```js
import { loadGzCsv } from "./components/loadGz.js";

const [recExec, despExec, recLoa, despLoa, recReest, despReest] = await Promise.all([
  loadGzCsv(FileAttachment("data/exec_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/exec_desp_csv.gz")),
  loadGzCsv(FileAttachment("data/loa_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/loa_desp_csv.gz")),
  loadGzCsv(FileAttachment("data/reest_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/reest_desp_csv.gz")),
]);
```

```js
function somarPorAno(linhas, colValor) {
  return d3.rollup(linhas, v => d3.sum(v, d => +d[colValor] || 0), d => +d.ANO);
}

const sRecExec = somarPorAno(recExec, "VL_EFET_AJUST");
const sDespExecEmp = somarPorAno(despExec, "VL_EMP");
const sDespExecLiq = somarPorAno(despExec, "VL_LIQ");
const sDespExecPago = somarPorAno(despExec, "VL_PAGO_FIN");
const sRecLoa = somarPorAno(recLoa, "VL_LOA_REC");
const sDespLoa = somarPorAno(despLoa, "VL_LOA_DESP");
const sRecReest = somarPorAno(recReest, "VL_REEST_REC");
const sDespReest = somarPorAno(despReest, "VL_REEST_DESP");

const anos = Array.from(new Set([
  ...sRecExec.keys(), ...sDespExecEmp.keys(),
  ...sRecLoa.keys(), ...sDespLoa.keys(),
  ...sRecReest.keys(), ...sDespReest.keys()
])).filter(a => a && !isNaN(a)).sort((a,b) => a-b);

const series = anos.map(ano => {
  const d = {
    ano,
    receita_exec: sRecExec.get(ano) || 0,
    despesa_exec_emp: sDespExecEmp.get(ano) || 0,
    despesa_exec_liq: sDespExecLiq.get(ano) || 0,
    despesa_exec_pago: sDespExecPago.get(ano) || 0,
    receita_loa: sRecLoa.get(ano) || 0,
    despesa_loa: sDespLoa.get(ano) || 0,
    receita_reest: sRecReest.get(ano) || 0,
    despesa_reest: sDespReest.get(ano) || 0,
  };
  d.resultado_exec = d.receita_exec - d.despesa_exec_emp;
  d.resultado_loa = d.receita_loa - d.despesa_loa;
  d.resultado_reest = d.receita_reest - d.despesa_reest;
  return d;
});

const ultimoAno = Math.max(...anos);
const linhaUltimo = series.find(d => d.ano === ultimoAno) || {};
const recDestaque = linhaUltimo.receita_reest || linhaUltimo.receita_exec;
const despDestaque = linhaUltimo.despesa_reest || linhaUltimo.despesa_exec_emp;
const resDestaque = recDestaque - despDestaque;
```

## Indicadores do último ano (${ultimoAno})

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Receita</h2>
    <span class="big">${formatBRL(recDestaque)}</span>
    <div class="muted small">${linhaUltimo.receita_reest ? "Reestimada" : "Executada"}</div>
  </div>
  <div class="card">
    <h2>Despesa</h2>
    <span class="big">${formatBRL(despDestaque)}</span>
    <div class="muted small">${linhaUltimo.despesa_reest ? "Reestimada" : "Empenhada"}</div>
  </div>
  <div class="card">
    <h2>Resultado</h2>
    <span class="big" style="color: ${resDestaque >= 0 ? '#1e7d34' : '#c62828'}">${formatBRL(resDestaque)}</span>
    <div class="muted small">Receita − Despesa</div>
  </div>
</div>

## Comparativo Anual

```js
// Tabela completa com todos os anos
function fmt(v) {
  if (v == null || isNaN(v) || v === 0) return "—";
  return v.toLocaleString("pt-BR", { maximumFractionDigits: 0 });
}

const linhasTabela = series.map(d => `
  <tr>
    <td>${d.ano}</td>
    <td>${fmt(d.receita_exec)}</td>
    <td>${fmt(d.despesa_exec_emp)}</td>
    <td>${fmt(d.resultado_exec)}</td>
    <td>${fmt(d.receita_loa)}</td>
    <td>${fmt(d.despesa_loa)}</td>
    <td>${fmt(d.receita_reest)}</td>
    <td>${fmt(d.despesa_reest)}</td>
    <td>${fmt(d.resultado_reest)}</td>
  </tr>
`).join("");

const totalReceitaExec = d3.sum(series, d => d.receita_exec);
const totalDespesaExec = d3.sum(series, d => d.despesa_exec_emp);
const totalResultadoExec = totalReceitaExec - totalDespesaExec;

const linhaTotal = `
  <tr class="total">
    <td>Total</td>
    <td>${fmt(totalReceitaExec)}</td>
    <td>${fmt(totalDespesaExec)}</td>
    <td>${fmt(totalResultadoExec)}</td>
    <td>${fmt(d3.sum(series, d => d.receita_loa))}</td>
    <td>${fmt(d3.sum(series, d => d.despesa_loa))}</td>
    <td>${fmt(d3.sum(series, d => d.receita_reest))}</td>
    <td>${fmt(d3.sum(series, d => d.despesa_reest))}</td>
    <td>${fmt(d3.sum(series, d => d.resultado_reest))}</td>
  </tr>
`;

const wrapper = document.createElement("div");
wrapper.innerHTML = `
  <table class="qlik-tabela">
    <caption>RESULTADO FISCAL — Valores em R$</caption>
    <thead>
      <tr>
        <th>Ano</th>
        <th>Receita Exec</th>
        <th>Despesa Exec</th>
        <th>Resultado Exec</th>
        <th>Receita LOA</th>
        <th>Despesa LOA</th>
        <th>Receita Reest</th>
        <th>Despesa Reest</th>
        <th>Resultado Reest</th>
      </tr>
    </thead>
    <tbody>
      ${linhaTotal}
      ${linhasTabela}
    </tbody>
  </table>
`;
display(wrapper);
```

```js
function formatBRL(v) {
  if (v == null || isNaN(v)) return "—";
  return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 });
}
```
