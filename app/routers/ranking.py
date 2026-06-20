from fastapi import APIRouter
from app.models.ranking import RankingRequest
from app.services.supabase_client import supabase, supabase_admin
from app.services.score_service import calcular_score

router = APIRouter(prefix="/api/ranking", tags=["ranking"])


@router.post("/gerar")
def gerar_ranking(body: RankingRequest):
    try:
        query = supabase.table("empresas").select("*")
        if body.cnpjs_candidatos:
            query = query.in_("cnpj", body.cnpjs_candidatos)
        empresas = query.execute().data

        resultados = []
        for empresa in empresas:
            cnpj = empresa["cnpj"]

            sancoes = (
                supabase.table("sancoes")
                .select("*")
                .eq("cnpj", cnpj)
                .execute()
                .data
            )

            dados_empresa = {
                "situacao_cadastral": empresa.get("situacao_cadastral", ""),
                "data_abertura": empresa.get("data_abertura", "2000-01-01"),
                "porte": empresa.get("porte", ""),
                "sancoes": sancoes,
            }

            resultado_score = calcular_score(dados_empresa, body.pesos)
            score_final = resultado_score["score_final"]
            notas_temas = resultado_score["notas_temas"]
            pesos_usados = resultado_score["pesos_usados"]

            supabase_admin.table("simulacoes").insert({
                "cnpj": cnpj,
                "contratante_cnpj": body.contratante_cnpj,
                "contexto": {
                    "tipo_servico": body.tipo_servico,
                    "pesos_usados": pesos_usados,
                },
                "notas_temas": notas_temas,
                "score_final": score_final,
                "explicacao": None,
                "tipo_execucao": "produto",
            }).execute()

            resultados.append({
                "cnpj": cnpj,
                "razao_social": empresa.get("razao_social"),
                "score_personalizado": score_final,
                "score_wehandle": empresa.get("score_wehandle"),
                "notas_temas": notas_temas,
                "explicacao": None,
                "explicacao_wehandle": empresa.get("explicacao_wehandle"),
            })

        resultados.sort(key=lambda x: x["score_personalizado"], reverse=True)

        return {"success": True, "data": {"fornecedores": resultados}, "error": None}

    except Exception as e:
        return {"success": False, "data": None, "error": str(e)}
