# Painel Reestimativa

Painel de análise orçamentária construído com [Observable Framework](https://observablehq.com/framework), publicado via GitHub Pages.

## Como funciona

Os arquivos `.csv.gz` ficam em `src/data/` e são **lidos diretamente no navegador**:

1. O Observable Framework copia os `.gz` para `dist/` no build
2. No browser: `fetch` → `DecompressionStream("gzip")` (API nativa) → parse CSV → exibe
3. Sem Python, sem pré-processamento, sem servidor

A função utilitária está em `src/components/loadGz.js` e funciona com qualquer `.csv.gz`.

## Estrutura

```
painel-reest/
├── src/
│   ├── data/                    # Arquivos .csv.gz
│   ├── components/loadGz.js     # Função para ler .gz no browser
│   ├── index.md                 # Resultado Fiscal (página inicial)
│   ├── menu-dinamico.md
│   ├── fechamento-fonte.md
│   └── style.css
├── observablehq.config.js
├── package.json
└── .github/workflows/deploy.yml
```

## Rodar local

```bash
npm install
npm run dev          # http://localhost:3000
```

## Deploy

1. Push para `main`
2. Settings → Pages → Source: GitHub Actions

O Actions builda e publica automaticamente em cada push.

Se o repositório se chamar diferente de `painel-reest`, ajuste a linha `base:` em `observablehq.config.js` para combinar com o nome do repo.
