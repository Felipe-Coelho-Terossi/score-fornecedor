from typing import Optional

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.data.roteiros_chatbot import ROTEIROS_CHATBOT

router = APIRouter(tags=["chatbot"])


class ResponderRequest(BaseModel):
    tipo_servico: str
    pergunta_id: str
    opcao_id: str
    pesos_atuais: dict[str, float]


@router.get("/api/chatbot/roteiro/{tipo_servico:path}")
def get_roteiro(tipo_servico: str):
    perguntas = ROTEIROS_CHATBOT.get(tipo_servico)
    if perguntas is None:
        return JSONResponse(
            status_code=404,
            content={"success": False, "data": None, "error": "Tipo de serviço não encontrado"},
        )
    return {"success": True, "data": {"perguntas": perguntas}, "error": None}


@router.post("/api/chatbot/responder")
def responder(body: ResponderRequest):
    roteiro = ROTEIROS_CHATBOT.get(body.tipo_servico)
    if roteiro is None:
        return JSONResponse(
            status_code=404,
            content={"success": False, "data": None, "error": "Tipo de serviço não encontrado"},
        )

    pergunta = next((p for p in roteiro if p["id"] == body.pergunta_id), None)
    if pergunta is None:
        return JSONResponse(
            status_code=404,
            content={"success": False, "data": None, "error": "Pergunta não encontrada"},
        )

    opcao = next((o for o in pergunta["opcoes"] if o["id"] == body.opcao_id), None)
    if opcao is None:
        return JSONResponse(
            status_code=404,
            content={"success": False, "data": None, "error": "Opção não encontrada"},
        )

    pesos_atualizados = {
        tema: valor + opcao["ajustes_peso"].get(tema, 0.0)
        for tema, valor in body.pesos_atuais.items()
    }

    idx_atual = next(i for i, p in enumerate(roteiro) if p["id"] == body.pergunta_id)
    eh_ultima = idx_atual == len(roteiro) - 1

    return {
        "success": True,
        "data": {
            "pesos_atualizados": pesos_atualizados,
            "proxima_pergunta": None if eh_ultima else roteiro[idx_atual + 1],
            "conversa_completa": eh_ultima,
        },
        "error": None,
    }
