// Configuração do Observable Framework
export default {
  title: "Painel Reestimativa",
  root: "src",

  pages: [
    { name: "Resultado Fiscal", path: "/" },
    { name: "Cenário Fiscal Básico", path: "/cenario-fiscal-basico" },
    { name: "Fechamento por Fonte", path: "/fechamento-fonte" }
  ],

  // Força modo claro fixo (ignora preferência do navegador)
  theme: ["light", "alt", "wide"],

  header: "Painel Reestimativa — SPLOR-MG",
  footer: "Construído com Observable Framework · Dados anonimizados para teste",

  // CSS estilo Qlik MG
  head: `<style>
    :root {
      --qlik-vinho: #8b1a2b;
      --qlik-vinho-claro: #a83545;
      --qlik-cinza: #f3f3f3;
      --qlik-borda: #c8c8c8;
    }

    /* ===== Cards de indicadores ===== */
    .card {
      background: white;
      border: 1px solid var(--qlik-borda);
    }
    .card .big {
      display: block;
      font-size: 1.5rem;
      font-weight: 700;
      margin: 0.3rem 0;
      font-variant-numeric: tabular-nums;
      color: var(--qlik-vinho);
    }
    .card h2 {
      font-size: 0.75rem;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #555;
      margin: 0 0 0.3rem 0;
    }
    .card .muted.small {
      font-size: 0.75rem;
      color: #777;
    }

    /* ===== Filtros estilo Qlik (caixinhas) ===== */
    .qlik-filtros-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 0.5rem;
      margin: 0.5rem 0 1rem 0;
    }
    .qlik-filtro {
      border: 1px solid var(--qlik-borda);
      background: white;
      border-radius: 2px;
      overflow: hidden;
    }
    .qlik-filtro-titulo {
      background: var(--qlik-vinho);
      color: white;
      padding: 0.2rem 0.5rem;
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.02em;
    }
    .qlik-filtro-corpo {
      padding: 0.4rem 0.5rem;
      font-size: 0.85rem;
      color: #222;
    }

    /* ===== Tabela estilo Qlik ===== */
    .qlik-tabela {
      width: 100%;
      border-collapse: collapse;
      font-size: 0.82rem;
      font-variant-numeric: tabular-nums;
      margin: 0.5rem 0;
      background: white;
      border: 1px solid var(--qlik-borda);
      color: #222;
    }
    .qlik-tabela caption {
      background: var(--qlik-vinho);
      color: white;
      padding: 0.4rem 0.6rem;
      font-weight: 700;
      text-align: left;
      caption-side: top;
      font-size: 0.85rem;
    }
    .qlik-tabela thead th {
      background: var(--qlik-vinho);
      color: white;
      padding: 0.4rem 0.6rem;
      text-align: right;
      font-weight: 600;
      border-right: 1px solid rgba(255,255,255,0.2);
      white-space: nowrap;
    }
    .qlik-tabela thead th:first-child {
      text-align: left;
    }
    .qlik-tabela thead th .col-sub {
      display: block;
      font-size: 0.7rem;
      font-weight: 400;
      opacity: 0.85;
    }
    .qlik-tabela tbody td {
      padding: 0.3rem 0.6rem;
      text-align: right;
      border-bottom: 1px solid #e8e8e8;
      white-space: nowrap;
      color: #222;
    }
    .qlik-tabela tbody td:first-child {
      text-align: left;
    }
    .qlik-tabela tbody tr:nth-child(even) {
      background: #fafafa;
    }
    .qlik-tabela tbody tr:hover {
      background: #fff7f8;
    }
    /* Níveis hierárquicos */
    .qlik-tabela tr.nivel-1,
    .qlik-tabela tr.nivel-1:nth-child(even) {
      background: var(--qlik-vinho);
      color: white;
      font-weight: 700;
    }
    .qlik-tabela tr.nivel-1 td {
      color: white;
    }
    .qlik-tabela tr.nivel-1:hover,
    .qlik-tabela tr.nivel-1:hover td {
      background: var(--qlik-vinho-claro);
      color: white;
    }
    .qlik-tabela tr.nivel-2,
    .qlik-tabela tr.nivel-2:nth-child(even) {
      background: #fbe9ed;
      font-weight: 600;
    }
    .qlik-tabela tr.nivel-3 td:first-child {
      padding-left: 1.8rem;
      color: #555;
    }
    .qlik-tabela tr.total,
    .qlik-tabela tr.total:nth-child(even) {
      background: #555;
      color: white;
      font-weight: 700;
    }
    .qlik-tabela tr.total td {
      color: white;
    }

    /* Header com faixa vinho */
    #observablehq-header {
      border-bottom: 4px solid var(--qlik-vinho);
    }

    /* Títulos h1 */
    main > h1:first-of-type {
      color: var(--qlik-vinho);
      border-bottom: 2px solid var(--qlik-vinho);
      padding-bottom: 0.3rem;
    }
  </style>`,

  // Descomente e ajuste para o nome do repositório no GitHub:
  // base: "/painel-reest-dados-ficticios/"
};
