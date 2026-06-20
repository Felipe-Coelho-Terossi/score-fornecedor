# Arquitetura — Score do Fornecedor

## Visão geral do sistema

Duas grandes partes, que compartilham a mesma engine de score:

1. **Produto (vai pra demo):** contratante entra com CNPJ + tipo de serviço → sistema consulta fornecedores em dados públicos → calcula score → chatbot modula pesos conversando → mostra ranking explicado.
2. **Calibrador (roda antes, por script):** valida e ajusta os pesos da fórmula contra empresas reais que foram sancionadas, pra maximizar a precisão do ranking. Roda offline; o resultado (pesos calibrados) alimenta o Produto.

## Fluxo do Produto (o que a banca vê)

```
[Tela 1] Contratante informa CNPJ + seleciona tipo de serviço (lista tabelada)
    ↓
Backend consulta dados públicos do CONTRATANTE (Receita Federal: CNAE, porte)
    ↓
Sistema carrega TABELA-PADRÃO DE PESOS = base do serviço escolhido + ajuste fino por CNAE
    (ver docs/SCORE_E_PESOS.md para a lógica exata)
    ↓
[Tela 2 - Chatbot] IA conversa sobre o contexto do negócio (NÃO pergunta peso direto)
    Cada resposta reposiciona os pesos DENTRO dos intervalos permitidos
    ↓
Sistema busca FORNECEDORES candidatos em dados públicos e calcula score de cada um
    (5 temas, fórmula 0-100, ver docs/SCORE_E_PESOS.md)
    ↓
[Tela 3 - Ranking] Lista ordenada por score, cada fornecedor com explicação
    gerada pela IA do PORQUÊ daquele score (quais temas pesaram)
```

**Decisão — por que CNPJ do contratante define o ponto de partida dos pesos:** usar o CNAE oficial (Receita Federal) como base é defensável ("o nicho declarado legalmente definiu o ponto de partida"), não arbitrário. O tipo de serviço refina porque o risco relevante é do contrato específico, não do setor geral do contratante.

**Decisão — por que o chatbot não pergunta peso diretamente:** se perguntasse "qual peso pra segurança?", revelaria a lógica e permitiria manipulação. Perguntando sobre contexto de negócio e traduzindo internamente pra posição dentro do intervalo, a lógica fica protegida e o resultado é defensável.

## Fluxo do Calibrador (roda como script, antes da demo)

```
1. Coleta empresas com sanção pública registrada (CEIS/CNEP, com data e motivo)
2. Para cada uma, monta o "estado" dela ANTES da data da sanção
3. Roda a fórmula atual → gera score
4. Identifica FALSOS POSITIVOS: empresa com score alto que depois foi sancionada
5. Para cada falso positivo, a IA lê o MOTIVO textual da sanção e classifica
   qual tema/subcritério deveria ter pesado mais (mapeamento texto→tema)
6. Ajusta esse peso para cima dentro do intervalo permitido
7. Re-roda em todo o conjunto, mede acurácia (quantos sancionados ficaram no fundo)
8. Repete até a acurácia parar de melhorar → salva os pesos calibrados
```

**Decisão — por que isso é script offline e não parte da demo:** calibração leva tempo e não é o que impressiona ao vivo. O que impressiona é o RESULTADO ("validamos contra X empresas reais"). Rodar isso na demo gastaria tempo e arriscaria falha; rodar antes e mostrar o número é mais seguro e mais forte.

**Decisão — por que a IA lê o motivo da sanção em vez de "descobrir sozinha":** os datasets públicos já registram o motivo/tipo da sanção. A IA mapeia esse texto para o tema correto da fórmula — isso é rápido e ancorado em dado real, em vez de investigação livre (lenta e imprecisa).

## Como os componentes se conectam

- `app/main.py` sobe o FastAPI e registra os routers.
- `app/routers/` expõe os endpoints (ver docs/ENDPOINTS.md). Cada router chama um service.
- `app/services/score_service.py` é a engine central: recebe dados de uma empresa + tabela de pesos, devolve score 0-100. Usada tanto pelo Produto quanto pelo Calibrador — fonte única de verdade do cálculo.
- `app/services/chatbot_service.py` gerencia a conversa e traduz respostas em ajuste de pesos (chama a API Anthropic).
- `app/services/data_sources.py` encapsula as chamadas aos dados públicos, com cache e fallback (ver docs/FONTES_DADOS.md).
- `app/services/calibration_service.py` é o loop de calibração (roda via script, não via endpoint na demo).
- `app/data/pesos_base.json` guarda a tabela-padrão de pesos por serviço/CNAE — gerada/atualizada pelo Calibrador, lida pelo Produto.
- `static/` é o frontend que consome os endpoints via fetch.

## Princípio de resiliência

`data_sources.py` sempre tenta a fonte pública ao vivo, mas mantém um cache local (seed) de empresas conhecidas. Se uma API pública falhar no dia, o sistema usa o seed e a demo continua. Nunca deixar uma falha de rede externa quebrar o fluxo na frente da banca.
