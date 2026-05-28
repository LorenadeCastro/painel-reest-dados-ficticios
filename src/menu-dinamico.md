---
title: Menu Dinâmico
toc: false
---

# Menu Dinâmico

<div class="muted">Visualização agregada por UO, Função, Fonte e Grupo. Use os filtros para refinar.</div>

```js
import { loadGzCsv } from "./components/loadGz.js";

// Carrega despesa e receita em paralelo
const [despesaRaw, receitaRaw] = await Promise.all([
  loadGzCsv(FileAttachment("data/exec_desp_csv.gz")),
  loadGzCsv(FileAttachment("data/exec_rec_csv.gz"))
]);
```

```js
// Normaliza os dois conjuntos para um schema único (long format)
const despesa = despesaRaw.map(d => ({
  ANO: +d.ANO,
  UO_SIGLA: d.UO_SIGLA,
  UO_PODER: d.UO_PODER,
  FUNCAO_DESC: d.FUNCAO_DESC,
  FONTE_CATEGORIA: d.FONTE_CATEGORIA,
  GRUPO_DESC: d.GRUPO_DESC,
  TIPO: "Despesa",
  valor: +d.VL_EMP || 0
}));

const receita = receitaRaw.map(d => ({
  ANO: +d.ANO,
  UO_SIGLA: d.UO_SIGLA,
  UO_PODER: d.UO_PODER,
  FUNCAO_DESC: null,
  FONTE_CATEGORIA: d.FONTE_CATEGORIA,
  GRUPO_DESC: null,
  TIPO: "Receita",
  valor: +d.VL_EFET_AJUST || 0
}));

const dadosArr = despesa.concat(receita);

// Listas únicas para os filtros
const anos = [...new Set(dadosArr.map(d => d.ANO))].filter(a => !isNaN(a)).sort();
const ufs = [...new Set(dadosArr.map(d => d.UO_SIGLA).filter(Boolean))].sort();
const poderes = [...new Set(dadosArr.map(d => d.UO_PODER).filter(Boolean))].sort();
const funcoes = [...new Set(dadosArr.map(d => d.FUNCAO_DESC).filter(Boolean))].sort();
const fonteCats = [...new Set(dadosArr.map(d => d.FONTE_CATEGORIA).filter(Boolean))].sort();
const tipos = [...new Set(dadosArr.map(d => d.TIPO))].sort();
```

## Filtros

```js
const anoSel = view(Inputs.checkbox(anos, { label: "Ano", value: anos, format: x => x.toString() }));
```

```js
const tipoSel = view(Inputs.checkbox(tipos, { label: "Tipo", value: tipos }));
```

```js
const poderSel = view(Inputs.checkbox(poderes, { label: "Poder", value: poderes }));
```

```js
const uoSel = view(Inputs.select(["(todas)"].concat(ufs), { label: "UO Sigla", value: "(todas)" }));
```

```js
const funcaoSel = view(Inputs.select(["(todas)"].concat(funcoes), { label: "Função", value: "(todas)" }));
```

```js
const fonteCatSel = view(Inputs.select(["(todas)"].concat(fonteCats), { label: "Categoria Fonte", value: "(todas)" }));
```

```js
const filtrado = dadosArr.filter(d =>
  anoSel.includes(d.ANO) &&
  tipoSel.includes(d.TIPO) &&
  poderSel.includes(d.UO_PODER) &&
  (uoSel === "(todas)" || d.UO_SIGLA === uoSel) &&
  (funcaoSel === "(todas)" || d.FUNCAO_DESC === funcaoSel) &&
  (fonteCatSel === "(todas)" || d.FONTE_CATEGORIA === fonteCatSel)
);

const totalReceita = filtrado.filter(d => d.TIPO === "Receita").reduce((s, d) => s + d.valor, 0);
const totalDespesa = filtrado.filter(d => d.TIPO === "Despesa").reduce((s, d) => s + d.valor, 0);
```

## Resumo

<div class="grid grid-cols-3">
  <div class="card">
    <h2>Linhas filtradas</h2>
    <span class="big">${filtrado.length.toLocaleString("pt-BR")}</span>
  </div>
  <div class="card">
    <h2>Total Receita</h2>
    <span class="big" style="color:#1e88e5">${formatBRL(totalReceita)}</span>
  </div>
  <div class="card">
    <h2>Total Despesa</h2>
    <span class="big" style="color:#e53935">${formatBRL(totalDespesa)}</span>
  </div>
</div>

## Tabela agregada

```js
const agrupado = d3.rollups(
  filtrado,
  v => d3.sum(v, d => d.valor),
  d => d.ANO, d => d.UO_SIGLA, d => d.TIPO
).flatMap(([ano, uos]) =>
  uos.flatMap(([uo, tipos]) =>
    tipos.map(([tipo, valor]) => ({ Ano: ano, "UO Sigla": uo, Tipo: tipo, Valor: valor }))
  )
).sort((a, b) => b.Valor - a.Valor);

display(Inputs.table(agrupado, {
  rows: 30,
  format: {
    Valor: v => formatBRL(v),
    Ano: x => x.toString()
  }
}));
```

## Top 15 UOs (filtrados)

```js
const porUO = d3.rollups(
  filtrado,
  v => d3.sum(v, d => d.valor),
  d => d.UO_SIGLA, d => d.TIPO
).flatMap(([uo, tipos]) => tipos.map(([tipo, valor]) => ({ uo, tipo, valor })));

const topUOs = Array.from(
  d3.rollup(porUO, v => d3.sum(v, d => Math.abs(d.valor)), d => d.uo).entries()
).sort((a, b) => b[1] - a[1]).slice(0, 15).map(d => d[0]);

const porUOTop = porUO.filter(d => topUOs.includes(d.uo));

display(Plot.plot({
  marginLeft: 100,
  width: 900,
  height: 500,
  x: { label: "Valor (R$)", tickFormat: v => formatBRLCompact(v), grid: true },
  y: { label: null, domain: topUOs },
  color: { legend: true, scheme: "tableau10" },
  marks: [
    Plot.barX(porUOTop, { x: "valor", y: "uo", fill: "tipo", tip: true }),
    Plot.ruleX([0])
  ]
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
