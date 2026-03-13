
MESES_PT = {
    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril",
    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto",
    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro",
}

ZONAS_SP = {
    "Centro": [
        "BELA VISTA", "BOM RETIRO", "CAMBUCI", "CONSOLACAO", "LIBERDADE",
        "REPUBLICA", "SANTA CECILIA", "SE",
    ],
    "Zona Norte": [
        "BRASILANDIA", "CACHOEIRINHA", "CASA VERDE", "FREGUESIA DO O",
        "JACANA", "LIMAO", "MANDAQUI", "PIRITUBA", "SANTANA",
        "SAO DOMINGOS", "TREMEMBE", "TUCURUVI", "VILA GUILHERME",
        "VILA MARIA", "VILA MEDEIROS",
    ],
    "Zona Sul": [
        "CAMPO BELO", "CAMPO GRANDE", "CAMPO LIMPO", "CAPAO REDONDO",
        "CIDADE ADEMAR", "CIDADE DUTRA", "CURSINO", "GRAJAU",
        "IPIRANGA", "JABAQUARA", "JARDIM ANGELA", "JARDIM SAO LUIS",
        "MARSILAC", "MOEMA", "PARELHEIROS", "PEDREIRA", "SACOMA",
        "SANTO AMARO", "SAUDE", "SOCORRO", "VILA ANDRADE",
        "VILA MARIANA",
    ],
    "Zona Leste": [
        "ARICANDUVA", "ARTUR ALVIM", "CANGAIBA", "CARRAO",
        "CIDADE LIDER", "CIDADE TIRADENTES", "ERMELINO MATARAZZO",
        "GUAIANASES", "IGUATEMI", "ITAIM PAULISTA", "ITAQUERA",
        "JOSE BONIFACIO", "LAJEADO", "MOOCA", "PARQUE DO CARMO",
        "PENHA", "PONTE RASA", "SAO LUCAS", "SAO MATEUS",
        "SAO MIGUEL", "SAO RAFAEL", "SAPOPEMBA", "TATUAPE",
        "VILA CURUCA", "VILA FORMOSA", "VILA JACUI", "VILA PRUDENTE",
    ],
    "Zona Oeste": [
        "ALTO DE PINHEIROS", "BARRA FUNDA", "BUTANTA", "ITAIM BIBI",
        "JAGUARA", "JAGUARE", "JARDIM PAULISTA", "LAPA", "MORUMBI",
        "PERDIZES", "PINHEIROS", "RAPOSO TAVARES", "RIO PEQUENO",
        "VILA LEOPOLDINA", "VILA SONIA",
    ],
}

DISTRITO_PARA_ZONA = {}
for zona, distritos in ZONAS_SP.items():
    for distrito in distritos:
        DISTRITO_PARA_ZONA[distrito] = zona

PADRAO_CONSTRUTIVO_DESC = {
    "L": "Luxo",
    "S": "Superior",
    "M": "Médio",
    "P": "Popular",
    "MI": "Mínimo",
}

TIPOS_USO = {
    "110": "Residencial horizontal (casa)",
    "120": "Residencial vertical (apartamento)",
    "210": "Comercial horizontal (loja/sala)",
    "220": "Comercial vertical (escritório)",
    "310": "Industrial",
    "410": "Terreno",
    "510": "Garagem",
}
