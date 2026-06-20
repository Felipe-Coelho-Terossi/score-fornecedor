PESOS_BASE_POR_NICHO: dict[str, dict[str, float]] = {
    "Segurança/Vigilância":  {"tema1": 0.35, "tema2": 0.20, "tema3": 0.15, "tema4": 0.20, "tema5": 0.10},
    "Limpeza/Facilities":    {"tema1": 0.25, "tema2": 0.20, "tema3": 0.15, "tema4": 0.30, "tema5": 0.10},
    "TI/Software":           {"tema1": 0.20, "tema2": 0.20, "tema3": 0.20, "tema4": 0.15, "tema5": 0.25},
    "Logística/Transporte":  {"tema1": 0.25, "tema2": 0.25, "tema3": 0.20, "tema4": 0.20, "tema5": 0.10},
    "Consultoria":           {"tema1": 0.30, "tema2": 0.20, "tema3": 0.20, "tema4": 0.15, "tema5": 0.15},
}

PESOS_DEFAULT: dict[str, float] = {
    "tema1": 0.25, "tema2": 0.20, "tema3": 0.20, "tema4": 0.20, "tema5": 0.15,
}
