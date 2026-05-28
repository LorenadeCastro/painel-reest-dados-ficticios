---
title: Resultado Fiscal
toc: false
---

# Resultado Fiscal

<div class="muted">Comparação entre Execução, LOA e Reestimativa por ano. Dados anonimizados.</div>

```js
// Carrega o JSON gerado pelo data loader Python
const dados = FileAttachment("data/resultado_fiscal.json").json();
```

```js
const series = dados.series;
const anos = dados.anos;
```

## Filtros

```js
// Seletor de anos (multi-select)
const anosSelecionados = view(Inputs.checkbox(anos, {
  label: "Anos",
  value: anos, // todos selecionados por padrão
  format: x => x
}));
```

```js
// Filtra os dados conforme seleção
const seriesFiltradas = series.filter(d => anosSelecionados.includes(d.ano));
```

## Indicadores do último ano

```js
const ultimoAno = anosSelecionados.length
  ? Math.max(...anosSelecionados)
  : Math.max(...anos);
const linhaUltimo = series.find(d => d.ano === ultimoAno) || {};
```

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Receita Reestimada</h2>
    <span class="big">${formatBRL(linhaUltimo.receita_reest || linhaUltimo.receita_exec)}</span>
    <div class="muted small">Ano ${ultimoAno}</div>
  </div>
  <div class="card">
    <h2>Despesa Reestimada</h2>
    <span class="big">${formatBRL(linhaUltimo.despesa_reest || linhaUltimo.despesa_exec_emp)}</span>
    <div class="muted small">Ano ${ultimoAno}</div>
  </div>
  <div class="card">
    <h2>Resultado</h2>
    <span class="big" style="color: ${(linhaUltimo.resultado_reest || linhaUltimo.resultado_exec) >= 0 ? 'green' : 'red'}">
      ${formatBRL(linhaUltimo.resultado_reest || linhaUltimo.resultado_exec)}
    </span>
    <div class="muted small">Receita − Despesa</div>
  </div>
</div>

## Receita vs Despesa por ano

```js
// Reformata para o Plot: long format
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
  x: { label: "Ano", tickFormat: d => d.toString() },
  y: { label: "Valor (R$)", tickFormat: v => formatBRLCompact(v), grid: true },
  color: { legend: true, scheme: "tableau10" },
  marks: [
    Plot.barY(longData, {
      x: "ano",
      y: "valor",
      fill: "tipo",
      fx: "ano",
      tip: true,
      title: d => `${d.tipo}\n${d.ano}: ${formatBRL(d.valor)}`
    }),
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
  x: { label: "Ano", tickFormat: d => d.toString() },
  y: { label: "Resultado (R$)", tickFormat: v => formatBRLCompact(v), grid: true },
  color: { legend: true, scheme: "set2" },
  marks: [
    Plot.barY(resultadoData, {
      x: "ano",
      y: "valor",
      fill: "tipo",
      fx: "tipo",
      tip: true
    }),
    Plot.ruleY([0])
  ]
}));
```

## Tabela detalhada

```js
const tabela = seriesFiltradas.map(d => ({
  Ano: d.ano,
  "Receita Exec": formatBRL(d.receita_exec),
  "Despesa Exec": formatBRL(d.despesa_exec_emp),
  "Resultado Exec": formatBRL(d.resultado_exec),
  "Receita Reest": formatBRL(d.receita_reest),
  "Despesa Reest": formatBRL(d.despesa_reest),
  "Resultado Reest": formatBRL(d.resultado_reest)
}));

display(Inputs.table(tabela, {
  rows: 20,
  format: { Ano: x => x.toString() }
}));
```

```js
// Utilitários de formatação BRL
function formatBRL(v) {
  if (v == null || isNaN(v)) return "—";
  return v.toLocaleString("pt-BR", {
    style: "currency",
    currency: "BRL",
    maximumFractionDigits: 0
  });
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
