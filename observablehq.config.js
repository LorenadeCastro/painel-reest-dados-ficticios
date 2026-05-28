// Configuração do Observable Framework
// Docs: https://observablehq.com/framework/config

export default {
  title: "Painel Reestimativa",
  root: "src",

  // Páginas do menu lateral
  pages: [
    { name: "Resultado Fiscal", path: "/" },
    { name: "Menu Dinâmico", path: "/menu-dinamico" },
    { name: "Fechamento por Fonte", path: "/fechamento-fonte" }
  ],

  // Tema visual (variantes disponíveis em https://observablehq.com/framework/themes)
  theme: ["light", "alt"],

  // Cabeçalho e rodapé
  header: "Painel Reestimativa — SPLOR-MG",
  footer: "Construído com Observable Framework · Dados anonimizados para teste",

  // CSS personalizado
  style: "style.css",

  // Para deploy em subpath (ex: usuario.github.io/painel-reest/)
  // Se publicar no domínio próprio ou em raiz, deixe comentado.
  // Descomente e ajuste se o repo for "painel-reest":
  // base: "/painel-reest/"
};
