import re

RULES = [
    {
        "code": "001",
        "abbr": "FAC",
        "name": "Factura de Venta en Salud",
        "group": "Facturación",
        "patterns": [
            r"factura\s+de\s+venta",
            r"cufe",
            r"valor\s+total",
        ],
        "threshold": 2
    },
    {
        "code": "2.1",
        "abbr": "HEV",
        "name": "Resumen de Atención u Hoja de Evolución",
        "group": "Registro de Salud",
        "patterns": [
            r"hoja\s+de\s+evoluci[oó]n",
            r"evoluci[oó]n\s+cl[ií]nica",
            r"resumen\s+de\s+atenci[oó]n",
        ],
        "threshold": 2
    },
    {
        "code": "2.2",
        "abbr": "EPI",
        "name": "Epicrisis",
        "group": "Registro de Salud",
        "patterns": [
            r"epicrisis",
            r"diagn[oó]stico\s+de\s+egreso",
            r"resumen\s+de\s+hospitalizaci[oó]n",
        ],
        "threshold": 2
    },
    {
        "code": "003",
        "abbr": "PDX",
        "name": "Resultado Procedimientos Apoyo Diagnóstico",
        "group": "Diagnóstico",
        "patterns": [
            r"resultado",
            r"laboratorio",
            r"imagenolog[ií]a",
        ],
        "threshold": 2
    },
    {
        "code": "004",
        "abbr": "DQX",
        "name": "Descripción Quirúrgica",
        "group": "Quirúrgico",
        "patterns": [
            r"descripci[oó]n\s+quir[uú]rgica",
            r"acto\s+quir[uú]rgico",
            r"sala\s+de\s+cirug[ií]a",
        ],
        "threshold": 2
    },
    {
        "code": "005",
        "abbr": "RAN",
        "name": "Registro de Anestesia",
        "group": "Quirúrgico",
        "patterns": [
            r"anestesia",
            r"anestes[ií]ologo",
            r"monitorizaci[oó]n",
        ],
        "threshold": 2
    },
    {
        "code": "006",
        "abbr": "CRC",
        "name": "Comprobante de Recibido del Usuario",
        "group": "Administrativo",
        "patterns": [
            r"comprobante\s+de\s+recibido",
            r"firma\s+del\s+usuario",
            r"recib[ií]\s+conforme",
        ],
        "threshold": 2
    },
    {
        "code": "7.1",
        "abbr": "TAP",
        "name": "Traslado Asistencial de Pacientes",
        "group": "Transporte",
        "patterns": [
            r"traslado\s+asistencial",
            r"ambulancia",
            r"remisi[oó]n",
        ],
        "threshold": 2
    },
    {
        "code": "7.2",
        "abbr": "TNA",
        "name": "Transporte No Asistencial Ambulatorio",
        "group": "Transporte",
        "patterns": [
            r"transporte\s+no\s+asistencial",
            r"traslado\s+ambulatorio",
            r"desplazamiento\s+no\s+urgente",
        ],
        "threshold": 2
    },
    {
        "code": "8.1",
        "abbr": "FAT",
        "name": "Factura a Aseguradora SOAT/ADRES",
        "group": "Facturación",
        "patterns": [
            r"soat",
            r"adres",
            r"reclamaci[oó]n\s+soat",
        ],
        "threshold": 2
    },
    {
        "code": "8.2",
        "abbr": "FMO",
        "name": "Factura Material de Osteosíntesis",
        "group": "Facturación",
        "patterns": [
            r"osteos[ií]ntesis",
            r"implante",
            r"material\s+quir[uú]rgico",
        ],
        "threshold": 2
    },
    {
        "code": "009",
        "abbr": "OPF",
        "name": "Orden o Prescripción Facultativa",
        "group": "Orden Médica",
        "patterns": [
            r"orden\s+m[eé]dica",
            r"prescripci[oó]n",
            r"f[oó]rmula\s+m[eé]dica",
        ],
        "threshold": 2
    },
    {
        "code": "010",
        "abbr": "LDP",
        "name": "Lista de Precios",
        "group": "Administrativo",
        "patterns": [
            r"lista\s+de\s+precios",
            r"tarifario",
            r"valor\s+unitario",
        ],
        "threshold": 2
    },
    {
        "code": "011",
        "abbr": "HAU",
        "name": "Hoja de Atención de Urgencia",
        "group": "Registro de Salud",
        "patterns": [
            r"urgencias",
            r"triage",
            r"clasificaci[oó]n\s+de\s+riesgo",
        ],
        "threshold": 2
    },
    {
        "code": "012",
        "abbr": "HAO",
        "name": "Hoja de Atención Odontológica",
        "group": "Registro de Salud",
        "patterns": [
            r"odontolog[ií]a",
            r"pieza\s+dentaria",
            r"tratamiento\s+dental",
        ],
        "threshold": 2
    },
    {
        "code": "013",
        "abbr": "HAM",
        "name": "Hoja de Administración de Medicamentos",
        "group": "Registro de Salud",
        "patterns": [
            r"administraci[oó]n\s+de\s+medicamentos",
            r"dosis\s+administrada",
            r"medicamento\s+suministrado",
        ],
        "threshold": 2
    },
    {
        "code": "015",
        "abbr": "PDE",
        "name": "Evidencia del Envío del Trámite",
        "group": "Administrativo",
        "patterns": [
            r"radicado",
            r"acuse\s+de\s+recibo",
            r"constancia\s+de\s+env[ií]o",
        ],
        "threshold": 2
    },
    {
        "code": "099",
        "abbr": "OTR",
        "name": "Otros",
        "group": "Sin Clasificar",
        "patterns": [],
        "threshold": 0
    },
]


def rule_based_classification(text: str) -> dict | None:
    """
    Clasifica el texto usando patrones regex.
    Retorna el primer tipo que alcance su threshold.
    OTR nunca se retorna aquí — es responsabilidad del fallback.
    """
    for rule in RULES:

        if rule["abbr"] == "OTR":
            continue

        score = sum(
            1 for pattern in rule["patterns"]
            if re.search(pattern, text, re.IGNORECASE)
        )

        if score >= rule["threshold"]:
            return {
                "code":          rule["code"],
                "abbr":          rule["abbr"],
                "name":          rule["name"],
                "group":         rule["group"],
                "justification": f"Regla local: {score}/{len(rule['patterns'])} patrones coincidentes.",
            }

    return None