# Endpoints da API

> Padrão de resposta (fixo): `{"success": bool, "data": {...}, "error": str|null}`
> Marcado com 🤖 onde a IA atuou na solução — ver nota abaixo sobre COMO ela atua.

## ⚠️ Mudança de escopo: sem API key da Anthropic — onde a IA realmente atua

A equipe não tem uma chave de API da Anthropic com crédito (só Claude Pro/Claude Code), então **nenhum endpoint chama um modelo de IA em tempo real durante a demo**. A marcação 🤖 abaixo identifica onde a IA participou da solução, mas o "quando" varia:
- **Pré-computado com Claude Code, antes da demo:** explicações de score (salvas no banco, lidas estaticamente) e o desenho da lógica de mapeamento resposta→peso do chatbot.
- **Rodado manualmente com Claude Code, como script offline:** a classificação de motivo de sanção no `/internal/calibrar` (você executa isso olhando o Claude Code, não é uma chamada automatizada do backend).
- **Nenhum endpoint faz chamada de IA ao vivo em tempo de requisição.** Isso é uma decisão deliberada, não uma limitação escondida — vale comunicar isso com transparência no pitch.

---

## Grupo 1 — Score wehandle (público, sem personalização)

## `GET /api/ranking-geral`
Lista todos os fornecedores com Score wehandle, sem filtro de personalização nenhuma.
- **Query (opcional):** `?setor=...` — filtra a lista por nicho/setor do fornecedor (não recalcula nada, só filtra)
- **Retorna:** `{ "fornecedores": [{ cnpj, razao_social, nicho_servico, score_wehandle }], "setores_disponiveis": [...] }`
- **Sem IA** — lê direto o `score_wehandle` já calculado e armazenado em `empresas` (ver docs/SCHEMA.md).
- **Decisão — por que não recalcula na hora:** o Score wehandle é calculado em lote (ver `/internal/calcular-score-wehandle` abaixo); a tela de ranking geral só lê o valor já pronto, garantindo resposta instantânea mesmo com muitos fornecedores.

## `GET /api/fornecedor/{cnpj}`
Página de detalhe de um fornecedor específico — Score wehandle isolado, sem contexto de nenhum contratante.
- **Retorna:** dados cadastrais do fornecedor + `score_wehandle` + `notas_temas_wehandle` (as 5 notas que compuseram o score) + lista de sanções/registros públicos relevantes (transparência sobre o "porquê" do score)
- **Sem IA generativa nesta versão essencial** — mostra os números e notas já calculados. (Nice-to-have: gerar uma explicação textual aqui também, reaproveitando o mesmo padrão do `/api/ranking/gerar` abaixo, se houver tempo.)

## `POST /internal/calcular-score-wehandle` (não exposto na demo)
Roda em lote: para cada fornecedor em `empresas` (ou um CNPJ específico, se passado), recalcula o Score wehandle usando os pesos-base do `nicho_servico` daquela empresa.
- **Body (opcional):** `{ "cnpj": "..." }` — se omitido, recalcula para todos
- **Sem IA** — é só a fórmula determinística (peso × nota) com os pesos-base por nicho, sem nenhuma modulação de chatbot.
- **Quando rodar:** ao popular o seed inicial, e sempre que novos dados de sanção/fiscal/jurídico forem carregados.

---

## Grupo 2 — Score personalizado (fluxo do contratante)

## `POST /api/contratante/validar`
Recebe o CNPJ do contratante, consulta dados públicos, devolve dados cadastrais para confirmação na tela.
- **Body:** `{ "cnpj": "..." }`
- **Retorna:** dados do contratante (razão social, CNAE, porte) para a tela de confirmação/edição
- **Sem IA** — é consulta de dado público. **Nota: o tipo de serviço NÃO é mais pedido aqui — ele é escolhido na primeira tela do chatbot (ver `GET /api/chatbot/roteiro/{tipo_servico}` abaixo), depois que os dados do contratante já foram confirmados.**

## `GET /api/chatbot/roteiro/{tipo_servico}`
Retorna o roteiro fixo de perguntas para o tipo de serviço escolhido (5 roteiros pré-definidos: Segurança, Limpeza, TI, Logística, Consultoria — 3 perguntas cada, opção múltipla).
- **Retorna:** `{ "perguntas": [{ id, texto, opcoes: [{ id, texto, ajustes_peso: {tema: delta} }] }] }`
- **Sem IA em tempo de execução** — lê um roteiro fixo (definido em `app/data/roteiros_chatbot.json` ou estrutura equivalente). A lógica de quais opções existem e para onde cada uma move o peso foi desenhada com apoio do Claude Code durante o desenvolvimento, não decidida ao vivo.

## `POST /api/chatbot/responder`
Recebe a opção escolhida pelo contratante para uma pergunta do roteiro, e devolve os pesos atualizados.
- **Body:** `{ "sessao_id": "...", "tipo_servico": "...", "pergunta_id": "...", "opcao_id": "...", "pesos_atuais": {...} }`
- **O que faz (sem IA ao vivo):** busca o `ajustes_peso` pré-definido daquela opção e aplica sobre os pesos atuais. Depois da 3ª pergunta respondida, marca `conversa_completa: true`.
- **Retorna:** `{ "pesos_atualizados": {...}, "proxima_pergunta": {...} | null, "conversa_completa": bool }`
- **Guard-rail:** os pesos resultantes passam pelo clamp+normalização antes de qualquer uso (ver regra anti-alucinação em docs/SCORE_E_PESOS.md) — mesmo sendo ajustes fixos, o guard-rail permanece como proteção estrutural caso a soma dos ajustes leve um peso pro limite do intervalo.

## `POST /api/ranking/gerar` 🤖
Recebe o contexto final (serviço + pesos calibrados pelo roteiro do chatbot) e devolve o ranking **personalizado** de fornecedores.
- **Body:** `{ "tipo_servico": "...", "pesos": {...}, "contratante_cnpj": "...", "cnpjs_candidatos": [...] (opcional) }`
- **O que faz:** para cada fornecedor candidato, busca dados públicos (ou reaproveita o cache de `empresas`), calcula as 5 notas, aplica a fórmula com os pesos personalizados → score. Ordena decrescente.
- **O que a IA fez aqui (🤖 pré-computado, não em tempo de execução):** para cada fornecedor-seed, a explicação em linguagem natural do PORQUÊ daquele score (quais temas puxaram para cima ou para baixo, citando o dado concreto, ex: "sanção ativa no CNEP desde 2023") foi **gerada com Claude Code durante o desenvolvimento** e salva no campo `explicacao` de `empresas`/`simulacoes`. Este endpoint só lê esse texto já pronto — não gera nada na hora.
- **Retorna:** lista ordenada `[{ cnpj, razao_social, score_personalizado, score_wehandle, notas_temas, explicacao }]` — **retorna os dois scores juntos**, para a tela poder mostrar a comparação ("Score wehandle: 72 | Score personalizado pra você: 85") se for útil ao pitch.

## `GET /api/fornecedores/buscar`
Busca fornecedores candidatos em dados públicos por tipo de serviço/CNAE (quando o contratante não fornece uma lista própria).
- **Query:** `?tipo_servico=...&limite=N`
- **Sem IA** — consulta e filtragem de dados públicos.

---

## Endpoints internos de calibração (NÃO expostos na demo)

## `POST /internal/calibrar` 🤖 (rodado manualmente com Claude Code, não chamada automatizada)
Dispara o loop de calibração (rodado por script, fora da apresentação, executado por você com apoio do Claude Code — sem chamada de API em tempo real).
- **O que a IA fez aqui:** 🤖 leu o campo `motivo` de cada sanção dos falsos positivos e classificou qual dos 5 temas deveria ter pesado mais (mapeamento texto→tema), com você conduzindo isso via Claude Code antes da demo. O ajuste numérico dos pesos é feito por código determinístico; a IA só apoiou a classificação semântica do motivo.
- **Retorna:** pesos calibrados + acurácia final, persistidos em `pesos_calibrados`.
- **Nota: depois de calibrar, é necessário rodar `/internal/calcular-score-wehandle` novamente** para que o Score wehandle de todos os fornecedores reflita os pesos atualizados.

**Decisão — por que separar a IA da matemática:** a IA é boa em ler "a empresa foi punida por irregularidade trabalhista" e dizer "isso é Tema 4". Ela NÃO decide o número do peso — isso é código, pra ser determinístico e auditável. Divisão clara: IA classifica, código calcula.
