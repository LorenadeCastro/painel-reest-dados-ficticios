---
title: Fechamento por Fonte
toc: false
---

# Fechamento por Fonte

```js
const dados = FileAttachment("data/fechamento_fonte.json").json();
```

<div class="muted">Comparação por fonte de recurso entre LOA, Reestimativa e Execução para o ano ${dados.ano}.</div>

## Filtros

```js
const buscaFonte = view(Inputs.search(dados.linhas, {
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

## Resumo do ano

```js
const linhas = buscaFonte; // já vem filtrado pelo Inputs.search
const totRecLoa = d3.sum(linhas, d => d.receita_loa);
const totRecReest = d3.sum(linhas, d => d.receita_reest);
const totRecExec = d3.sum(linhas, d => d.receita_exec);
const totDespLoa = d3.sum(linhas, d => d.despesa_loa);
const totDespReest = d3.sum(linhas, d => d.despesa_reest);
const totDespExec = d3.sum(linhas, d => d.despesa_exec);
```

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
    <div class="muted small">Receita − Despesa</div>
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

const top = [...linhas]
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
    Plot.barX(longTop, {
      x: "valor",
      y: "fonte",
      fill: "etapa",
      fy: "fonte",
      tip: true
    }),
    Plot.ruleX([0])
  ]
}));
```

## Tabela completa

```js
const tabela = linhas.map(d => ({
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
