// src/components/loadGz.js
// Carrega um arquivo .csv.gz no browser, descompacta com DecompressionStream
// (API nativa do navegador) e retorna um array de objetos.
//
// Uso:
//   import { loadGzCsv } from "./components/loadGz.js";
//   const dados = await loadGzCsv(FileAttachment("data/exec_rec_csv.gz"));

import * as d3 from "npm:d3";

/**
 * Carrega e descompacta um .csv.gz, parseia como CSV (separador ;, decimal ,)
 * @param {FileAttachment} fileAttachment - O FileAttachment do Observable
 * @param {object} opts - Opções: { sep, decimal, columns }
 * @returns {Promise<Array<object>>} Array de objetos
 */
export async function loadGzCsv(fileAttachment, opts = {}) {
  const { sep = ";", decimal = ",", columns = null } = opts;

  // 1) Pega o stream comprimido
  const response = await fetch(await fileAttachment.url());
  if (!response.ok) throw new Error(`Falha ao buscar ${fileAttachment.name}: ${response.status}`);

  // 2) Descompacta com DecompressionStream (API nativa do navegador)
  const decompressed = response.body.pipeThrough(new DecompressionStream("gzip"));

  // 3) Lê tudo como texto
  const texto = await new Response(decompressed).text();

  // 4) Parseia CSV usando d3
  const parser = sep === "," ? d3.csvParse : d3.dsvFormat(sep).parse;
  const linhas = parser(texto);

  // 5) Converte valores numéricos (vírgula → ponto, depois Number)
  // Detecta colunas numéricas pela primeira linha (que parece número)
  if (linhas.length > 0) {
    const headers = columns ?? Object.keys(linhas[0]);
    const numericCols = new Set();

    // Sample primeiras 50 linhas para decidir o tipo de cada coluna
    const amostra = linhas.slice(0, Math.min(50, linhas.length));
    for (const col of headers) {
      const valoresValidos = amostra
        .map(r => r[col])
        .filter(v => v !== "" && v !== null && v !== undefined);
      if (valoresValidos.length === 0) continue;
      const todosNumericos = valoresValidos.every(v => {
        const normalizado = decimal === "," ? v.replace(",", ".") : v;
        return !isNaN(Number(normalizado));
      });
      if (todosNumericos) numericCols.add(col);
    }

    // Converte valores das colunas numéricas
    for (const linha of linhas) {
      for (const col of numericCols) {
        const v = linha[col];
        if (v === "" || v === null || v === undefined) {
          linha[col] = null;
        } else {
          const normalizado = decimal === "," ? v.replace(",", ".") : v;
          linha[col] = Number(normalizado);
        }
      }
    }
  }

  return linhas;
}
