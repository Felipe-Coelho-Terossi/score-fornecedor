# Fontes de Dados Públicas

> Todas validadas como ativas em 06/2026. Cada fonte tem um fallback para garantir a demo. Detalhes de autenticação/formato podem mudar — confirmar no dia se uma chamada falhar.

## 1. Portal da Transparência — Sanções (Temas 1)
Cadastros CEIS (inidôneas/suspensas), CNEP (punidas - Lei Anticorrupção), CEPIM (entidades impedidas).
- **Acesso:** API de Dados do Portal da Transparência (`api-de-dados`). Requer cadastro de e-mail para obter um token de acesso (gratuito).
- **Consulta:** por CNPJ. Retorna sanções com tipo, data e motivo.
- **Dados atualizados até:** 06/2026 (confirmado).
- **Fallback:** o Portal também oferece as planilhas completas em "Dados Abertos" para download. Baixar o CSV de CEIS/CNEP antes do evento e carregar no Supabase como seed garante a demo mesmo sem a API ao vivo.
- **Recomendação:** para o volume da demo, usar o CSV baixado (seed) é mais estável que a API ao vivo. Usar a API ao vivo só para 1-2 consultas "de verdade" no palco, com o seed como rede de segurança.

## 2. Receita Federal — CNPJ (Temas 2 e 5)
Situação cadastral, CNAE, porte, data de abertura, capital social.
- **Acesso:** dados públicos de CNPJ da Receita Federal. Há datasets abertos completos e também APIs públicas de terceiros que encapsulam isso (ex: BrasilAPI, ReceitaWS) — confirmar no dia qual está respondendo melhor.
- **Consulta:** por CNPJ.
- **Fallback:** dataset aberto completo da Receita (grande, mas baixável). Para a demo, manter um seed das empresas que vão ser mostradas.

## 3. PGFN — Dívida Ativa da União (Tema 3)
Lista de devedores inscritos em dívida ativa.
- **Acesso:** PGFN publica a lista de devedores em CSV, atualizada trimestralmente.
- **Consulta:** por CNPJ dentro do CSV.
- **Fallback:** o próprio CSV já é o método primário recomendado (baixar e carregar no Supabase). Não depende de API ao vivo.

## 4. DataJud — CNJ (Tema 4)
Metadados de processos judiciais.
- **Acesso:** API Pública do DataJud (CNJ). Requer chave pública documentada.
- **Consulta:** por documento das partes.
- **Atenção:** é a fonte menos previsível em formato e cobertura. Se ficar instável, reduzir o peso do Tema 4 na demo e deixar claro no pitch que é uma fonte de enriquecimento, não bloqueante.
- **Fallback:** seed de processos para as empresas da demo.

## Estratégia geral de resiliência

```
Para CADA fonte:
  1. Tentar a consulta ao vivo (timeout curto, ex: 5s)
  2. Se falhar ou estourar timeout → usar o dado em cache/seed no Supabase
  3. Nunca deixar a falha propagar para o usuário/demo
```

**Decisão — por que priorizar CSV/seed sobre API ao vivo:** num hackathon, a internet do local e a disponibilidade das APIs governamentais são incertas. Baixar os CSVs públicos antes e carregar no Supabase transforma fontes externas instáveis em dados locais confiáveis. A API ao vivo vira um "bônus" demonstrável (1-2 consultas reais no palco), não uma dependência crítica.

**Ação pré-evento recomendada:** baixar os CSVs de CEIS, CNEP e PGFN e ter eles prontos para carga no Supabase. Isso blinda 3 dos 5 temas contra qualquer falha de rede no dia.
