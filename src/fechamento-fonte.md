---
title: Fechamento por Fonte
toc: false
---

# Fechamento por Fonte

```js
import { loadGzCsv } from "./components/loadGz.js";

const ANO_CORRENTE = 2026;

const [recLoa, recReest, recExec, despLoa, despReest, despExec] = await Promise.all([
  loadGzCsv(FileAttachment("data/loa_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/reest_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/exec_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/loa_desp_csv.gz")),
  loadGzCsv(FileAttachment("data/reest_desp_csv.gz")),
  loadGzCsv(FileAttachment("data/exec_desp_csv.gz")),
]);
```

<div class="muted">Comparação por fonte de recurso entre LOA, Reestimativa e Execução para o ano ${ANO_CORRENTE}.</div>

```js
// Agrega por FONTE_DESC para o ano corrente
function agregarPorFonte(linhas, colValor) {
  const filtradas = linhas.filter(d => +d.ANO === ANO_CORRENTE);
  return d3.rollup(
    filtradas,
    v => d3.sum(v, d => +d[colValor] || 0),
    d => d.FONTE_DESC
  );
}

const aRecLoa = agregarPorFonte(recLoa, "VL_LOA_REC");
const aRecReest = agregarPorFonte(recReest, "VL_REEST_REC");
const aRecExec = agregarPorFonte(recExec, "VL_EFET_AJUST");
const aDespLoa = agregarPorFonte(despLoa, "VL_LOA_DESP");
const aDespReest = agregarPorFonte(despReest, "VL_REEST_DESP");
const aDespExec = agregarPorFonte(despExec, "VL_EMP");

const todasFontes = Array.from(new Set([
  ...aRecLoa.keys(), ...aRecReest.keys(), ...aRecExec.keys(),
  ...aDespLoa.keys(), ...aDespReest.keys(), ...aDespExec.keys()
])).filter(Boolean).sort();

const linhasFonte = todasFontes.map(fonte => {
  const r_loa = aRecLoa.get(fonte) || 0;
  const r_reest = aRecReest.get(fonte) || 0;
  const r_exec = aRecExec.get(fonte) || 0;
  const d_loa = aDespLoa.get(fonte) || 0;
  const d_reest = aDespReest.get(fonte) || 0;
  const d_exec = aDespExec.get(fonte) || 0;
  return {
    fonte,
    receita_loa: r_loa, receita_reest: r_reest, receita_exec: r_exec,
    despesa_loa: d_loa, despesa_reest: d_reest, despesa_exec: d_exec,
    resultado_loa: r_loa - d_loa,
    resultado_reest: r_reest - d_reest,
    resultado_exec: r_exec - d_exec
  };
}).sort((a, b) => Math.abs(b.receita_reest + b.despesa_reest) - Math.abs(a.receita_reest + a.despesa_reest));
```

## Filtros

```js
const buscaFonte = view(Inputs.search(linhasFonte, {
  label: "Filtrar fonte",
  placeholder: "Digite o nome da fonte..."
}));
```

```js
const tipoVis = view(Inputs.radio(
  ["Receita", "Despesa", "Resultado"],
  { label: "Visualizar", value: "Receita" }
));
```

```js
const topN = view(Inputs.range([5, 50], { value: 15, step: 5, label: "Top N fontes" }));
```

```js
const totRecLoa = d3.sum(buscaFonte, d => d.receita_loa);
const totRecReest = d3.sum(buscaFonte, d => d.receita_reest);
const totDespLoa = d3.sum(buscaFonte, d => d.despesa_loa);
const totDespReest = d3.sum(buscaFonte, d => d.despesa_reest);
```

## Resumo do ano

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Receita LOA → Reest</h2>
    <span class="big">${formatBRL(totRecReest)}</span>
    <div class="muted small">Variação: ${formatVar(totRecReest, totRecLoa)}</div>
  </div>
  <div class="card">
    <h2>Despesa LOA → Reest</h2>
    <span class="big">${formatBRL(totDespReest)}</span>
    <div class="muted small">Variação: ${formatVar(totDespReest, totDespLoa)}</div>
  </div>
  <div class="card">
    <h2>Resultado Reest</h2>
    <span class="big" style="color: ${(totRecReest - totDespReest) >= 0 ? 'green' : 'red'}">
      ${formatBRL(totRecReest - totDespReest)}
    </span>
  </div>
</div>

## Top ${topN} fontes — ${tipoVis}

```js
const campoMap = {
  Receita: ["receita_loa", "receita_reest", "receita_exec"],
  Despesa: ["despesa_loa", "despesa_reest", "despesa_exec"],
  Resultado: ["resultado_loa", "resultado_reest", "resultado_exec"]
};
const [campoLoa, campoReest, campoExec] = campoMap[tipoVis];

const top = [...buscaFonte]
  .sort((a, b) => Math.abs(b[campoReest]) - Math.abs(a[campoReest]))
  .slice(0, topN);

const longTop = top.flatMap(d => [
  { fonte: d.fonte, etapa: "LOA", valor: d[campoLoa] },
  { fonte: d.fonte, etapa: "Reestimativa", valor: d[campoReest] },
  { fonte: d.fonte, etapa: "Execução", valor: d[campoExec] }
]);

display(Plot.plot({
  marginLeft: 100,
  width: 900,
  height: Math.max(300, topN * 25),
  x: { label: `${tipoVis} (R$)`, tickFormat: v => formatBRLCompact(v), grid: true },
  y: { label: null, domain: top.map(d => d.fonte) },
  color: {
    legend: true,
    domain: ["LOA", "Reestimativa", "Execução"],
    range: ["#90caf9", "#1e88e5", "#0d47a1"]
  },
  marks: [
    Plot.barX(longTop, { x: "valor", y: "fonte", fill: "etapa", fy: "fonte", tip: true }),
    Plot.ruleX([0])
  ]
}));
```

## Tabela completa

```js
const tabela = buscaFonte.map(d => ({
  Fonte: d.fonte,
  "Receita LOA": d.receita_loa,
  "Receita Reest": d.receita_reest,
  "Receita Exec": d.receita_exec,
  "Despesa LOA": d.despesa_loa,
  "Despesa Reest": d.despesa_reest,
  "Despesa Exec": d.despesa_exec,
  "Resultado Reest": d.resultado_reest
}));

display(Inputs.table(tabela, {
  rows: 25,
  format: {
    "Receita LOA": formatBRL,
    "Receita Reest": formatBRL,
    "Receita Exec": formatBRL,
    "Despesa LOA": formatBRL,
    "Despesa Reest": formatBRL,
    "Despesa Exec": formatBRL,
    "Resultado Reest": formatBRL
  },
  sort: "Receita Reest",
  reverse: true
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

function formatVar(novo, antigo) {
  if (!antigo) return "—";
  const pct = ((novo - antigo) / antigo) * 100;
  const sinal = pct >= 0 ? "+" : "";
  const cor = pct >= 0 ? "green" : "red";
  return htl.html`<span style="color:${cor}">${sinal}${pct.toFixed(1)}%</span>`;
}
```
