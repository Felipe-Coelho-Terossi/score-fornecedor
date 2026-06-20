"""
Roteiros fixos do chatbot, um por tipo de serviço.
3 perguntas por roteiro, opções de múltipla escolha.
Cada opção tem um "ajustes_peso": dict com delta a aplicar em cada tema
(antes do clamp+normalização em score_service._clamp_e_normalizar).

Os deltas são pequenos e ficam dentro do espaço definido pelos intervalos
em docs/SCORE_E_PESOS.md — o guard-rail garante que nunca saem do intervalo
do tema, mesmo que a soma dos deltas das 3 respostas ultrapasse.
"""

ROTEIROS_CHATBOT = {
    "Segurança/Vigilância": [
        {
            "id": "seg_p1",
            "texto": "Qual o volume de pessoas/patrimônio sob responsabilidade do fornecedor neste contrato?",
            "opcoes": [
                {"id": "seg_p1_baixo", "texto": "Baixo (ex: posto único, horário comercial)", "ajustes_peso": {}},
                {"id": "seg_p1_medio", "texto": "Médio (ex: 2-5 postos, período estendido)", "ajustes_peso": {"tema1": 0.03, "tema4": 0.02}},
                {"id": "seg_p1_alto", "texto": "Alto (ex: vigilância armada, grande circulação de pessoas)", "ajustes_peso": {"tema1": 0.05, "tema4": 0.04}},
            ],
        },
        {
            "id": "seg_p2",
            "texto": "O contrato envolve acesso a áreas com dados sensíveis ou valores financeiros?",
            "opcoes": [
                {"id": "seg_p2_nao", "texto": "Não", "ajustes_peso": {}},
                {"id": "seg_p2_sim", "texto": "Sim", "ajustes_peso": {"tema1": 0.04, "tema3": 0.02}},
            ],
        },
        {
            "id": "seg_p3",
            "texto": "Qual a duração prevista do contrato?",
            "opcoes": [
                {"id": "seg_p3_curto", "texto": "Curto prazo (até 6 meses)", "ajustes_peso": {"tema5": -0.02}},
                {"id": "seg_p3_medio", "texto": "Médio prazo (6 meses a 2 anos)", "ajustes_peso": {}},
                {"id": "seg_p3_longo", "texto": "Longo prazo (2+ anos)", "ajustes_peso": {"tema5": 0.03, "tema4": 0.02}},
            ],
        },
    ],
    "Limpeza/Facilities": [
        {
            "id": "lim_p1",
            "texto": "Quantos profissionais o fornecedor vai alocar neste contrato?",
            "opcoes": [
                {"id": "lim_p1_baixo", "texto": "Até 5 profissionais", "ajustes_peso": {}},
                {"id": "lim_p1_medio", "texto": "6 a 20 profissionais", "ajustes_peso": {"tema4": 0.03}},
                {"id": "lim_p1_alto", "texto": "Mais de 20 profissionais", "ajustes_peso": {"tema4": 0.05}},
            ],
        },
        {
            "id": "lim_p2",
            "texto": "O ambiente de trabalho envolve riscos específicos (químicos, altura, áreas restritas)?",
            "opcoes": [
                {"id": "lim_p2_nao", "texto": "Não, ambiente padrão", "ajustes_peso": {}},
                {"id": "lim_p2_sim", "texto": "Sim", "ajustes_peso": {"tema4": 0.04, "tema1": 0.02}},
            ],
        },
        {
            "id": "lim_p3",
            "texto": "Qual a frequência do serviço?",
            "opcoes": [
                {"id": "lim_p3_pontual", "texto": "Pontual/eventual", "ajustes_peso": {"tema5": -0.02}},
                {"id": "lim_p3_recorrente", "texto": "Recorrente (diário/semanal)", "ajustes_peso": {"tema5": 0.02}},
            ],
        },
    ],
    "TI/Software": [
        {
            "id": "ti_p1",
            "texto": "O fornecedor terá acesso a sistemas de produção ou dados de clientes?",
            "opcoes": [
                {"id": "ti_p1_nao", "texto": "Não, apenas ambiente de testes", "ajustes_peso": {}},
                {"id": "ti_p1_sim", "texto": "Sim, acesso a produção/dados reais", "ajustes_peso": {"tema1": 0.04, "tema3": 0.02}},
            ],
        },
        {
            "id": "ti_p2",
            "texto": "Qual a criticidade da solução para a operação do seu negócio?",
            "opcoes": [
                {"id": "ti_p2_baixa", "texto": "Baixa (ferramenta de apoio)", "ajustes_peso": {}},
                {"id": "ti_p2_media", "texto": "Média (parte do fluxo operacional)", "ajustes_peso": {"tema5": 0.03}},
                {"id": "ti_p2_alta", "texto": "Alta (sistema core do negócio)", "ajustes_peso": {"tema5": 0.05, "tema1": 0.02}},
            ],
        },
        {
            "id": "ti_p3",
            "texto": "O contrato prevê suporte contínuo pós-entrega?",
            "opcoes": [
                {"id": "ti_p3_nao", "texto": "Não, entrega única", "ajustes_peso": {}},
                {"id": "ti_p3_sim", "texto": "Sim, suporte contínuo", "ajustes_peso": {"tema5": 0.03, "tema4": 0.02}},
            ],
        },
    ],
    "Logística/Transporte": [
        {
            "id": "log_p1",
            "texto": "O serviço envolve transporte de carga de alto valor ou sensível?",
            "opcoes": [
                {"id": "log_p1_nao", "texto": "Não", "ajustes_peso": {}},
                {"id": "log_p1_sim", "texto": "Sim", "ajustes_peso": {"tema1": 0.04, "tema3": 0.03}},
            ],
        },
        {
            "id": "log_p2",
            "texto": "Qual o volume médio de entregas/operações por mês?",
            "opcoes": [
                {"id": "log_p2_baixo", "texto": "Baixo (até 100/mês)", "ajustes_peso": {}},
                {"id": "log_p2_medio", "texto": "Médio (100 a 1000/mês)", "ajustes_peso": {"tema4": 0.02}},
                {"id": "log_p2_alto", "texto": "Alto (mais de 1000/mês)", "ajustes_peso": {"tema4": 0.04, "tema2": 0.02}},
            ],
        },
        {
            "id": "log_p3",
            "texto": "Há subcontratação prevista para parte da operação?",
            "opcoes": [
                {"id": "log_p3_nao", "texto": "Não", "ajustes_peso": {}},
                {"id": "log_p3_sim", "texto": "Sim", "ajustes_peso": {"tema1": 0.03, "tema4": 0.02}},
            ],
        },
    ],
    "Consultoria": [
        {
            "id": "con_p1",
            "texto": "A consultoria terá acesso a informações estratégicas ou confidenciais?",
            "opcoes": [
                {"id": "con_p1_nao", "texto": "Não", "ajustes_peso": {}},
                {"id": "con_p1_sim", "texto": "Sim", "ajustes_peso": {"tema1": 0.05}},
            ],
        },
        {
            "id": "con_p2",
            "texto": "O escopo do projeto envolve recomendações que afetam decisões regulatórias/fiscais?",
            "opcoes": [
                {"id": "con_p2_nao", "texto": "Não", "ajustes_peso": {}},
                {"id": "con_p2_sim", "texto": "Sim", "ajustes_peso": {"tema3": 0.04, "tema4": 0.02}},
            ],
        },
        {
            "id": "con_p3",
            "texto": "Qual a duração prevista do projeto de consultoria?",
            "opcoes": [
                {"id": "con_p3_curto", "texto": "Curto (até 3 meses)", "ajustes_peso": {}},
                {"id": "con_p3_longo", "texto": "Longo (3+ meses, contrato continuado)", "ajustes_peso": {"tema5": 0.04}},
            ],
        },
    ],
}
