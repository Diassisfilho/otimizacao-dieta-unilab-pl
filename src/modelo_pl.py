# -*- coding: utf-8 -*-
"""
Formulação e resolução do Modelo de Programação Linear Contínua (PL) em PuLP.
Inclui impressão detalhada de variáveis, custos reduzidos, folgas/excessos,
preços-sombra (duais), verificação da Dualidade Forte e extração da matriz A.
"""

import os
import numpy as np
import pandas as pd
import pulp

from src.dados import (
    ALIMENTOS,
    DIAS_NOMES,
    DIAS_TREINO,
    REFEICOES,
    EMERGENCIA_PARAMS,
    CUSTO_AGUA_L,
    CUSTO_CREATINA_DOSE,
    CUSTO_CAFEINA_DOSE,
)


def construir_e_resolver_pl(
    price_mult=None,
    tempo_escasso=False,
    budget=None,
    req_creatina=False,
    prot_min_val=135.0,
    gel_cap=33.0,
    solver_msg=False,
    exportar_lp_path=None,
):
    """Constrói e resolve o modelo PL contínuo via Método Simplex (CBC)."""
    prob = pulp.LpProblem("Dieta_Semanal_UNILAB_PL", pulp.LpMinimize)

    J = range(len(ALIMENTOS))
    D = range(7)
    idx = {a["id"]: i for i, a in enumerate(ALIMENTOS)}
    precos = [
        a["preco"] * (price_mult.get(a["id"], 1.0) if price_mult else 1.0)
        for a in ALIMENTOS
    ]
    J_lote = [j for j in J if ALIMENTOS[j]["lote"] == 1]

    # 1. Variáveis de decisão contínuas (x >= 0)
    x = {}
    for d in D:
        for j in J:
            for r in REFEICOES:
                if r in ALIMENTOS[j]["meals"]:
                    ub = 1.0 if ALIMENTOS[j]["id"] == "aveia" else None
                    x[j, d, r] = pulp.LpVariable(
                        f"x_{ALIMENTOS[j]['id']}_d{d}_{r}",
                        lowBound=0,
                        upBound=ub,
                        cat=pulp.LpContinuous,
                    )

    agua_d = {d: pulp.LpVariable(f"agua_d{d}", lowBound=0, upBound=10) for d in D}
    creatina = {d: pulp.LpVariable(f"crea_d{d}", lowBound=0, upBound=1) for d in D}
    cafeina = {d: pulp.LpVariable(f"caf_d{d}", lowBound=0, upBound=1) for d in D}
    emerg = {d: pulp.LpVariable(f"emerg_d{d}", lowBound=0, upBound=2) for d in D}

    if req_creatina:
        for d in D:
            prob += (creatina[d] == 1, f"req_creatina_d{d}")

    p_dom = {j: pulp.LpVariable(f"pdom_{ALIMENTOS[j]['id']}", lowBound=0) for j in J_lote}
    p_qua = {j: pulp.LpVariable(f"pqua_{ALIMENTOS[j]['id']}", lowBound=0) for j in J_lote}
    f_dom = {j: pulp.LpVariable(f"fdom_{ALIMENTOS[j]['id']}", lowBound=0) for j in J_lote}
    w_sob = {j: pulp.LpVariable(f"wsob_{ALIMENTOS[j]['id']}", lowBound=0) for j in J_lote}

    # 2. Restrições diárias
    for d in D:
        treino = d in DIAS_TREINO
        kmin, kmax = (2750.0, 3000.0) if treino else (2250.0, 2500.0)
        cmin, cmax = (360.0, 450.0) if treino else (250.0, 320.0)
        gmin, gmax = (55.0, 75.0) if treino else (60.0, 80.0)

        tot_kcal = pulp.lpSum(
            ALIMENTOS[j]["kcal"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["kcal"] * emerg[d]

        tot_prot = pulp.lpSum(
            ALIMENTOS[j]["prot"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["prot"] * emerg[d]

        tot_carb = pulp.lpSum(
            ALIMENTOS[j]["carb"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["carb"] * emerg[d]

        tot_gord = pulp.lpSum(
            ALIMENTOS[j]["gord"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["gord"] * emerg[d]

        tot_fibra = pulp.lpSum(
            ALIMENTOS[j]["fibra"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["fibra"] * emerg[d]

        tot_sodio = pulp.lpSum(
            ALIMENTOS[j]["sodio"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["sodio"] * emerg[d]

        tot_sat = pulp.lpSum(
            ALIMENTOS[j]["sat"] * x[j, d, r]
            for j in J for r in REFEICOES if (j, d, r) in x
        ) + EMERGENCIA_PARAMS["sat"] * emerg[d]

        tot_agua = (
            pulp.lpSum(
                ALIMENTOS[j]["agua"] * x[j, d, r]
                for j in J for r in REFEICOES if (j, d, r) in x
            )
            + EMERGENCIA_PARAMS["agua"] * emerg[d]
            + 1000.0 * agua_d[d]
        )

        prob += (tot_kcal >= kmin, f"kcal_min_d{d}")
        prob += (tot_kcal <= kmax, f"kcal_max_d{d}")
        prob += (tot_prot >= prot_min_val, f"prot_min_d{d}")
        prob += (tot_prot <= 165.0, f"prot_max_d{d}")
        prob += (tot_carb >= cmin, f"carb_min_d{d}")
        prob += (tot_carb <= cmax, f"carb_max_d{d}")
        prob += (tot_gord >= gmin, f"gord_min_d{d}")
        prob += (tot_gord <= gmax, f"gord_max_d{d}")
        prob += (tot_fibra >= 28.0, f"fibra_min_d{d}")
        prob += (tot_sodio <= 2300.0, f"sodio_max_d{d}")
        prob += (tot_sat <= 22.0, f"sat_max_d{d}")
        prob += (tot_agua >= 3000.0, f"agua_min_d{d}")

        # Teto de ovos (<= 2 ovos = 100g/dia) e mínimos por refeição
        prob += (
            pulp.lpSum(x[idx["ovo"], d, r] for r in REFEICOES if (idx["ovo"], d, r) in x) <= 1.0,
            f"ovo_max_d{d}",
        )
        prob += (
            pulp.lpSum(ALIMENTOS[j]["prot"] * x[j, d, "almoco"] for j in J if (j, d, "almoco") in x)
            + EMERGENCIA_PARAMS["prot"] * emerg[d] >= 35.0,
            f"prot_alm_d{d}",
        )
        prob += (
            pulp.lpSum(
                ALIMENTOS[j]["prot"] * x[j, d, "almoco"]
                for j in J if ALIMENTOS[j]["cat"] == "prot" and (j, d, "almoco") in x
            ) + 25.0 * emerg[d] >= 20.0,
            f"prot_anim_alm_d{d}",
        )

        # Capacidade dos potes individuais e praticidade matinal
        prob += (
            pulp.lpSum(ALIMENTOS[j]["fc"] * x[j, d, "almoco"] for j in J if (j, d, "almoco") in x) <= 15.0,
            f"pote_alm_d{d}",
        )
        prob += (
            pulp.lpSum(ALIMENTOS[j]["fc"] * x[j, d, "jantar"] for j in J if (j, d, "jantar") in x) <= 18.0,
            f"pote_jan_d{d}",
        )
        prob += (
            pulp.lpSum(ALIMENTOS[j]["t_cafe"] * x[j, d, "cafe"] for j in J if (j, d, "cafe") in x) <= 10.0,
            f"t_cafe_d{d}",
        )
        prob += (
            pulp.lpSum(ALIMENTOS[j]["kcal"] * x[j, d, "cafe"] for j in J if (j, d, "cafe") in x) >= 350.0,
            f"kcal_cafe_d{d}",
        )
        prob += (
            pulp.lpSum(ALIMENTOS[j]["kcal"] * x[j, d, "lanche"] for j in J if (j, d, "lanche") in x) >= 200.0,
            f"kcal_lanche_d{d}",
        )

        # Proporções culinárias
        arroz_coz = pulp.lpSum(
            ALIMENTOS[j]["fc"] * x[j, d, r]
            for j in [idx["arroz_bco"], idx["arroz_parb"]]
            for r in REFEICOES if (j, d, r) in x
        )
        feijao_coz = pulp.lpSum(
            ALIMENTOS[idx["feijao_mul"]]["fc"] * x[idx["feijao_mul"], d, r]
            for r in REFEICOES if (idx["feijao_mul"], d, r) in x
        )
        prob += (feijao_coz >= 0.40 * arroz_coz, f"feijao_min_d{d}")
        prob += (feijao_coz <= 1.00 * arroz_coz, f"feijao_max_d{d}")

        carnes_d = pulp.lpSum(
            x[j, d, r]
            for j in J if ALIMENTOS[j]["cat"] == "prot"
            for r in REFEICOES if (j, d, r) in x
        )
        oleo_d = pulp.lpSum(
            x[idx["oleo"], d, r] for r in REFEICOES if (idx["oleo"], d, r) in x
        )
        prob += (oleo_d >= 0.01 * carnes_d, f"oleo_min_d{d}")
        prob += (oleo_d <= 0.03 * carnes_d, f"oleo_max_d{d}")

        # Pisos de frutas e vegetais
        prob += (
            pulp.lpSum(
                x[j, d, r]
                for j in J if ALIMENTOS[j]["cat"] == "fruta"
                for r in REFEICOES if (j, d, r) in x
            ) >= 1.5,
            f"fruta_min_d{d}",
        )
        prob += (
            pulp.lpSum(
                x[j, d, r]
                for j in J if ALIMENTOS[j]["cat"] == "veg"
                for r in REFEICOES if (j, d, r) in x
            ) + EMERGENCIA_PARAMS["veg_equiv"] * emerg[d] >= 1.5,
            f"veg_min_d{d}",
        )

    # 3. Balanço de lote por janelas de validade e limite da geladeira
    for j in J_lote:
        c1 = pulp.lpSum(x[j, d, r] for d in [0, 1, 2] for r in REFEICOES if (j, d, r) in x)
        c2 = pulp.lpSum(x[j, d, r] for d in [3, 4, 5] for r in REFEICOES if (j, d, r) in x)
        cd = pulp.lpSum(x[j, 6, r] for r in REFEICOES if (j, 6, r) in x)
        prob += (p_dom[j] >= c1, f"bal_dom_{ALIMENTOS[j]['id']}")
        prob += (p_qua[j] >= c2, f"bal_qua_{ALIMENTOS[j]['id']}")
        prob += (f_dom[j] >= cd, f"bal_fdom_{ALIMENTOS[j]['id']}")
        prob += (
            w_sob[j] == (p_dom[j] - c1) + (p_qua[j] - c2) + (f_dom[j] - cd),
            f"sobra_{ALIMENTOS[j]['id']}",
        )

    prob += (
        pulp.lpSum(ALIMENTOS[j]["fc"] * p_dom[j] for j in J_lote) <= gel_cap,
        "geladeira_dom",
    )
    prob += (
        pulp.lpSum(ALIMENTOS[j]["fc"] * p_qua[j] for j in J_lote) <= gel_cap,
        "geladeira_qua",
    )

    if tempo_escasso:
        for j in J_lote:
            prob += (p_qua[j] == 0, f"sem_lote_qua_{ALIMENTOS[j]['id']}")

    # 4. Função objetivo linear
    custo_total = (
        pulp.lpSum(
            precos[j] * x[j, d, r]
            for j in J for d in D for r in REFEICOES if (j, d, r) in x
        )
        + pulp.lpSum(precos[j] * w_sob[j] for j in J_lote)
        + pulp.lpSum(
            CUSTO_AGUA_L * agua_d[d]
            + CUSTO_CREATINA_DOSE * creatina[d]
            + CUSTO_CAFEINA_DOSE * cafeina[d]
            + EMERGENCIA_PARAMS["preco"] * emerg[d]
            for d in D
        )
    )

    if budget is not None:
        prob += (custo_total <= budget, "orcamento_semanal")

    prob += custo_total

    if exportar_lp_path:
        os.makedirs(os.path.dirname(exportar_lp_path), exist_ok=True)
        prob.writeLP(exportar_lp_path)

    if solver_msg:
        print("\n" + "=" * 80)
        print(">>> STDOUT BRUTO DO SOLVER (CBC / SIMPLEX) <<<")
        print("=" * 80)

    solver = pulp.PULP_CBC_CMD(msg=solver_msg)
    prob.solve(solver)

    status = pulp.LpStatus[prob.status]
    if status != "Optimal":
        return {"status": status, "obj": None, "prob": prob}

    # Coleta completa dos resultados
    consumo_sem = {
        ALIMENTOS[j]["id"]: sum(
            (x[j, d, r].varValue or 0.0)
            for d in D for r in REFEICOES if (j, d, r) in x
        )
        for j in J
    }

    return {
        "status": status,
        "obj": pulp.value(prob.objective),
        "prob": prob,
        "x": x,
        "agua_d": agua_d,
        "creatina": creatina,
        "cafeina": cafeina,
        "emerg": emerg,
        "p_dom": p_dom,
        "p_qua": p_qua,
        "f_dom": f_dom,
        "w_sob": w_sob,
        "consumo_sem": consumo_sem,
        "gel_dom_g": sum(ALIMENTOS[j]["fc"] * (p_dom[j].varValue or 0.0) * 100 for j in J_lote),
        "gel_qua_g": sum(ALIMENTOS[j]["fc"] * (p_qua[j].varValue or 0.0) * 100 for j in J_lote),
        "emerg_tot": sum((emerg[d].varValue or 0.0) for d in D),
    }


def extrair_matriz_A(prob):
    """Extrai a matriz tecnológica A (m x n) para inspeção de esparsidade."""
    variaveis = prob.variables()
    var_idx = {v.name: idx for idx, v in enumerate(variaveis)}
    restricoes = list(prob.constraints.items())

    A = np.zeros((len(restricoes), len(variaveis)), dtype=float)
    for i, (_, c) in enumerate(restricoes):
        for var, coef in c.items():
            A[i, var_idx[var.name]] = coef

    nnz = int(np.count_nonzero(A))
    densidade = 100.0 * nnz / A.size
    return A, variaveis, restricoes, nnz, densidade


def gerar_dataframes_brutos(res):
    """Constrói DataFrames brutos com TODAS as variáveis e TODAS as restrições."""
    prob = res["prob"]

    # 1. Todas as variáveis (Primal + Custo Reduzido)
    rows_vars = []
    for v in prob.variables():
        val = v.varValue or 0.0
        dj = v.dj or 0.0
        status_base = "BASICA" if val > 1e-7 else ("NAO-BASICA (dj=0)" if abs(dj) < 1e-6 else "NAO-BASICA")
        rows_vars.append({
            "variavel": v.name,
            "valor_otimo": round(val, 6),
            "custo_objetivo_c": v.upBound if False else None,
            "custo_reduzido_dj": round(dj, 6),
            "lb": v.lowBound,
            "ub": v.upBound,
            "status_simplex": status_base,
        })
    # Preencher coeficiente da função objetivo
    obj_dict = {v.name: coef for v, coef in prob.objective.items()}
    for row in rows_vars:
        row["custo_objetivo_c"] = round(obj_dict.get(row["variavel"], 0.0), 4)
    df_vars = pd.DataFrame(rows_vars)

    # 2. Todas as restrições (LHS, RHS, Folga/Excesso real, Preço-Sombra pi)
    sense_map = {-1: "<=", 0: "==", 1: ">="}
    rows_cons = []
    for cname, c in prob.constraints.items():
        rhs = -c.constant
        lhs = sum((var.varValue or 0.0) * coef for var, coef in c.items())
        sense = sense_map[c.sense]
        if c.sense == -1:
            folga = rhs - lhs
        elif c.sense == 1:
            folga = lhs - rhs
        else:
            folga = abs(lhs - rhs)
        pi = c.pi or 0.0
        ativa = abs(folga) < 1e-5
        rows_cons.append({
            "restricao": cname,
            "tipo": sense,
            "lhs_realizado": round(lhs, 4),
            "rhs_b": round(rhs, 4),
            "folga_ou_excesso": round(folga, 4),
            "preco_sombra_pi": round(pi, 6),
            "ativa_binding": "SIM" if ativa else "NAO",
        })
    df_cons = pd.DataFrame(rows_cons)

    # 3. Resumo nutricional diário
    rows_dias = []
    for d in range(7):
        e_val = res["emerg"][d].varValue or 0.0
        ag_l = res["agua_d"][d].varValue or 0.0
        tot = {k: 0.0 for k in ["kcal", "prot", "carb", "gord", "fibra", "sodio", "sat", "agua"]}
        for j, a in enumerate(ALIMENTOS):
            for r in REFEICOES:
                if (j, d, r) in res["x"]:
                    v = res["x"][j, d, r].varValue or 0.0
                    for k in tot:
                        tot[k] += a[k] * v
        for k in tot:
            tot[k] += EMERGENCIA_PARAMS[k] * e_val
        tot["agua"] += 1000.0 * ag_l
        rows_dias.append({
            "dia": DIAS_NOMES[d],
            "regime": "Treino" if d in DIAS_TREINO else "Descanso",
            "kcal": round(tot["kcal"], 1),
            "prot_g": round(tot["prot"], 1),
            "carb_g": round(tot["carb"], 1),
            "gord_g": round(tot["gord"], 1),
            "fibra_g": round(tot["fibra"], 1),
            "sodio_mg": round(tot["sodio"], 1),
            "sat_g": round(tot["sat"], 1),
            "agua_total_ml": round(tot["agua"], 0),
            "agua_livre_L": round(ag_l, 2),
        })
    df_dias = pd.DataFrame(rows_dias)
    return df_vars, df_cons, df_dias