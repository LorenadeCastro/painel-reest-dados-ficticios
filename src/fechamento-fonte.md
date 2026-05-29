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
    resultado_reest: r_reest - d_reest
  };
}).sort((a, b) => Math.abs(b.receita_reest + b.despesa_reest) - Math.abs(a.receita_reest + a.despesa_reest));
```

## Filtros

```js
const buscaInput = Inputs.search(linhasFonte, { placeholder: "Digite o nome da fonte..." });
const buscaFonte = view(buscaInput);
```

<div class="qlik-filtros-grid">
  <div class="qlik-filtro">
    <div class="qlik-filtro-titulo">FILTRAR FONTE</div>
    <div class="qlik-filtro-corpo">${buscaInput}</div>
  </div>
</div>

```js
const totRecLoa = d3.sum(buscaFonte, d => d.receita_loa);
const totRecReest = d3.sum(buscaFonte, d => d.receita_reest);
const totDespLoa = d3.sum(buscaFonte, d => d.despesa_loa);
const totDespReest = d3.sum(buscaFonte, d => d.despesa_reest);

function formatBRL(v) {
  if (v == null || isNaN(v)) return "—";
  return v.toLocaleString("pt-BR", { style: "currency", currency: "BRL", maximumFractionDigits: 0 });
}
function fmt(v) {
  if (v == null || isNaN(v) || v === 0) return "—";
  return v.toLocaleString("pt-BR", { maximumFractionDigits: 0 });
}
function formatVar(novo, antigo) {
  if (!antigo) return "—";
  const pct = ((novo - antigo) / antigo) * 100;
  const sinal = pct >= 0 ? "+" : "";
  const cor = pct >= 0 ? "#1e7d34" : "#c62828";
  return htl.html`<span style="color:${cor}">${sinal}${pct.toFixed(1)}%</span>`;
}
```

## Resumo do ano

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Receita Reestimada</h2>
    <span class="big">${formatBRL(totRecReest)}</span>
    <div class="muted small">Var. vs LOA: ${formatVar(totRecReest, totRecLoa)}</div>
  </div>
  <div class="card">
    <h2>Despesa Reestimada</h2>
    <span class="big">${formatBRL(totDespReest)}</span>
    <div class="muted small">Var. vs LOA: ${formatVar(totDespReest, totDespLoa)}</div>
  </div>
  <div class="card">
    <h2>Resultado Reestimado</h2>
    <span class="big" style="color: ${(totRecReest - totDespReest) >= 0 ? '#1e7d34' : '#c62828'}">${formatBRL(totRecReest - totDespReest)}</span>
    <div class="muted small">Receita − Despesa</div>
  </div>
</div>

## Fechamento por Fonte

```js
const linhasHtml = buscaFonte.map(d => `
  <tr>
    <td>${d.fonte}</td>
    <td>${fmt(d.receita_loa)}</td>
    <td>${fmt(d.receita_reest)}</td>
    <td>${fmt(d.receita_exec)}</td>
    <td>${fmt(d.despesa_loa)}</td>
    <td>${fmt(d.despesa_reest)}</td>
    <td>${fmt(d.despesa_exec)}</td>
    <td>${fmt(d.resultado_reest)}</td>
  </tr>
`).join("");

const linhaTotal = `
  <tr class="total">
    <td>Total (${buscaFonte.length} fontes)</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.receita_loa))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.receita_reest))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.receita_exec))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.despesa_loa))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.despesa_reest))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.despesa_exec))}</td>
    <td>${fmt(d3.sum(buscaFonte, d => d.resultado_reest))}</td>
  </tr>
`;

const wrapper = document.createElement("div");
wrapper.style.maxHeight = "600px";
wrapper.style.overflowY = "auto";
wrapper.innerHTML = `
  <table class="qlik-tabela">
    <caption>FECHAMENTO POR FONTE — Valores em R$ (Ano ${ANO_CORRENTE})</caption>
    <thead>
      <tr>
        <th>Fonte</th>
        <th>Receita LOA</th>
        <th>Receita Reest</th>
        <th>Receita Exec</th>
        <th>Despesa LOA</th>
        <th>Despesa Reest</th>
        <th>Despesa Exec</th>
        <th>Resultado Reest</th>
      </tr>
    </thead>
    <tbody>
      ${linhaTotal}
      ${linhasHtml}
    </tbody>
  </table>
`;
display(wrapper);
```
