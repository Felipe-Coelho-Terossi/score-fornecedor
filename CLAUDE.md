# Score do Fornecedor — Compliance Scoring com IA

Sistema que avalia e rankeia fornecedores (empresas terceirizadas) por risco de compliance, usando dados públicos do governo federal. Um contratante informa seu CNPJ e o tipo de serviço que precisa; o sistema consulta sanções/situação fiscal/jurídica de fornecedores em datasets públicos, calcula um score ponderado por fórmula (intervalos fixos, sem ML treinado), e a IA generativa modula os pesos via chatbot e explica cada decisão em linguagem natural.

## Stack
- **Backend:** Python 3.11+ / FastAPI
- **Banco:** Supabase (Postgres)
- **IA:** API Anthropic (Claude) — modulação de pesos + geração de explicação
- **Frontend:** HTML + Tailwind (via CDN) + JS vanilla — SEM build step (decisão deliberada: zero risco de quebra na demo)
- **Dados públicos:** API Portal da Transparência (CEIS/CNEP/CEPIM), Receita Federal CNPJ, PGFN, DataJud CNJ

## Estrutura de pastas
```
score-fornecedor/
├── app/
│   ├── main.py              # entrypoint FastAPI
│   ├── config.py            # variáveis de ambiente, constantes
│   ├── routers/             # endpoints por domínio
│   ├── services/            # lógica: score, chatbot, fontes de dados
│   ├── models/              # schemas Pydantic
│   └── data/                # tabela de pesos-base por serviço/CNAE
├── static/                  # frontend (index.html, app.js)
├── docs/                    # documentos de arquitetura (este diretório)
├── .env                     # segredos (NUNCA commitar)
└── requirements.txt
```

## Convenções fixas
- **Respostas de API:** sempre JSON no formato `{"success": bool, "data": {...}, "error": str|null}`
- **Nomes:** snake_case em Python, camelCase no JS, kebab-case em arquivos
- **Segredos:** sempre via `os.getenv()` — nunca hardcoded. `.env` no `.gitignore` desde o primeiro commit
- **Score:** sempre 0-100. Cada tema contribui com sua faixa ponderada. Nunca deixar a IA inventar valor fora dos intervalos definidos em `docs/SCORE_E_PESOS.md`

## Índice de documentação (leia sob demanda, não tudo de uma vez)
- Arquitetura e fluxo completo do sistema → `docs/ARQUITETURA.md`
- Schema do banco (tabelas Supabase) → `docs/SCHEMA.md`
- Rotas da API e onde a IA entra em cada uma → `docs/ENDPOINTS.md`
- Lógica de score, temas, subcritérios, pesos-base e intervalos → `docs/SCORE_E_PESOS.md`
- Fontes de dados públicas (endpoints, formatos, fallbacks) → `docs/FONTES_DADOS.md`
- Escopo essencial vs nice-to-have + ordem de construção → `docs/ESCOPO.md`

## Regra de ouro do projeto
A demo tem 10 minutos e roda em localhost. Toda decisão técnica prioriza **estabilidade da demo** sobre completude. Se uma fonte de dado pública estiver fora do ar no dia, o sistema deve degradar com elegância (usar dados em cache/seed), nunca quebrar na frente da banca.
