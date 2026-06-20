from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.services.supabase_client import supabase

router = APIRouter(tags=["fornecedor"])

_CAMPOS_EMPRESA = "cnpj, razao_social, cnae, nicho_servico, porte, data_abertura, situacao_cadastral, score_wehandle, notas_temas_wehandle, explicacao_wehandle"


@router.get("/api/fornecedor/{cnpj}")
def detalhe_fornecedor(cnpj: str):
    try:
        resultado = (
            supabase.table("empresas")
            .select(_CAMPOS_EMPRESA)
            .eq("cnpj", cnpj)
            .execute()
        )

        if not resultado.data:
            return JSONResponse(
                status_code=404,
                content={"success": False, "data": None, "error": "Fornecedor não encontrado"},
            )

        empresa = resultado.data[0]

        sancoes = (
            supabase.table("sancoes")
            .select("*")
            .eq("cnpj", cnpj)
            .execute()
            .data
        )

        explicacao = empresa.pop("explicacao_wehandle", None)
        return {
            "success": True,
            "data": {**empresa, "explicacao": explicacao, "sancoes": sancoes},
            "error": None,
        }

    except Exception as exc:
        return JSONResponse(
            status_code=500,
            content={"success": False, "data": None, "error": str(exc)},
        )
