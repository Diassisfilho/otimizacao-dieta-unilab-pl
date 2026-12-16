# -*- coding: utf-8 -*-
"""
Base de dados determinística (TACO/TBCA + Preços de referência em Redenção-CE).
Todos os coeficientes nutricionais e preços estão na BASE CRUA (por 100 g).
"""

ALIMENTOS = [
    # Carboidratos
    {"id": "arroz_bco",   "nome": "Arroz branco cru",         "cat": "carb",  "preco": 0.60, "kcal": 358, "prot": 7.2,  "carb": 78.8, "gord": 0.3,  "sat": 0.1,  "fibra": 1.6,  "sodio": 1,   "agua": 13,  "fc": 2.50, "t_cafe": 25.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "arroz_parb",  "nome": "Arroz parboilizado cru",   "cat": "carb",  "preco": 0.64, "kcal": 340, "prot": 7.8,  "carb": 77.0, "gord": 0.4,  "sat": 0.1,  "fibra": 1.8,  "sodio": 2,   "agua": 13,  "fc": 2.50, "t_cafe": 25.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "feijao_mul",  "nome": "Feijão mulatinho cru",     "cat": "carb",  "preco": 0.88, "kcal": 329, "prot": 20.0, "carb": 61.2, "gord": 1.3,  "sat": 0.2,  "fibra": 18.4, "sodio": 2,   "agua": 14,  "fc": 2.40, "t_cafe": 45.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "macarrao",    "nome": "Macarrão sêmola cru",      "cat": "carb",  "preco": 0.80, "kcal": 371, "prot": 10.3, "carb": 77.9, "gord": 1.2,  "sat": 0.2,  "fibra": 2.9,  "sodio": 7,   "agua": 10,  "fc": 2.20, "t_cafe": 18.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "batata_doce", "nome": "Batata-doce crua",         "cat": "carb",  "preco": 0.48, "kcal": 118, "prot": 1.3,  "carb": 28.2, "gord": 0.1,  "sat": 0.0,  "fibra": 2.6,  "sodio": 9,   "agua": 70,  "fc": 0.90, "t_cafe": 18.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "macaxeira",   "nome": "Macaxeira crua",           "cat": "carb",  "preco": 0.50, "kcal": 151, "prot": 1.1,  "carb": 36.2, "gord": 0.3,  "sat": 0.1,  "fibra": 1.9,  "sodio": 2,   "agua": 62,  "fc": 0.90, "t_cafe": 20.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "cuscuz",      "nome": "Flocão de milho (cuscuz)", "cat": "carb",  "preco": 0.46, "kcal": 360, "prot": 7.3,  "carb": 79.0, "gord": 1.5,  "sat": 0.2,  "fibra": 4.8,  "sodio": 5,   "agua": 11,  "fc": 2.00, "t_cafe": 3.0,  "lote": 0, "meals": {"cafe", "lanche", "jantar"}},
    {"id": "aveia",       "nome": "Aveia em flocos",          "cat": "carb",  "preco": 1.40, "kcal": 394, "prot": 13.9, "carb": 66.6, "gord": 8.5,  "sat": 1.5,  "fibra": 9.1,  "sodio": 5,   "agua": 9,   "fc": 1.00, "t_cafe": 1.0,  "lote": 0, "meals": {"cafe", "lanche"}},

    # Proteínas (excluídos fígado, sardinha e soja)
    {"id": "peito_frango","nome": "Peito de frango s/ pele",  "cat": "prot",  "preco": 2.35, "kcal": 119, "prot": 21.5, "carb": 0.0,  "gord": 3.0,  "sat": 0.9,  "fibra": 0.0,  "sodio": 56,  "agua": 75,  "fc": 0.75, "t_cafe": 20.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "sobrecoxa",   "nome": "Sobrecoxa s/ pele crua",   "cat": "prot",  "preco": 1.85, "kcal": 162, "prot": 17.6, "carb": 0.0,  "gord": 9.6,  "sat": 2.7,  "fibra": 0.0,  "sodio": 82,  "agua": 71,  "fc": 0.75, "t_cafe": 22.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "patinho",     "nome": "Patinho moído cru",        "cat": "prot",  "preco": 3.95, "kcal": 133, "prot": 21.7, "carb": 0.0,  "gord": 4.5,  "sat": 1.7,  "fibra": 0.0,  "sodio": 52,  "agua": 73,  "fc": 0.72, "t_cafe": 18.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "ovo",         "nome": "Ovo inteiro (100g=2 un)",  "cat": "prot",  "preco": 1.60, "kcal": 143, "prot": 13.0, "carb": 1.6,  "gord": 8.9,  "sat": 2.6,  "fibra": 0.0,  "sodio": 140, "agua": 76,  "fc": 1.00, "t_cafe": 3.5,  "lote": 0, "meals": {"cafe", "lanche", "jantar"}},

    # Gorduras, Frutas e Vegetais
    {"id": "oleo",        "nome": "Óleo de soja",             "cat": "gord",  "preco": 0.95, "kcal": 884, "prot": 0.0,  "carb": 0.0,  "gord": 100.0,"sat": 15.2, "fibra": 0.0,  "sodio": 0,   "agua": 0,   "fc": 1.00, "t_cafe": 1.0,  "lote": 0, "meals": {"almoco", "jantar"}},
    {"id": "banana",      "nome": "Banana prata crua",        "cat": "fruta", "preco": 0.58, "kcal": 98,  "prot": 1.3,  "carb": 26.0, "gord": 0.1,  "sat": 0.0,  "fibra": 2.0,  "sodio": 0,   "agua": 72,  "fc": 1.00, "t_cafe": 0.5,  "lote": 0, "meals": {"cafe", "lanche"}},
    {"id": "mamao",       "nome": "Mamão formosa cru",        "cat": "fruta", "preco": 0.48, "kcal": 45,  "prot": 0.8,  "carb": 11.6, "gord": 0.1,  "sat": 0.0,  "fibra": 1.8,  "sodio": 3,   "agua": 87,  "fc": 1.00, "t_cafe": 1.0,  "lote": 0, "meals": {"cafe", "lanche"}},
    {"id": "goiaba",      "nome": "Goiaba vermelha crua",     "cat": "fruta", "preco": 0.68, "kcal": 54,  "prot": 1.1,  "carb": 13.0, "gord": 0.4,  "sat": 0.1,  "fibra": 6.3,  "sodio": 0,   "agua": 85,  "fc": 1.00, "t_cafe": 0.5,  "lote": 0, "meals": {"cafe", "lanche"}},
    {"id": "acerola",     "nome": "Acerola crua",             "cat": "fruta", "preco": 0.85, "kcal": 33,  "prot": 0.9,  "carb": 8.0,  "gord": 0.2,  "sat": 0.0,  "fibra": 1.5,  "sodio": 0,   "agua": 91,  "fc": 1.00, "t_cafe": 2.0,  "lote": 0, "meals": {"cafe", "lanche"}},
    {"id": "cenoura",     "nome": "Cenoura crua",             "cat": "veg",   "preco": 0.52, "kcal": 34,  "prot": 1.3,  "carb": 7.7,  "gord": 0.2,  "sat": 0.0,  "fibra": 3.2,  "sodio": 3,   "agua": 90,  "fc": 0.90, "t_cafe": 10.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "beterraba",   "nome": "Beterraba crua",           "cat": "veg",   "preco": 0.55, "kcal": 49,  "prot": 1.9,  "carb": 11.1, "gord": 0.1,  "sat": 0.0,  "fibra": 3.4,  "sodio": 10,  "agua": 86,  "fc": 0.90, "t_cafe": 10.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "tomate",      "nome": "Tomate cru",               "cat": "veg",   "preco": 0.68, "kcal": 15,  "prot": 1.1,  "carb": 3.1,  "gord": 0.2,  "sat": 0.0,  "fibra": 1.2,  "sodio": 4,   "agua": 95,  "fc": 1.00, "t_cafe": 3.0,  "lote": 0, "meals": {"almoco", "jantar"}},
    {"id": "abobora",     "nome": "Abóbora cabotiá crua",     "cat": "veg",   "preco": 0.45, "kcal": 39,  "prot": 1.7,  "carb": 8.4,  "gord": 0.5,  "sat": 0.1,  "fibra": 2.2,  "sodio": 1,   "agua": 89,  "fc": 0.85, "t_cafe": 15.0, "lote": 1, "meals": {"almoco", "jantar"}},
    {"id": "alface",      "nome": "Alface lisa crua",         "cat": "veg",   "preco": 0.95, "kcal": 14,  "prot": 1.7,  "carb": 2.4,  "gord": 0.1,  "sat": 0.0,  "fibra": 2.3,  "sodio": 4,   "agua": 95,  "fc": 1.00, "t_cafe": 2.0,  "lote": 0, "meals": {"almoco", "jantar"}},
]

DIAS_NOMES = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
DIAS_TREINO = {0, 1, 2, 4, 5}
DIAS_DESCANSO = {3, 6}
REFEICOES = ["cafe", "almoco", "lanche", "jantar"]

# Parâmetros da refeição de emergência (Cantina / RU UNILAB)
EMERGENCIA_PARAMS = {
    "preco": 13.50,
    "kcal": 750.0,
    "prot": 48.0,
    "carb": 85.0,
    "gord": 22.0,
    "fibra": 8.0,
    "sodio": 750.0,
    "sat": 4.5,
    "agua": 300.0,
    "veg_equiv": 1.2,  # equivalente a 120 g de vegetais
}

CUSTO_AGUA_L = 0.05
CUSTO_CREATINA_DOSE = 0.50
CUSTO_CAFEINA_DOSE = 0.35