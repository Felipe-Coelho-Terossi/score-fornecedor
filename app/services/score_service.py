"""Cálculo de score de compliance por fornecedor (Score wehandle e personalizado)."""

from datetime import date

# Intervalos de clamp por tema — usados no guard-rail do score personalizado
_INTERVALOS: dict[str, tuple[float, float]] = {
    "tema1": (0.15, 0.40),
    "tema2": (0.10, 0.30),
    "tema3": (0.10, 0.30),
    "tema4": (0.10, 0.35),
    "tema5": (0.05, 0.25),
}


def calcular_nota_tema1_reputacao(sancoes: list[dict]) -> float:
    """Nota 0-100 para Reputação e Conduta com base nos registros de sanção."""
    if not sancoes:
        return 100.0
    if any(s["ativa"] for s in sancoes):
        return 0.0
    return 50.0


def calcular_nota_tema2_situacao_legal(situacao_cadastral: str) -> float:
    """Nota 0-100 para Situação Legal da Empresa com base no cadastro da Receita Federal."""
    if situacao_cadastral == "ATIVA":
        return 100.0
    if situacao_cadastral in ("SUSPENSA", "INAPTA"):
        return 40.0
    return 0.0  # BAIXADA, inexistente ou qualquer outro valor


def calcular_nota_tema3_saude_fiscal(
    tem_divida_ativa: bool,
    divida_pequena_ou_parcelada: bool = False,
) -> float:
    """Nota 0-100 para Saúde Fiscal com base em inscrição em dívida ativa (PGFN).

    # TODO: integrar com dados reais da PGFN (CSV trimestral de devedores) — nice-to-have
    """
    if not tem_divida_ativa:
        return 100.0
    if divida_pequena_ou_parcelada:
        return 50.0
    return 0.0


def calcular_nota_tema4_historico_juridico(
    processos_trabalhistas: int = 0,
    processos_civeis_baixo_valor: int = 0,
) -> float:
    """Nota 0-100 para Histórico Jurídico com base em processos ativos.

    # TODO: integrar com DataJud CNJ (API pública) — nice-to-have
    """
    if processos_trabalhistas > 0:
        return 0.0
    if processos_civeis_baixo_valor > 0:
        return 50.0
    return 100.0


def calcular_nota_tema5_porte(data_abertura: str, porte: str) -> float:
    """Nota 0-100 para Porte e Estabilidade com base na maturidade da empresa.

    `porte` é parâmetro reservado para refinamento futuro — não entra na conta agora.
    """
    abertura = date.fromisoformat(data_abertura)
    anos = (date.today() - abertura).days / 365.25
    if anos >= 5:
        return 100.0
    if anos >= 1:
        return 50.0
    return 20.0


def _clamp_e_normalizar(pesos: dict[str, float]) -> dict[str, float]:
    """Aplica clamp por intervalo de tema e normaliza a soma para 1.0."""
    clampeados = {
        tema: max(_INTERVALOS[tema][0], min(_INTERVALOS[tema][1], pesos[tema]))
        for tema in _INTERVALOS
    }
    soma = sum(clampeados.values())
    return {tema: v / soma for tema, v in clampeados.items()}


def calcular_score(dados_empresa: dict, pesos: dict[str, float]) -> dict:
    """Calcula score 0-100 para um fornecedor dado um vetor de pesos.

    Args:
        dados_empresa: deve conter `situacao_cadastral`, `data_abertura`, `porte`
                       e `sancoes` (lista de dicts da tabela sancoes).
        pesos: dict com chaves tema1..tema5 (soma ~1.0 antes do guard-rail).

    Returns:
        Dict com `score_final` (1 casa decimal), `notas_temas` e `pesos_usados`
        (já clampeados e normalizados).
    """
    notas: dict[str, float] = {
        "tema1": calcular_nota_tema1_reputacao(dados_empresa.get("sancoes", [])),
        "tema2": calcular_nota_tema2_situacao_legal(dados_empresa.get("situacao_cadastral", "")),
        # TODO: substituir False por consulta real à PGFN quando integrado
        "tema3": calcular_nota_tema3_saude_fiscal(tem_divida_ativa=False),
        # TODO: substituir 0 por consulta real ao DataJud quando integrado
        "tema4": calcular_nota_tema4_historico_juridico(),
        "tema5": calcular_nota_tema5_porte(
            dados_empresa.get("data_abertura", ""),
            dados_empresa.get("porte", ""),
        ),
    }

    pesos_usados = _clamp_e_normalizar(pesos)
    score_final = sum(pesos_usados[tema] * notas[tema] for tema in notas)

    return {
        "score_final": round(score_final, 1),
        "notas_temas": notas,
        "pesos_usados": pesos_usados,
    }
