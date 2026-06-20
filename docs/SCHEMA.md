# Schema do Banco — Supabase (Postgres)

> Mínimo necessário para o produto rodar e para o calibrador persistir resultados. Não criar tabela que não serve a uma das duas partes.

## ⚠️ Mudança de escopo: Score wehandle vive na própria tabela `empresas`

O Score wehandle é calculado em lote, por nicho do fornecedor, e reaproveitado por todo mundo — então ele não é um "resultado de simulação" (isso é o personalizado, que mora em `simulacoes`). Ele é um **atributo da empresa**, atualizado periodicamente. Por isso ele vive direto na tabela `empresas`, não numa tabela de resultados.

## Tabela: `empresas`
Cache de dados públicos já consultados (evita rebater as APIs a cada execução e serve de seed/fallback na demo) **+ Score wehandle (padronizado) de cada fornecedor**.

| Campo | Tipo | Descrição |
|---|---|---|
| id | uuid (PK) | identificador interno |
| cnpj | text (unique) | CNPJ limpo, só dígitos |
| razao_social | text | nome da empresa |
| cnae | text | código CNAE principal |
| nicho_servico | text | nicho/categoria de serviço do FORNECEDOR (ex: "Segurança/Vigilância"), derivado do CNAE — é o que define qual linha da tabela-padrão de pesos usar no Score wehandle |
| porte | text | porte (ME, EPP, etc.) |
| data_abertura | date | para Tema 5 |
| situacao_cadastral | text | ATIVA/SUSPENSA/BAIXADA — Tema 2 |
| dados_brutos | jsonb | resposta completa das fontes (auditoria) |
| **score_wehandle** | **numeric** | **score padronizado 0-100, calculado com os pesos-base do `nicho_servico` desta empresa — sem personalização, sem chatbot** |
| **notas_temas_wehandle** | **jsonb** | **nota 0-100 de cada um dos 5 temas, usada no cálculo do `score_wehandle` — guardado para poder explicar o score na página de detalhe do CNPJ** |
| **score_wehandle_atualizado_em** | **timestamptz** | **quando o Score wehandle foi calculado/recalculado pela última vez (recálculo em lote, não a cada visita à página)** |
| atualizado_em | timestamptz | quando os dados cadastrais foram consultados por último (diferente do campo acima, que é específico do score) |

**Por que existe:** sem cache, cada cálculo de score bate várias APIs externas — lento e frágil na demo. Aqui também moram as empresas-seed que garantem a demo mesmo sem internet. **O Score wehandle mora aqui (e não em `simulacoes`) porque é um atributo estável da empresa, não o resultado de uma consulta pontual de um contratante** — ele é calculado uma vez (em lote) e lido várias vezes, no ranking geral e na página de detalhe.

## Tabela: `sancoes`
Registros de sanção vinculados a uma empresa (Tema 1 + insumo do Calibrador).

| Campo | Tipo | Descrição |
|---|---|---|
| id | uuid (PK) | |
| cnpj | text (FK→empresas.cnpj) | empresa sancionada |
| fonte | text | CEIS / CNEP / CEPIM |
| tipo | text | tipo da sanção |
| motivo | text | descrição textual — a IA do calibrador lê isso |
| data_inicio | date | início da sanção (define o "antes" no backtesting) |
| data_fim | date | fim, se houver |
| ativa | boolean | sanção vigente hoje |

**Por que existe:** é a fonte do Tema 1 no produto E o "gabarito" do Calibrador (empresa sancionada = caso que a fórmula deveria reprovar). O campo `motivo` é o que a IA mapeia para o tema correto.

## Tabela: `simulacoes`
Resultado de cada rodada de cálculo do **Score personalizado** (produto e calibração). **Não armazena o Score wehandle** — esse vive em `empresas` (ver acima).

| Campo | Tipo | Descrição |
|---|---|---|
| id | uuid (PK) | |
| cnpj | text | empresa avaliada |
| contratante_cnpj | text | CNPJ de quem está buscando o fornecedor (origem da personalização) |
| contexto | jsonb | serviço buscado + CNAE do contratante + pesos usados nesta simulação |
| notas_temas | jsonb | nota 0-100 de cada um dos 5 temas, nesta simulação específica |
| score_final | numeric | resultado 0-100 — **este é o Score personalizado**, não o wehandle |
| explicacao | text | texto gerado pela IA |
| tipo_execucao | text | 'produto' ou 'calibracao' |
| criado_em | timestamptz | |

**Por que existe:** no produto, guarda o histórico de rankings personalizados gerados (útil pra demo e pitch). Na calibração, registra cada iteração pra medir se a acurácia melhorou. **A separação entre esta tabela e o `score_wehandle` em `empresas` existe porque um fornecedor tem UM Score wehandle (fixo), mas pode ter VÁRIAS simulações de Score personalizado (uma por contratante/serviço que o buscou)** — são cardinalidades diferentes, por isso tabelas diferentes.

## Tabela: `pesos_calibrados`
Saída final do Calibrador — os pesos que o produto vai usar (alimenta os DOIS scores, já que ambos partem da mesma tabela-padrão de pesos por nicho/serviço).

| Campo | Tipo | Descrição |
|---|---|---|
| id | uuid (PK) | |
| tipo_servico | text | a qual serviço/nicho esses pesos se aplicam |
| pesos | jsonb | os 5 pesos finais calibrados |
| acuracia | numeric | % de sancionados corretamente reprovados |
| gerado_em | timestamptz | |

**Por que existe:** separa o resultado da calibração (estável, vai pra demo) do processo (iterativo). Tanto o cálculo do Score wehandle (em lote) quanto o do Score personalizado (sob demanda) leem a versão mais recente daqui; se não houver, usam os defaults de `docs/SCORE_E_PESOS.md`.

## Segurança (aplicar desde o início)
- RLS (Row Level Security) ativado em todas as tabelas. Para a demo (sem login real), uma policy de leitura pública é aceitável, mas RLS deve estar LIGADO — nunca deixar tabela totalmente aberta por padrão.
- Chave de service role só no backend (`.env`), nunca exposta ao frontend.
