from pydantic import BaseModel


class RankingRequest(BaseModel):
    tipo_servico: str
    pesos: dict[str, float]
    contratante_cnpj: str
    cnpjs_candidatos: list[str] | None = None
