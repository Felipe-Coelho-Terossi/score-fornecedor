from datetime import datetime
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel

from app.services.supabase_client import supabase, supabase_admin
from app.services.score_service import calcular_score
from app.data.pesos_base import PESOS_BASE_POR_NICHO, PESOS_DEFAULT

router = APIRouter(tags=["internal"])


class ScoreWehandleRequest(BaseModel):
    cnpj: Optional[str] = None


@router.post("/internal/calcular-score-wehandle")
def calcular_score_wehandle(body: ScoreWehandleRequest):
    try:
        query = supabase.table("empresas").select("*")
        if body.cnpj:
            query = query.eq("cnpj", body.cnpj)
        empresas = query.execute().data

        atualizadas = 0
        erros = []

        for empresa in empresas:
            cnpj = empresa["cnpj"]
            try:
                sancoes = (
                    supabase.table("sancoes")
                    .select("*")
                    .eq("cnpj", cnpj)
                    .execute()
                    .data
                )

                nicho = empresa.get("nicho_servico", "")
                pesos = PESOS_BASE_POR_NICHO.get(nicho, PESOS_DEFAULT)

                dados_empresa = {
                    "situacao_cadastral": empresa.get("situacao_cadastral", ""),
                    "data_abertura": empresa.get("data_abertura", "2000-01-01"),
                    "porte": empresa.get("porte", ""),
                    "sancoes": sancoes,
                }

                resultado = calcular_score(dados_empresa, pesos)

                supabase_admin.table("empresas").update({
                    "score_wehandle": resultado["score_final"],
                    "notas_temas_wehandle": resultado["notas_temas"],
                    "score_wehandle_atualizado_em": datetime.utcnow().isoformat(),
                }).eq("cnpj", cnpj).execute()

                atualizadas += 1

            except Exception as exc:
                erros.append(f"CNPJ {cnpj}: {exc}")

        data: dict = {"empresas_atualizadas": atualizadas}
        if erros:
            data["erros"] = erros

        return {"success": True, "data": data, "error": None}

    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
