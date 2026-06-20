"""
Popula o banco Supabase com as empresas e sanções do seed.
Execute a partir da raiz do projeto:
    python -X utf8 seed_data/popular_seed.py
"""

import sys
import os

# Garante UTF-8 em todas as operações de I/O no Windows (evita cp1252 como default)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from supabase import create_client
from seed_data.seed_empresas import EMPRESAS_SEED
from app.config import SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY

# Seed é operação administrativa — usa service role key para ignorar RLS
supabase = create_client(SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY)

CAMPOS_EMPRESA = [
    "cnpj", "razao_social", "cnae", "nicho_servico",
    "porte", "data_abertura", "situacao_cadastral",
]

CAMPOS_SANCAO = [
    "cnpj", "fonte", "tipo", "motivo", "data_inicio", "data_fim", "ativa",
]


def popular():
    empresas_ok = 0
    sancoes_ok = 0
    erros = []

    for empresa in EMPRESAS_SEED:
        cnpj = empresa["cnpj"]

        # --- upsert empresa ---
        try:
            row_empresa = {k: empresa[k] for k in CAMPOS_EMPRESA}
            supabase.table("empresas").upsert(row_empresa, on_conflict="cnpj").execute()
            empresas_ok += 1
        except Exception as exc:
            erros.append(f"[empresas] CNPJ {cnpj}: {exc}")
            continue  # sem empresa, não tenta inserir sanção

        # --- insert sanção (se houver) ---
        if empresa["sancao"] is None:
            continue

        try:
            # Remove sancoes existentes deste CNPJ para evitar duplicatas ao
            # rodar o script mais de uma vez (seed é idempotente).
            supabase.table("sancoes").delete().eq("cnpj", cnpj).execute()

            row_sancao = {"cnpj": cnpj, **{k: empresa["sancao"][k] for k in CAMPOS_SANCAO[1:]}}
            supabase.table("sancoes").insert(row_sancao).execute()
            sancoes_ok += 1
        except Exception as exc:
            erros.append(f"[sancoes]  CNPJ {cnpj}: {exc}")

    print(f"\nResultado do seed:")
    print(f"  Empresas inseridas/atualizadas : {empresas_ok}")
    print(f"  Sanções inseridas              : {sancoes_ok}")

    if erros:
        print(f"\nErros ({len(erros)}):")
        for e in erros:
            print(f"  {e}")
    else:
        print("\nNenhum erro encontrado.")


if __name__ == "__main__":
    popular()
