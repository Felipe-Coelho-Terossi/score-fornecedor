"""
Aplica explicacoes_wehandle às 20 empresas-seed.
Execute a partir da raiz do projeto:
    python -X utf8 seed_data/aplicar_explicacoes.py
"""

import sys
import os
import json

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.supabase_client import supabase_admin

ARQUIVO_JSON = os.path.join(os.path.dirname(__file__), "explicacoes_finais.json")

_SQL_CRIAR_COLUNA = (
    "ALTER TABLE empresas ADD COLUMN IF NOT EXISTS explicacao_wehandle text;"
)


def _coluna_faltando(erro) -> bool:
    # PostgREST retorna PGRST204 quando a coluna não existe no schema cache
    if isinstance(erro, dict):
        return erro.get("code") == "PGRST204"
    return "pgrst204" in str(erro).lower() or (
        "does not exist" in str(erro).lower() and "column" in str(erro).lower()
    )


def aplicar():
    with open(ARQUIVO_JSON, encoding="utf-8") as f:
        explicacoes = json.load(f)

    ok = 0
    erros = []

    for item in explicacoes:
        cnpj = item["cnpj"]
        try:
            supabase_admin.table("empresas").update(
                {"explicacao_wehandle": item["explicacao"]}
            ).eq("cnpj", cnpj).execute()
            ok += 1
        except Exception as exc:
            msg = str(exc)
            if _coluna_faltando(exc.args[0] if exc.args else msg):
                print("\nA coluna 'explicacao_wehandle' não existe na tabela 'empresas'.")
                print("Execute o SQL abaixo no painel do Supabase (SQL Editor) e rode este script novamente:\n")
                print(f"    {_SQL_CRIAR_COLUNA}\n")
                return
            erros.append(f"CNPJ {cnpj}: {msg}")

    print(f"\nResultado:")
    print(f"  Updates com sucesso : {ok}")
    if erros:
        print(f"\nErros ({len(erros)}):")
        for e in erros:
            print(f"  {e}")
    else:
        print("  Nenhum erro encontrado.")


if __name__ == "__main__":
    aplicar()
