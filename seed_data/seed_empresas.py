"""
Seed de 20 empresas fictícias (mas com aparência realística) para a demo
do Score do Fornecedor. CNPJs são fictícios (formato válido, mas inventados
- não correspondem a empresas reais). Nomes também são fictícios.

Distribuição: 4 empresas por nicho x 5 nichos.
Cada nicho tem: 1 empresa "limpa" (sem sanção), 2 intermediárias, 1 com sanção ativa.
"""

EMPRESAS_SEED = [
    # ---------- SEGURANÇA / VIGILÂNCIA ----------
    {
        "cnpj": "12345678000101",
        "razao_social": "Vigilância Sul Brasileira Ltda.",
        "cnae": "8011-1/01",
        "nicho_servico": "Segurança/Vigilância",
        "porte": "Médio porte",
        "data_abertura": "2014-03-12",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "12345678000202",
        "razao_social": "Protege Brasil Segurança Patrimonial S.A.",
        "cnae": "8011-1/01",
        "nicho_servico": "Segurança/Vigilância",
        "porte": "Grande porte",
        "data_abertura": "2009-07-21",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CNEP", "tipo": "Multa", "motivo": "Irregularidade em processo licitatório de contrato de vigilância", "data_inicio": "2024-02-10", "data_fim": None, "ativa": True},
    },
    {
        "cnpj": "12345678000303",
        "razao_social": "Guarda Vip Serviços de Segurança Ltda.",
        "cnae": "8011-1/02",
        "nicho_servico": "Segurança/Vigilância",
        "porte": "Pequeno porte",
        "data_abertura": "2019-11-05",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "12345678000404",
        "razao_social": "Centurion Vigilância Armada Ltda.",
        "cnae": "8011-1/01",
        "nicho_servico": "Segurança/Vigilância",
        "porte": "Médio porte",
        "data_abertura": "2011-05-18",
        "situacao_cadastral": "SUSPENSA",
        "sancao": {"fonte": "CEIS", "tipo": "Suspensão temporária", "motivo": "Descumprimento de cláusula contratual em contrato público de vigilância", "data_inicio": "2025-08-01", "data_fim": "2027-08-01", "ativa": True},
    },

    # ---------- LIMPEZA / FACILITIES ----------
    {
        "cnpj": "23456789000101",
        "razao_social": "Limpa Tudo Facilities Ltda.",
        "cnae": "8121-4/00",
        "nicho_servico": "Limpeza/Facilities",
        "porte": "Médio porte",
        "data_abertura": "2016-01-30",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "23456789000202",
        "razao_social": "Higilar Serviços de Conservação S.A.",
        "cnae": "8121-4/00",
        "nicho_servico": "Limpeza/Facilities",
        "porte": "Grande porte",
        "data_abertura": "2007-09-14",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CEIS", "tipo": "Advertência", "motivo": "Atraso reiterado na entrega de relatórios de execução contratual", "data_inicio": "2022-04-15", "data_fim": "2023-04-15", "ativa": False},
    },
    {
        "cnpj": "23456789000303",
        "razao_social": "Brilha Mais Facilities Ltda.",
        "cnae": "8121-4/00",
        "nicho_servico": "Limpeza/Facilities",
        "porte": "Pequeno porte",
        "data_abertura": "2020-06-22",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "23456789000404",
        "razao_social": "CleanMax Facilities e Serviços Ltda.",
        "cnae": "8121-4/00",
        "nicho_servico": "Limpeza/Facilities",
        "porte": "Médio porte",
        "data_abertura": "2013-10-08",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CNEP", "tipo": "Multa", "motivo": "Irregularidade trabalhista identificada em fiscalização de contrato público", "data_inicio": "2024-11-20", "data_fim": None, "ativa": True},
    },

    # ---------- TI / SOFTWARE ----------
    {
        "cnpj": "34567890000101",
        "razao_social": "TechFlow Soluções em TI S.A.",
        "cnae": "6201-5/01",
        "nicho_servico": "TI/Software",
        "porte": "Médio porte",
        "data_abertura": "2017-02-17",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "34567890000202",
        "razao_social": "Nimbus Code Tecnologia Ltda.",
        "cnae": "6201-5/01",
        "nicho_servico": "TI/Software",
        "porte": "Pequeno porte",
        "data_abertura": "2021-08-09",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "34567890000303",
        "razao_social": "DataCore Sistemas e Consultoria Ltda.",
        "cnae": "6202-3/00",
        "nicho_servico": "TI/Software",
        "porte": "Grande porte",
        "data_abertura": "2005-04-03",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CEIS", "tipo": "Impedimento de licitar", "motivo": "Fraude em processo licitatório de fornecimento de sistemas", "data_inicio": "2023-09-12", "data_fim": "2026-09-12", "ativa": True},
    },
    {
        "cnpj": "34567890000404",
        "razao_social": "Vetor Digital Software House Ltda.",
        "cnae": "6201-5/01",
        "nicho_servico": "TI/Software",
        "porte": "Médio porte",
        "data_abertura": "2015-12-01",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },

    # ---------- LOGÍSTICA / TRANSPORTE ----------
    {
        "cnpj": "45678901000101",
        "razao_social": "Logmix Transportes e Distribuição Ltda.",
        "cnae": "4930-2/02",
        "nicho_servico": "Logística/Transporte",
        "porte": "Médio porte",
        "data_abertura": "2012-06-25",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "45678901000202",
        "razao_social": "RotaCerta Logística Integrada S.A.",
        "cnae": "4930-2/02",
        "nicho_servico": "Logística/Transporte",
        "porte": "Grande porte",
        "data_abertura": "2008-03-19",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CEIS", "tipo": "Multa", "motivo": "Descumprimento de prazos contratuais em contrato de transporte público", "data_inicio": "2022-01-05", "data_fim": "2023-01-05", "ativa": False},
    },
    {
        "cnpj": "45678901000303",
        "razao_social": "TransVia Cargas e Encomendas Ltda.",
        "cnae": "4930-2/01",
        "nicho_servico": "Logística/Transporte",
        "porte": "Pequeno porte",
        "data_abertura": "2018-09-30",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "45678901000404",
        "razao_social": "Expresso Atlântico Logística Ltda.",
        "cnae": "4930-2/02",
        "nicho_servico": "Logística/Transporte",
        "porte": "Médio porte",
        "data_abertura": "2010-11-11",
        "situacao_cadastral": "BAIXADA",
        "sancao": {"fonte": "CNEP", "tipo": "Multa e rescisão contratual", "motivo": "Subcontratação irregular não informada em contrato de transporte público", "data_inicio": "2025-03-01", "data_fim": None, "ativa": True},
    },

    # ---------- CONSULTORIA ----------
    {
        "cnpj": "56789012000101",
        "razao_social": "Cresce Consultoria Empresarial Ltda.",
        "cnae": "7020-4/00",
        "nicho_servico": "Consultoria",
        "porte": "Pequeno porte",
        "data_abertura": "2019-04-14",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "56789012000202",
        "razao_social": "Prisma Consultoria e Gestão S.A.",
        "cnae": "7020-4/00",
        "nicho_servico": "Consultoria",
        "porte": "Grande porte",
        "data_abertura": "2006-02-28",
        "situacao_cadastral": "ATIVA",
        "sancao": None,
    },
    {
        "cnpj": "56789012000303",
        "razao_social": "Avante Consultoria de Negócios Ltda.",
        "cnae": "7020-4/00",
        "nicho_servico": "Consultoria",
        "porte": "Médio porte",
        "data_abertura": "2014-08-07",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CEIS", "tipo": "Advertência", "motivo": "Inconsistência em relatório técnico entregue em contrato de consultoria pública", "data_inicio": "2023-05-22", "data_fim": "2024-05-22", "ativa": False},
    },
    {
        "cnpj": "56789012000404",
        "razao_social": "Horizonte Consultoria Estratégica Ltda.",
        "cnae": "7020-4/00",
        "nicho_servico": "Consultoria",
        "porte": "Médio porte",
        "data_abertura": "2016-10-19",
        "situacao_cadastral": "ATIVA",
        "sancao": {"fonte": "CNEP", "tipo": "Multa", "motivo": "Conflito de interesse não declarado em contrato de consultoria pública", "data_inicio": "2024-07-15", "data_fim": None, "ativa": True},
    },
]

if __name__ == "__main__":
    import json
    print(f"Total de empresas: {len(EMPRESAS_SEED)}")
    print(f"Com sanção ativa: {sum(1 for e in EMPRESAS_SEED if e['sancao'] and e['sancao']['ativa'])}")
    print(f"Com sanção expirada: {sum(1 for e in EMPRESAS_SEED if e['sancao'] and not e['sancao']['ativa'])}")
    print(f"Sem sanção: {sum(1 for e in EMPRESAS_SEED if not e['sancao'])}")
