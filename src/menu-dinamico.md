---
title: Menu Dinâmico
toc: false
---

# Menu Dinâmico

<div class="muted">Visualização agregada por UO, Função, Fonte e Grupo. Use os filtros à esquerda para refinar.</div>

```js
// Lê o Parquet — DuckDB faz parsing nativo no browser, MUITO rápido
const db = await DuckDBClient.of({ menu: FileAttachment("data/menu_dinamico.parquet") });
```

```js
// Carrega a tabela inteira em memória (cabe tranquilo: ~340KB)
const dados = await db.query("SELECT * FROM menu");
const dadosArr = Array.from(dados);
```

```js
// Extrai listas únicas para os filtros
const anos = [...new Set(dadosArr.map(d => d.ANO))].sort();
const ufs = [...new Set(dadosArr.map(d => d.UO_SIGLA))].sort();
const poderes = [...new Set(dadosArr.map(d => d.UO_PODER).filter(Boolean))].sort();
const funcoes = [...new Set(dadosArr.map(d => d.FUNCAO_DESC).filter(Boolean))].sort();
const fonteCats = [...new Set(dadosArr.map(d => d.FONTE_CATEGORIA).filter(Boolean))].sort();
const tipos = [...new Set(dadosArr.map(d => d.TIPO))].sort();
```

## Filtros

<div class="grid grid-cols-3">
  <div>${anoInput}</div>
  <div>${tipoInput}</div>
  <div>${poderInput}</div>
</div>

<div class="grid grid-cols-3">
  <div>${uoInput}</div>
  <div>${funcaoInput}</div>
  <div>${fonteCatInput}</div>
</div>

```js
const anoInput = Inputs.checkbox(anos, { label: "Ano", value: anos });
const tipoInput = Inputs.checkbox(tipos, { label: "Tipo", value: tipos });
const poderInput = Inputs.checkbox(poderes, { label: "Poder", value: poderes });
const uoInput = Inputs.select(["(todas)"].concat(ufs), { label: "UO Sigla", value: "(todas)" });
const funcaoInput = Inputs.select(["(todas)"].concat(funcoes), { label: "Função", value: "(todas)" });
const fonteCatInput = Inputs.select(["(todas)"].concat(fonteCats), { label: "Categoria Fonte", value: "(todas)" });

const anoSel = view(anoInput);
const tipoSel = view(tipoInput);
const poderSel = view(poderInput);
const uoSel = view(uoInput);
const funcaoSel = view(funcaoInput);
const fonteCatSel = view(fonteCatInput);
```

```js
// Aplica os filtros
const filtrado = dadosArr.filter(d =>
  anoSel.includes(d.ANO) &&
  tipoSel.includes(d.TIPO) &&
  poderSel.includes(d.UO_PODER) &&
  (uoSel === "(todas)" || d.UO_SIGLA === uoSel) &&
  (funcaoSel === "(todas)" || d.FUNCAO_DESC === funcaoSel) &&
  (fonteCatSel === "(todas)" || d.FONTE_CATEGORIA === fonteCatSel)
);
```

## Resumo

```js
const totalGeral = filtrado.reduce((s, d) => s + (d.valor || 0), 0);
const totalReceita = filtrado.filter(d => d.TIPO === "Receita").reduce((s, d) => s + (d.valor || 0), 0);
const totalDespesa = filtrado.filter(d => d.TIPO === "Despesa").reduce((s, d) => s + (d.valor || 0), 0);
```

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

## Tabela dinâmica

```js
// Agrega o que foi filtrado pelas dimensões mais úteis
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

## Gráfico: valores por UO (top 15)

```js
const porUO = d3.rollups(
  filtrado,
  v => d3.sum(v, d => d.valor),
  d => d.UO_SIGLA, d => d.TIPO
).flatMap(([uo, tipos]) => tipos.map(([tipo, valor]) => ({ uo, tipo, valor })));

// Pega top 15 UOs por valor absoluto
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
    Plot.barX(porUOTop, {
      x: "valor",
      y: "uo",
      fill: "tipo",
      tip: true,
      title: d => `${d.uo} — ${d.tipo}: ${formatBRL(d.valor)}`
    }),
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
