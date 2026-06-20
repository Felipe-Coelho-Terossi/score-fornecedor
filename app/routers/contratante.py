import re

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

router = APIRouter(tags=["contratante"])


class ValidarCnpjRequest(BaseModel):
    cnpj: str


@router.post("/api/contratante/validar")
def validar_contratante(body: ValidarCnpjRequest):
    cnpj_limpo = re.sub(r"\D", "", body.cnpj)

    if len(cnpj_limpo) != 14:
        return JSONResponse(
            status_code=400,
            content={"success": False, "data": None, "error": "CNPJ inválido"},
        )

    return {
        "success": True,
        "data": {
            "cnpj": cnpj_limpo,
            "razao_social": "Empresa Contratante Demo",
            "cnae": "6201-5/01",
            "porte": "Médio porte",
        },
        "error": None,
    }
