# Escopo — Essencial vs Nice-to-have + Mapa de Sequência

> Corte de desenvolvimento: 17h00. Tudo aqui é calibrado para uma demo estável de 10 min em localhost. Na dúvida entre "mais uma feature" e "o que já existe ficar sólido", escolher solidez.

## ⚠️ Mudança de escopo: dois scores, três telas novas

A solução agora entrega **dois scores** (wehandle padronizado + personalizado) e o frontend ganhou um fluxo de telas mais longo. Isso NÃO é nice-to-have — é a espinha dorsal nova do produto, então entra direto no essencial, substituindo a descrição de frontend da versão anterior. Compensação necessária: algumas entradas do nice-to-have anterior (ex: 3ª-5ª fontes de dados) ficam ainda mais distantes — é a troca certa, porque o fluxo de dois scores tem mais peso de Inovação e Funcionalidade do que ampliar fontes de dados.

## ⚠️ Mudança de escopo: sem API key da Anthropic — IA pré-computada, chatbot determinístico

A equipe não tem chave de API com crédito (só Claude Pro/Claude Code). Isso cria um passo NOVO e obrigatório antes da demo: **gerar e salvar no banco, com apoio do Claude Code, tudo que antes seria "IA decidindo ao vivo"** — explicações de score e a lógica de mapeamento resposta→peso do chatbot (5 roteiros fixos, um por tipo de serviço, 3 perguntas cada). Ver detalhes em `docs/SCORE_E_PESOS.md` e `docs/ENDPOINTS.md`. Na demo, nenhuma chamada de IA acontece em tempo real — o time explica isso no pitch como decisão deliberada de estabilidade, não como limitação.

## ESSENCIAL (sem isso a demo não se sustenta)

1. **Engine de score funcionando** (`score_service.py`): recebe dados de uma empresa + pesos, devolve score 0-100 pelas regras de `docs/SCORE_E_PESOS.md`, com o guard-rail de clamp+normalização. É o núcleo — tudo depende disso, **os dois scores usam o mesmo código**.
2. **Pelo menos 2 fontes de dados reais carregadas como seed** no Supabase (recomendado: CEIS + CNEP via CSV, que cobrem o Tema 1, o mais impactante). Garante dados reais na demo sem depender de rede.
3. **Cálculo em lote do Score wehandle** (`/internal/calcular-score-wehandle`): roda sobre as empresas-seed, usando os pesos-base do nicho de cada uma. **Precisa rodar ANTES da demo** (não na hora) — é isso que alimenta a tela de ranking geral.
4. **Tela de Ranking Geral** (`GET /api/ranking-geral`): lista as empresas-seed com Score wehandle, com filtro por setor. É a NOVA tela inicial do produto.
5. **Tela de Detalhe do Fornecedor** (`GET /api/fornecedor/{cnpj}`): acessível a partir do ranking geral, mostra o Score wehandle daquela empresa e as notas dos 5 temas.
6. **Botão "buscar fornecedor"** levando ao fluxo de personalização: contratante informa o próprio CNPJ → confirma dados → escolhe o serviço na primeira tela do chatbot → responde ao roteiro fixo → ranking personalizado.
7. **Endpoint de ranking personalizado** (`POST /api/ranking/gerar`) gerando a lista ordenada com score real, **incluindo o Score wehandle ao lado do personalizado** (comparação no pitch).
8. **Explicações de score PRÉ-GERADAS com Claude Code e salvas no banco** para cada empresa-seed (Score wehandle e Score personalizado de cada roteiro/serviço relevante para a demo) — é o que mais pontua em "Uso de IA". Sem isso, é só uma calculadora. **Precisa estar pronto ANTES da demo** — não há geração ao vivo.
9. **5 roteiros fixos do chatbot** (3 perguntas de opção múltipla cada, um por tipo de serviço), com a tabela de mapeamento resposta→ajuste de peso já definida em código — mesmo sendo poucas perguntas, precisa demonstrar que a escolha de opções move os pesos dentro dos intervalos permitidos.

## NICE-TO-HAVE (entra só se sobrar tempo, em ordem de impacto)

1. **Calibração rodada e número no pitch** (maior impacto em Inovação/Impacto): rodar o `calibration_service.py` contra empresas sancionadas reais e ter a métrica ("identificamos X% dos fornecedores problemáticos"). Se der tempo de rodar isso ANTES da demo, é o diferencial mais forte do pitch — **e também é a resposta pronta para a banca quando perguntarem "como vocês sabem que os pesos fazem sentido?"**. Lembrar: depois de calibrar, recalcular o Score wehandle em lote de novo, para refletir os pesos atualizados.
2. **Explicação por IA também na página de Detalhe do Fornecedor** (hoje essencial só mostra os números/notas, sem texto gerado) — reaproveita o mesmo padrão de explicação do ranking personalizado.
3. **3ª, 4ª e 5ª fontes de dados** (PGFN, Receita, DataJud) ativas, ampliando de 1 tema real para os 5.
4. **API ao vivo** (não só seed) para 1-2 consultas reais no palco — efeito "é de verdade".
5. **Polimento visual do ranking** (badges de risco, cores por faixa de score, destaque visual pra diferença entre os dois scores) — reforça Apresentação.
6. **Explicação do chatbot mais rica** (mostrar na tela como cada resposta moveu os pesos) — reforça transparência, bom para a sabatina.

## MAPA DE SEQUÊNCIA (bússola de ordem — não é roteiro de prompts)

```
FASE 1 — Fundação
  estrutura de pastas → FastAPI sobe → conexão Supabase → tabelas criadas (com campos do score_wehandle)

FASE 2 — Dados
  baixar/carregar CSVs (CEIS, CNEP) como seed no Supabase → endpoint de busca

FASE 3 — Núcleo (o que mais importa)
  engine de score (com guard-rail) → endpoint de ranking PERSONALIZADO → validar com dados reais

FASE 4 — Score wehandle (NOVO — antes era nice-to-have, agora é fundação do frontend)
  rodar cálculo em lote do score_wehandle nas empresas-seed → endpoint de ranking geral → endpoint de detalhe do fornecedor

FASE 5 — Conteúdo de IA (gerado com Claude Code, ANTES da demo — sem chamada ao vivo)
  desenhar os 5 roteiros fixos do chatbot + tabela de mapeamento resposta→peso → gerar e salvar explicações de score para as empresas-seed

FASE 6 — Frontend
  tela de ranking geral + filtro de setor → tela de detalhe do fornecedor → botão buscar fornecedor → fluxo de CNPJ do contratante → chatbot (roteiro fixo) → ranking personalizado com os 2 scores

[CHECKPOINT SENTINELA ~13h: rodar após Fase 3-4, focar em segurança/estabilidade]

FASE 7 — Nice-to-haves (só se houver tempo, na ordem da lista acima)
  calibração + número pro pitch (+ recalcular score_wehandle) → explicação IA no detalhe → mais fontes → polimento

[CHECKPOINT SENTINELA ~16h: auditoria final, foco no que ainda dá pra corrigir até 17h]
```

**Decisão — por que essa ordem mudou:** o Score wehandle (Fase 4) entrou ANTES do chatbot/IA (Fase 5) porque ele não depende de IA nenhuma — é só a fórmula com pesos fixos —, então pode (e deve) ser construído cedo, em paralelo conceitual com a Fase 3. Isso também destrava o frontend mais rápido: o Kenzo pode montar a tela de Ranking Geral assim que o endpoint da Fase 4 existir, sem esperar o chatbot ficar pronto. O fluxo personalizado (Fases 3 e 5) continua sendo o caminho mais longo e mais arriscado tecnicamente — por isso começa cedo e corre em paralelo com a Fase 4, não depois dela.
