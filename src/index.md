---
title: Resultado Fiscal
toc: false
---

# Resultado Fiscal

<div class="muted">Comparação entre Execução, LOA e Reestimativa por ano. Dados anonimizados.</div>

```js
import { loadGzCsv } from "./components/loadGz.js";

// Carrega os 6 arquivos em paralelo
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
// Agrupa um array por ANO e soma uma coluna de valor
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
```

## Filtros

```js
const anosSelecionados = view(Inputs.checkbox(anos, {
  label: "Anos",
  value: anos,
  format: x => x.toString()
}));
```

```js
const seriesFiltradas = series.filter(d => anosSelecionados.includes(d.ano));
const ultimoAno = anosSelecionados.length ? Math.max(...anosSelecionados) : Math.max(...anos);
const linhaUltimo = series.find(d => d.ano === ultimoAno) || {};
```

## Indicadores do último ano (${ultimoAno})

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Receita Reestimada</h2>
    <span class="big">${formatBRL(linhaUltimo.receita_reest || linhaUltimo.receita_exec)}</span>
  </div>
  <div class="card">
    <h2>Despesa Reestimada</h2>
    <span class="big">${formatBRL(linhaUltimo.despesa_reest || linhaUltimo.despesa_exec_emp)}</span>
  </div>
  <div class="card">
    <h2>Resultado</h2>
    <span class="big" style="color: ${(linhaUltimo.resultado_reest || linhaUltimo.resultado_exec) >= 0 ? 'green' : 'red'}">
      ${formatBRL(linhaUltimo.resultado_reest || linhaUltimo.resultado_exec)}
    </span>
  </div>
</div>

## Receita vs Despesa por ano

```js
const longData = seriesFiltradas.flatMap(d => [
  { ano: d.ano, tipo: "Receita (Exec)", valor: d.receita_exec },
  { ano: d.ano, tipo: "Despesa (Exec)", valor: d.despesa_exec_emp },
  { ano: d.ano, tipo: "Receita (Reest)", valor: d.receita_reest },
  { ano: d.ano, tipo: "Despesa (Reest)", valor: d.despesa_reest }
]).filter(d => d.valor > 0);

display(Plot.plot({
  marginLeft: 80,
  width: 900,
  height: 400,
  y: { label: "Valor (R$)", tickFormat: v => formatBRLCompact(v), grid: true },
  color: { legend: true, scheme: "tableau10" },
  fx: { label: "Ano" },
  x: { axis: null },
  marks: [
    Plot.barY(longData, { x: "tipo", y: "valor", fill: "tipo", fx: "ano", tip: true }),
    Plot.ruleY([0])
  ]
}));
```

## Resultado Fiscal (Receita − Despesa)

```js
const resultadoData = seriesFiltradas.flatMap(d => [
  { ano: d.ano, tipo: "Execução", valor: d.resultado_exec },
  { ano: d.ano, tipo: "LOA", valor: d.resultado_loa },
  { ano: d.ano, tipo: "Reestimativa", valor: d.resultado_reest }
]).filter(d => d.valor !== 0);

display(Plot.plot({
  marginLeft: 80,
  width: 900,
  height: 350,
  y: { label: "Resultado (R$)", tickFormat: v => formatBRLCompact(v), grid: true },
  color: { legend: true, scheme: "set2" },
  fx: { label: "Ano" },
  x: { axis: null },
  marks: [
    Plot.barY(resultadoData, { x: "tipo", y: "valor", fill: "tipo", fx: "ano", tip: true }),
    Plot.ruleY([0])
  ]
}));
```

## Tabela detalhada

```js
const tabela = seriesFiltradas.map(d => ({
  Ano: d.ano,
  "Receita Exec": d.receita_exec,
  "Despesa Exec": d.despesa_exec_emp,
  "Resultado Exec": d.resultado_exec,
  "Receita Reest": d.receita_reest,
  "Despesa Reest": d.despesa_reest,
  "Resultado Reest": d.resultado_reest
}));

display(Inputs.table(tabela, {
  rows: 20,
  format: {
    Ano: x => x.toString(),
    "Receita Exec": formatBRL,
    "Despesa Exec": formatBRL,
    "Resultado Exec": formatBRL,
    "Receita Reest": formatBRL,
    "Despesa Reest": formatBRL,
    "Resultado Reest": formatBRL
  }
}));
```

```js
function formatBRL(v) {
  if (v == null || isNaN(v)) return "—";
  return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 });
}

function formatBRLCompact(v) {
  if (v == null || isNaN(v)) return "—";
  const abs = Math.abs(v);
  if (abs >= 1e9) return `R$ ${(v/1e9).toFixed(1)}bi`;
  if (abs >= 1e6) return `R$ ${(v/1e6).toFixed(1)}mi`;
  if (abs >= 1e3) return `R$ ${(v/1e3).toFixed(0)}mil`;
  return `R$ ${v.toFixed(0)}`;
}
```
