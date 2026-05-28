# Painel Reestimativa

Painel de análise orçamentária construído com [Observable Framework](https://observablehq.com/framework), publicando dashboards estáticos via GitHub Pages.

Substitui as visualizações do Qlik por uma stack open-source, alinhada ao fluxo do time (Poetry + GitHub Pages + Markdown).

## Páginas

- **Resultado Fiscal** — visão geral de receita, despesa e resultado por ano (LOA, Reestimativa, Execução)
- **Menu Dinâmico** — tabela navegável por UO, Função, Fonte, etc.
- **Fechamento por Fonte** — fechamento detalhado por fonte de recurso

## Estrutura

```
painel-reest/
├── src/
│   ├── data/                    # Dados originais (.csv.gz) + data loaders Python
│   ├── components/              # Componentes JS reutilizáveis
│   ├── index.md                 # Resultado Fiscal (página inicial)
│   ├── menu-dinamico.md
│   └── fechamento-fonte.md
├── observablehq.config.js       # Configuração do Framework
├── pyproject.toml               # Dependências Python (Poetry)
├── package.json                 # Dependências Node
└── .github/workflows/deploy.yml # CI/CD para GitHub Pages
```

## Como funciona

1. Os arquivos `.gz` ficam em `src/data/`
2. Scripts Python (data loaders) leem os `.gz` diretamente com `pandas.read_csv(..., compression='gzip')` durante o build
3. Os data loaders geram JSONs pré-agregados em tempo de build
4. O site final é 100% estático e roda inteiramente no navegador

**Não é preciso descompactar os `.gz` manualmente** — o pandas lê arquivos comprimidos nativamente.

## Rodar localmente

```bash
# Instalar dependências
npm install
poetry install

# Modo desenvolvimento (auto-reload)
npm run dev

# Build de produção
npm run build
```

Acesse http://localhost:3000

## Deploy

Push para `main` → GitHub Actions builda e publica no GitHub Pages automaticamente.

Configurar uma vez em **Settings → Pages → Source: GitHub Actions**.
