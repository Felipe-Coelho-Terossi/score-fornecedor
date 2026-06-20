from typing import Optional

from fastapi import APIRouter, Query

from app.services.supabase_client import supabase

router = APIRouter(tags=["ranking"])


@router.get("/api/ranking-geral")
def ranking_geral(setor: Optional[str] = Query(default=None)):
    try:
        todos_raw = supabase.table("empresas").select("cnpj, razao_social, nicho_servico, score_wehandle, explicacao_wehandle").execute().data
        todos = []
        for e in todos_raw:
            explicacao = e.pop("explicacao_wehandle", None)
            todos.append({**e, "explicacao": explicacao})

        setores_disponiveis = sorted({e["nicho_servico"] for e in todos if e.get("nicho_servico")})

        if setor:
            fornecedores = [e for e in todos if e.get("nicho_servico") == setor]
        else:
            fornecedores = todos

        fornecedores.sort(key=lambda e: (e.get("score_wehandle") or 0), reverse=True)

        return {
            "success": True,
            "data": {"fornecedores": fornecedores, "setores_disponiveis": setores_disponiveis},
            "error": None,
        }

    except Exception as exc:
        return {"success": False, "data": None, "error": str(exc)}
