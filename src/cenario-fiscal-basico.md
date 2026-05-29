---
title: Cenário Fiscal Básico
toc: false
---

# Cenário Fiscal Básico

<div class="muted">Receita por nível hierárquico, com comparação entre execução passada, LOA e Reestimativa para o ano corrente.</div>

```js
import { loadGzCsv } from "./components/loadGz.js";

const ANO_CORRENTE = 2026;

const [recExec, recLoa, recReest] = await Promise.all([
  loadGzCsv(FileAttachment("data/exec_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/loa_rec_csv.gz")),
  loadGzCsv(FileAttachment("data/reest_rec_csv.gz")),
]);
```

```js
// Mapeamento de grupos para rótulos legíveis (padrão da receita pública brasileira)
const grupoLabel = {
  "DEM_GRUPO_001": "(I) RECEITAS CORRENTES",
  "DEM_GRUPO_002": "(II) RECEITAS DE CAPITAL",
  "DEM_GRUPO_004": "(III) DEDUÇÕES DA RECEITA CORRENTE",
  "DEM_GRUPO_003": "(IV) RECEITA INTRAORÇAMENTÁRIA"
};
const ordemGrupos = ["DEM_GRUPO_001", "DEM_GRUPO_002", "DEM_GRUPO_004", "DEM_GRUPO_003"];

const anosExec = [...new Set(recExec.map(d => +d.ANO))].filter(a => a && !isNaN(a)).sort();
const anosPassados = anosExec.filter(a => a < ANO_CORRENTE);
```

## Filtros

```js
const ufs = [...new Set(recExec.map(d => d.UO_SIGLA).filter(Boolean))].sort();
const poderes = [...new Set(recExec.map(d => d.UO_PODER).filter(Boolean))].sort();
const fontesCat = [...new Set(recExec.map(d => d.FONTE_CATEGORIA).filter(Boolean))].sort();

const uoInput = Inputs.select(["(todas)", ...ufs], { value: "(todas)" });
const poderInput = Inputs.checkbox(poderes, { value: poderes });
const fonteInput = Inputs.select(["(todas)", ...fontesCat], { value: "(todas)" });

const uoSel = view(uoInput);
const poderSel = view(poderInput);
const fonteSel = view(fonteInput);
```

<div class="qlik-filtros-grid">
  <div class="qlik-filtro">
    <div class="qlik-filtro-titulo">UO SIGLA</div>
    <div class="qlik-filtro-corpo">${uoInput}</div>
  </div>
  <div class="qlik-filtro">
    <div class="qlik-filtro-titulo">UO PODER</div>
    <div class="qlik-filtro-corpo">${poderInput}</div>
  </div>
  <div class="qlik-filtro">
    <div class="qlik-filtro-titulo">FONTE CATEGORIA</div>
    <div class="qlik-filtro-corpo">${fonteInput}</div>
  </div>
</div>

```js
// Aplica filtros nos 3 conjuntos
function aplicarFiltros(linhas) {
  return linhas.filter(d =>
    (uoSel === "(todas)" || d.UO_SIGLA === uoSel) &&
    poderSel.includes(d.UO_PODER) &&
    (fonteSel === "(todas)" || d.FONTE_CATEGORIA === fonteSel)
  );
}
const fRecExec = aplicarFiltros(recExec);
const fRecLoa = aplicarFiltros(recLoa);
const fRecReest = aplicarFiltros(recReest);
```

```js
// Agregações em maps aninhados
function agregaPorGrupoAno(linhas, colValor) {
  return d3.rollup(
    linhas,
    v => d3.sum(v, d => +d[colValor] || 0),
    d => d.DEMONST_GRUPO_REC,
    d => +d.ANO
  );
}
function agregaPorMatrizAno(linhas, colValor) {
  return d3.rollup(
    linhas,
    v => d3.sum(v, d => +d[colValor] || 0),
    d => d.DEMONST_GRUPO_REC,
    d => d.DEMONST_MATRIZ_REC,
    d => +d.ANO
  );
}

const execPorGrupo = agregaPorGrupoAno(fRecExec, "VL_EFET_AJUST");
const loaPorGrupo = agregaPorGrupoAno(fRecLoa, "VL_LOA_REC");
const reestPorGrupo = agregaPorGrupoAno(fRecReest, "VL_REEST_REC");

const execPorMatriz = agregaPorMatrizAno(fRecExec, "VL_EFET_AJUST");
const loaPorMatriz = agregaPorMatrizAno(fRecLoa, "VL_LOA_REC");
const reestPorMatriz = agregaPorMatrizAno(fRecReest, "VL_REEST_REC");

function getVal(mapa, ...chaves) {
  let cur = mapa;
  for (const k of chaves) {
    if (!cur || !cur.get) return 0;
    cur = cur.get(k);
  }
  return cur || 0;
}

// Totais gerais
const totaisExecAno = {};
for (const ano of anosPassados) {
  totaisExecAno[ano] = ordemGrupos.reduce((s, g) => s + getVal(execPorGrupo, g, ano), 0);
}
const totalExecCorrente = ordemGrupos.reduce((s, g) => s + getVal(execPorGrupo, g, ANO_CORRENTE), 0);
const totalLoaCorrente = ordemGrupos.reduce((s, g) => s + getVal(loaPorGrupo, g, ANO_CORRENTE), 0);
const totalReestCorrente = ordemGrupos.reduce((s, g) => s + getVal(reestPorGrupo, g, ANO_CORRENTE), 0);
```

```js
function fmt(v) {
  if (v == null || isNaN(v) || v === 0) return "—";
  return v.toLocaleString("pt-BR", { maximumFractionDigits: 0 });
}
```

## Receita Fiscal

```js
// Monta uma linha da tabela
function linhaHtml(label, valoresAno, loa, reest, exec, classeCss = "") {
  const tdAnos = anosPassados.map(a => `<td>${fmt(valoresAno[a])}</td>`).join("");
  const diffExecReest = exec - reest;
  const diffReestLoa = reest - loa;
  return `<tr class="${classeCss}">
    <td>${label}</td>
    ${tdAnos}
    <td>${fmt(loa)}</td>
    <td>${fmt(reest)}</td>
    <td>${fmt(exec)}</td>
    <td>${fmt(diffExecReest)}</td>
    <td>${fmt(diffReestLoa)}</td>
  </tr>`;
}

const linhasTabela = [];

// Linha total geral
linhasTabela.push(linhaHtml(
  "Total",
  totaisExecAno,
  totalLoaCorrente,
  totalReestCorrente,
  totalExecCorrente,
  "total"
));

// Para cada grupo, linha do grupo (nível 1) + sublinhas (matrizes, nível 3)
for (const grupo of ordemGrupos) {
  const valExecAno = {};
  for (const a of anosPassados) valExecAno[a] = getVal(execPorGrupo, grupo, a);
  const valLoa = getVal(loaPorGrupo, grupo, ANO_CORRENTE);
  const valReest = getVal(reestPorGrupo, grupo, ANO_CORRENTE);
  const valExec = getVal(execPorGrupo, grupo, ANO_CORRENTE);

  linhasTabela.push(linhaHtml(grupoLabel[grupo], valExecAno, valLoa, valReest, valExec, "nivel-1"));

  const matrizesDoGrupo = execPorMatriz.get(grupo);
  if (matrizesDoGrupo) {
    const matrizes = [...matrizesDoGrupo.keys()].sort();
    for (const matriz of matrizes) {
      const mExecAno = {};
      for (const a of anosPassados) mExecAno[a] = getVal(execPorMatriz, grupo, matriz, a);
      const mLoa = getVal(loaPorMatriz, grupo, matriz, ANO_CORRENTE);
      const mReest = getVal(reestPorMatriz, grupo, matriz, ANO_CORRENTE);
      const mExec = getVal(execPorMatriz, grupo, matriz, ANO_CORRENTE);
      linhasTabela.push(linhaHtml(matriz, mExecAno, mLoa, mReest, mExec, "nivel-3"));
    }
  }
}

const thAnos = anosPassados.map(a => `<th>${a}</th>`).join("");

// Cria a tabela como elemento DOM e exibe
const wrapper = document.createElement("div");
wrapper.innerHTML = `
  <table class="qlik-tabela">
    <caption>RECEITA FISCAL — Valores em R$</caption>
    <thead>
      <tr>
        <th></th>
        ${thAnos}
        <th>LOA ${ANO_CORRENTE}<span class="col-sub">[A]</span></th>
        <th>REESTIMATIVA<span class="col-sub">[B]</span></th>
        <th>ARRECADADO<span class="col-sub">[C]</span></th>
        <th>[C − B]</th>
        <th>[B − A]</th>
      </tr>
    </thead>
    <tbody>
      ${linhasTabela.join("")}
    </tbody>
  </table>
`;
display(wrapper);
```
