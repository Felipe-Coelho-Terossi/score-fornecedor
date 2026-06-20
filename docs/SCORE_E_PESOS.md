# Score e Pesos — lógica central de pontuação

> Este é o coração do sistema. O score vai de 0 a 100. Quanto MAIOR, MELHOR o fornecedor (menor risco de compliance). A fórmula é determinística e por intervalos — o chatbot só ajusta pesos DENTRO das faixas, por regras fixas pré-definidas (sem IA ao vivo — ver seção sobre chatbot determinístico abaixo), nunca um valor fora do intervalo.

## ⚠️ Mudança de escopo: dois scores, não um

A solução agora calcula **dois scores diferentes**, usando a mesma fórmula e os mesmos 5 temas — a diferença está em QUAIS pesos entram na conta e QUANDO o score é calculado.

### Score wehandle (padronizado)
- **O que é:** uma nota única por fornecedor, tipo "nota de crédito" — serve pra qualquer contratante comparar de forma neutra, sem personalização.
- **Pesos usados:** a tabela-padrão de pesos do **próprio nicho/CNAE do fornecedor** (não do contratante). Um fornecedor classificado como "Segurança/Vigilância" usa sempre a linha de pesos de Segurança pra calcular o score dele mesmo — é uma característica da empresa, não da busca de quem está olhando.
- **Quando é calculado:** em lote/batch, uma vez por fornecedor (ex: ao inserir/atualizar dados na tabela `empresas`, ou via job/script). NÃO é recalculado a cada visita à página.
- **Onde aparece:** ranking geral (todas as empresas, com filtro por setor) e na página de detalhe do CNPJ.
- **Sem chatbot, sem IA modulando peso** — é puramente a fórmula com pesos-base fixos do nicho do fornecedor.

### Score personalizado
- **O que é:** o score que já existia no plano original — calculado depois que um contratante específico passa pelo chatbot e os pesos são modulados conforme o contexto do **serviço que ELE quer contratar**.
- **Pesos usados:** ponto de partida = tabela-padrão do tipo de serviço que o contratante está buscando (não o nicho do fornecedor) + ajuste fino por CNAE do contratante + modulação da conversa do chatbot.
- **Quando é calculado:** sob demanda, ao final do fluxo do chatbot, por contratante.
- **Onde aparece:** ranking personalizado, ao final do fluxo de busca de fornecedor.

**Por que essa separação importa:** o Score wehandle e o Score personalizado podem dar notas DIFERENTES pro mesmo fornecedor — isso é esperado e correto, não é bug. O wehandle é "como esse fornecedor se sai em geral, no setor dele". O personalizado é "como esse fornecedor se sai PRA ESSE contrato específico". Vale deixar essa distinção clara no pitch — é, inclusive, um ponto de venda (mostra profundidade de entendimento do problema).

## Como o score é calculado (igual para os dois tipos)

```
score_final = Σ (peso_tema_i × nota_tema_i)   para i = 1..5
onde Σ pesos = 1.0   e   cada nota_tema ∈ [0, 100]
```

Cada tema recebe uma nota 0-100 a partir dos dados públicos (regras abaixo). A diferença entre os dois scores está APENAS em qual tabela de pesos entra na fórmula (ver seção anterior) — o cálculo do score em si, dado um vetor de pesos, é o mesmo código (`score_service.py`), usado para os dois casos.

### Mecânica importante: peso muda, score nunca é "ajustado por cima"

Não existe um "score base" que depois recebe bônus ou penalidade. O fluxo é sempre:

```
1. Define-se o vetor de pesos (fixo, por nicho — Score wehandle | ou modulado pela conversa — Score personalizado)
2. Calcula-se peso_tema × nota_tema para cada um dos 5 temas
3. Soma-se tudo → esse É o score final, calculado do zero
```

O chatbot **nunca toca no score em si** — ele só reposiciona, por regras fixas pré-definidas (não geração de IA ao vivo), dentro do intervalo permitido de cada tema, o peso ANTES da fórmula rodar. Isso significa duas coisas na prática:
- Não existe recálculo incremental ("score era 80, virou 85 depois da pergunta 3"). O score só existe depois que todas as 3 perguntas do roteiro foram respondidas e a fórmula roda uma vez, do início ao fim.
- O intervalo de cada peso é deliberadamente estreito (ver tabela de intervalos abaixo) exatamente para que nenhum ajuste de resposta consiga levar um peso fora do que é defensável para aquele tema.

## Os 5 temas, suas notas e intervalos de peso

### Tema 1 — Reputação e Conduta (peso base 0.25 | intervalo 0.15–0.40)
Mede sanções e punições registradas. É o tema mais sensível para a maioria dos serviços.
- **Nota 100:** sem nenhum registro em CEIS, CNEP ou CEPIM
- **Nota 50:** registro antigo já expirado, ou sanção de baixa gravidade
- **Nota 0:** sanção ativa em CEIS ou CNEP (inidônea/punida hoje)
- Fonte: API Portal da Transparência (ver docs/FONTES_DADOS.md)

### Tema 2 — Situação Legal da Empresa (peso base 0.20 | intervalo 0.10–0.30)
Mede se a empresa está regular e ativa.
- **Nota 100:** situação cadastral ATIVA na Receita Federal
- **Nota 40:** suspensa ou inapta
- **Nota 0:** baixada ou inexistente
- Fonte: Receita Federal CNPJ (dados abertos)

### Tema 3 — Saúde Fiscal (peso base 0.20 | intervalo 0.10–0.30)
Mede dívida ativa com a União.
- **Nota 100:** sem inscrição em dívida ativa (PGFN)
- **Nota 50:** dívida de pequeno valor ou parcelada
- **Nota 0:** dívida ativa relevante em aberto
- Fonte: PGFN (lista de devedores, CSV trimestral)

### Tema 4 — Histórico Jurídico (peso base 0.20 | intervalo 0.10–0.35)
Mede litígios e processos. Sobe muito para serviços com mão de obra intensiva (risco trabalhista).
- **Nota 100:** sem processos relevantes encontrados
- **Nota 50:** processos cíveis de baixo valor
- **Nota 0:** múltiplos processos trabalhistas/execuções
- Fonte: DataJud CNJ (API pública)

### Tema 5 — Porte e Estabilidade (peso base 0.15 | intervalo 0.05–0.25)
Mede maturidade e capacidade de entrega.
- **Nota 100:** empresa com 5+ anos, porte compatível com o serviço
- **Nota 50:** empresa jovem mas estável
- **Nota 20:** muito recente ou porte incompatível com a demanda
- Fonte: Receita Federal CNPJ (data de abertura, porte, capital)

## Tabela-padrão de pesos por tipo de serviço/nicho (ponto de partida)

Esta tabela serve **dois papéis agora**:
1. Para o **Score wehandle**: usada com o nicho/CNAE do PRÓPRIO fornecedor (a que categoria de serviço a empresa fornecedora pertence).
2. Para o **Score personalizado**: usada com o tipo de serviço que o CONTRATANTE está buscando, como ponto de partida antes do ajuste fino e da modulação do chatbot.

| Tipo de serviço/nicho | T1 Reputação | T2 Legal | T3 Fiscal | T4 Jurídico | T5 Porte |
|---|---|---|---|---|---|
| Segurança/Vigilância | 0.35 | 0.20 | 0.15 | 0.20 | 0.10 |
| Limpeza/Facilities | 0.25 | 0.20 | 0.15 | 0.30 | 0.10 |
| TI/Software | 0.20 | 0.20 | 0.20 | 0.15 | 0.25 |
| Logística/Transporte | 0.25 | 0.25 | 0.20 | 0.20 | 0.10 |
| Consultoria | 0.30 | 0.20 | 0.20 | 0.15 | 0.15 |
| (default, serviço/nicho não listado) | 0.25 | 0.20 | 0.20 | 0.20 | 0.15 |

**Ajuste fino por CNAE do contratante (somente no Score personalizado):** se o contratante é de setor regulado (financeiro, saúde, público), somar +0.05 em T3 (Fiscal) e T4 (Jurídico), redistribuindo proporcionalmente dos demais, sempre respeitando os intervalos. **Este ajuste NÃO se aplica ao Score wehandle** — o Score wehandle usa só o nicho do fornecedor, sem olhar pra quem está consultando.

**Decisão — por que esses valores:** Reputação e Situação Legal são universais (todo serviço precisa de fornecedor idôneo e ativo). Jurídico sobe em serviços com mão de obra intensiva (limpeza, segurança) por risco trabalhista. Porte sobe em TI porque capacidade técnica e maturidade importam mais que em serviços comoditizados. Esses pesos são o PONTO DE PARTIDA — o Calibrador ajusta com base em dados reais (ver docs/ARQUITETURA.md, fluxo do Calibrador). **Importante: a calibração ajusta esta tabela-padrão, então melhora os dois scores ao mesmo tempo** — é o mesmo conjunto de pesos-base por nicho/serviço usado nos dois fluxos.

## ⚠️ Mudança de escopo: chatbot determinístico (sem API key da Anthropic)

A equipe não tem acesso a uma chave de API da Anthropic com crédito — só Claude Pro/Claude Code, que não pode ser chamado programaticamente pelo backend em tempo real. Isso muda como o chatbot funciona:

- **Não há IA decidindo o peso em tempo real durante a conversa.** O chatbot usa **roteiros fixos de perguntas de opção múltipla (botões)**, um roteiro por tipo de serviço (5 roteiros, 3 perguntas cada — ver `docs/ENDPOINTS.md`).
- **Cada opção de resposta já tem, pré-definido em código, o ajuste de peso correspondente** (ex: pergunta "qual o volume de pessoas em campo?" → opção "Alto" → move T4 Jurídico +0.05 dentro do intervalo permitido). Essa tabela de mapeamento resposta→ajuste foi desenhada com apoio do Claude Code durante o desenvolvimento, não decidida ao vivo por um modelo.
- **Onde a IA efetivamente atuou:** na arquitetura das perguntas, das opções e da lógica de mapeamento (trabalho feito com Claude Code antes da demo) — e na geração das explicações de score, também pré-computadas (ver `docs/ESCOPO.md`). Não na execução ao vivo da conversa.
- **Por que isso é defensável no pitch, não uma desculpa:** numa decisão de risco/compliance, comportamento determinístico e auditável é uma vantagem real, não só uma solução de contorno — o time pode (e deve) posicionar isso como escolha deliberada de produto, citando que evita variabilidade/alucinação numa área sensível.

## Regra anti-alucinação (crítica — aplica-se apenas ao Score personalizado)

O chatbot pode mover um peso apenas dentro do intervalo definido para aquele tema, usando a tabela fixa de mapeamento resposta→ajuste (não geração livre de IA). Antes de calcular o score personalizado, o sistema:
1. Verifica que cada peso está dentro do seu intervalo. Se algum ajuste levar o peso fora do intervalo, corta no limite (clamp).
2. Normaliza a soma dos 5 pesos para exatamente 1.0.
3. Só então calcula.

**O Score wehandle não passa por esse guard-rail porque não tem entrada de chatbot nenhuma** — os pesos vêm direto da tabela-padrão por nicho, sem modulação alguma. O guard-rail existe especificamente para conter a variação introduzida pelas respostas do chatbot no score personalizado.
