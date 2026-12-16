# -*- coding: utf-8 -*-
"""
Executa análises de pós-otimização, cenários paramétricos e gera as 5 figuras PNG
em alta resolução para inclusão direta nos slides LaTeX Beamer.
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from src.dados import ALIMENTOS
from src.modelo_pl import construir_e_resolver_pl, extrair_matriz_A


def rodar_cenarios_parametricos():
    """Executa os 7 cenários paramétricos do Modelo PL."""
    cenarios = [
        ("C1: Semana Normal", dict()),
        ("C2: Provas/AF (sem lote Qua)", dict(tempo_escasso=True)),
        ("C3: Alta +20% Frango/Ovo", dict(price_mult={"peito_frango": 1.20, "sobrecoxa": 1.20, "ovo": 1.20})),
        ("C4: Com Creatina Diária", dict(req_creatina=True)),
        ("C5: Proteína >= 150 g/dia", dict(prot_min_val=150.0)),
        ("C6: Teto Orçamento R$ 85,00", dict(budget=85.0)),
        ("C7: Geladeira 4,5 L", dict(gel_cap=45.0)),
    ]

    rows = []
    for nome, kw in cenarios:
        r = construir_e_resolver_pl(**kw)
        rows.append({
            "cenario": nome,
            "status": r["status"],
            "custo_sem_R$": round(r["obj"], 2) if r["obj"] is not None else np.nan,
            "gel_dom_g": round(r.get("gel_dom_g", np.nan), 1) if r["obj"] is not None else np.nan,
            "gel_qua_g": round(r.get("gel_qua_g", np.nan), 1) if r["obj"] is not None else np.nan,
            "emergencias": round(r.get("emerg_tot", np.nan), 2) if r["obj"] is not None else np.nan,
        })
    return pd.DataFrame(rows)


def gerar_todas_figuras(res_base, df_vars, df_cons, df_dias, df_cen, pasta_fig="figures"):
    """Exporta as 5 figuras PNG para os slides Beamer."""
    os.makedirs(pasta_fig, exist_ok=True)
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#444444", "axes.linewidth": 0.8})

    # --------------------------------------------------------------------------
    # FIGURA 1: Spy plot da Matriz Tecnológica Esparsa A (232 x 398)
    # --------------------------------------------------------------------------
    A, _, _, nnz, dens = extrair_matriz_A(res_base["prob"])
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    ax.spy(A, markersize=1.4, color="#0B4F6C", aspect="auto")
    ax.set_title(
        f"Estrutura Esparsa da Matriz Tecnológica A ({A.shape[0]} x {A.shape[1]} | "
        f"NNZ = {nnz} | Densidade = {dens:.2f}%)",
        fontweight="bold",
    )
    ax.set_xlabel("Colunas — Variáveis de Decisão (7 Blocos Diários + Lotes/Sobras)")
    ax.set_ylabel("Linhas — Restrições Lineares (Blocos Diários + Geladeira)")
    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fig, "fig1_matriz_esparsa.png"), dpi=200)
    plt.close()

    # --------------------------------------------------------------------------
    # FIGURA 2: Perfil Nutricional Diário (Ciclagem Treino vs. Descanso)
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    dias_abrev = [d[:3] for d in df_dias["dia"]]
    cores = ["#1F77B4" if reg == "Treino" else "#FF7F0E" for reg in df_dias["regime"]]

    axes[0].bar(dias_abrev, df_dias["kcal"], color=cores, alpha=0.9)
    axes[0].axhline(3000, color="#333333", linestyle="--", linewidth=1, label="Teto Treino (3000)")
    axes[0].axhline(2750, color="#1F77B4", linestyle=":", linewidth=1, label="Piso Treino (2750)")
    axes[0].axhline(2250, color="#FF7F0E", linestyle=":", linewidth=1, label="Piso Descanso (2250)")
    axes[0].set_title("Energia Diária Realizada (kcal)", fontweight="bold")
    axes[0].set_ylabel("kcal / dia")
    axes[0].set_ylim(0, 3400)
    axes[0].legend(fontsize=8, loc="lower right")

    x_pos = np.arange(len(dias_abrev))
    w = 0.27
    axes[1].bar(x_pos - w, df_dias["prot_g"], width=w, label="Proteína (g)", color="#2CA02C")
    axes[1].bar(x_pos,     df_dias["carb_g"], width=w, label="Carboidrato (g)", color="#1F77B4")
    axes[1].bar(x_pos + w, df_dias["gord_g"], width=w, label="Gordura (g)", color="#D62728")
    axes[1].set_xticks(x_pos)
    axes[1].set_xticklabels(dias_abrev)
    axes[1].set_title("Macronutrientes Diários (Treino vs. Descanso)", fontweight="bold")
    axes[1].set_ylabel("Gramas / dia")
    axes[1].legend(fontsize=8)

    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fig, "fig2_cardapio_macros.png"), dpi=200)
    plt.close()

    # --------------------------------------------------------------------------
    # FIGURA 3: Preços-Sombra (Dia 0 + Geladeira) e Custos Reduzidos (Não-Básicas)
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.4))

    duais_sel = [
        ("Proteína mín. (R$/g/dia)", df_cons.loc[df_cons["restricao"] == "prot_min_d0", "preco_sombra_pi"].values[0]),
        ("Gordura mín. (R$/g/dia)",  df_cons.loc[df_cons["restricao"] == "gord_min_d0", "preco_sombra_pi"].values[0]),
        ("Carb. máx. (R$/g/dia)",    df_cons.loc[df_cons["restricao"] == "carb_max_d0", "preco_sombra_pi"].values[0]),
        ("Geladeira Dom (R$/100g)",  df_cons.loc[df_cons["restricao"] == "geladeira_dom", "preco_sombra_pi"].values[0]),
        ("Geladeira Qua (R$/100g)",  df_cons.loc[df_cons["restricao"] == "geladeira_qua", "preco_sombra_pi"].values[0]),
        ("Feijão/Arroz máx.",        df_cons.loc[df_cons["restricao"] == "feijao_max_d0", "preco_sombra_pi"].values[0]),
        ("Fruta mín. (R$/100g)",     df_cons.loc[df_cons["restricao"] == "fruta_min_d0", "preco_sombra_pi"].values[0]),
        ("Vegetal mín. (R$/100g)",   df_cons.loc[df_cons["restricao"] == "veg_min_d0", "preco_sombra_pi"].values[0]),
    ]
    labels_d = [t[0] for t in duais_sel]
    vals_d = [t[1] for t in duais_sel]
    cores_d = ["#2CA02C" if v >= 0 else "#D62728" for v in vals_d]
    axes[0].barh(labels_d, vals_d, color=cores_d, alpha=0.88)
    axes[0].axvline(0, color="#222222", linewidth=0.9)
    axes[0].set_title("Preços-Sombra das Restrições Ativas (λ*)", fontweight="bold")
    axes[0].set_xlabel("Impacto Marginal em Z* (R$/semana)")

    # Custos reduzidos por kg das não-básicas selecionadas
    rc_rows = []
    for a in ALIMENTOS:
        if res_base["consumo_sem"][a["id"]] < 1e-5:
            sub = df_vars[df_vars["variavel"].str.startswith(f"x_{a['id']}_d")]
            min_dj = sub["custo_reduzido_dj"].min()
            rc_rows.append((a["nome"].replace(" crua", "").replace(" cru", ""), min_dj * 10.0))
    rc_rows.sort(key=lambda x: x[1])
    rc_top = rc_rows[:10]
    axes[1].barh([r[0] for r in rc_top], [r[1] for r in rc_top], color="#6C5B7B", alpha=0.88)
    axes[1].set_title("Custos Reduzidos — Alimentos Não-Básicos (Top 10)", fontweight="bold")
    axes[1].set_xlabel("Redução de Preço Necessária p/ Entrar (R$/kg)")

    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fig, "fig3_duais_e_custos_reduzidos.png"), dpi=200)
    plt.close()

    # --------------------------------------------------------------------------
    # FIGURA 4: Curvas de Análise de Sensibilidade (Sobrecoxa, Proteína, Geladeira)
    # --------------------------------------------------------------------------
    fig, axes = plt.subplots(1, 3, figsize=(12.2, 3.8))

    # (a) Preço da Sobrecoxa
    mults = [0.75, 0.85, 0.95, 1.00, 1.05, 1.08, 1.15, 1.25]
    p_kgs = [18.50 * m for m in mults]
    z_sc, kg_sc, kg_pf, kg_ov = [], [], [], []
    for m in mults:
        r = construir_e_resolver_pl(price_mult={"sobrecoxa": m})
        z_sc.append(r["obj"])
        kg_sc.append(r["consumo_sem"]["sobrecoxa"] / 10.0)
        kg_pf.append(r["consumo_sem"]["peito_frango"] / 10.0)
        kg_ov.append(r["consumo_sem"]["ovo"] / 10.0)
    axes[0].plot(p_kgs, kg_sc, marker="o", label="Sobrecoxa (kg)", color="#1F77B4")
    axes[0].plot(p_kgs, kg_pf, marker="s", label="Peito Frango (kg)", color="#2CA02C")
    axes[0].plot(p_kgs, kg_ov, marker="^", label="Ovo (kg)", color="#FF7F0E")
    axes[0].axvline(18.50, color="gray", linestyle="--", linewidth=0.9, label="Atual R$ 18,50")
    axes[0].set_title("Sensibilidade ao Preço da Sobrecoxa", fontweight="bold", fontsize=9.5)
    axes[0].set_xlabel("Preço da Sobrecoxa (R$/kg)")
    axes[0].set_ylabel("Consumo Semanal (kg)")
    axes[0].legend(fontsize=7.5)
    axes[0].grid(alpha=0.25)

    # (b) Meta mínima de proteína
    prots = [115, 125, 135, 145, 155, 165]
    z_pr = [construir_e_resolver_pl(prot_min_val=p)["obj"] for p in prots]
    axes[1].plot(prots, z_pr, marker="o", color="#D62728", linewidth=2)
    axes[1].axvline(135, color="gray", linestyle="--", linewidth=0.9)
    axes[1].set_title("Sensibilidade ao Piso Proteico", fontweight="bold", fontsize=9.5)
    axes[1].set_xlabel("Proteína Mínima Diária (g/dia)")
    axes[1].set_ylabel("Custo Ótimo Z* (R$/sem)")
    axes[1].grid(alpha=0.25)

    # (c) Capacidade da geladeira
    caps = [25.0, 28.0, 30.0, 33.0, 36.0, 38.1, 40.0, 45.0]
    z_gel = [construir_e_resolver_pl(gel_cap=c)["obj"] for c in caps]
    axes[2].plot([c / 10.0 for c in caps], z_gel, marker="o", color="#0B4F6C", linewidth=2)
    axes[2].axvline(3.3, color="gray", linestyle="--", linewidth=0.9, label="Atual (3,3 L)")
    axes[2].axvline(3.81, color="#2CA02C", linestyle=":", linewidth=1.3, label="Saturação (3,81 L)")
    axes[2].set_title("Sensibilidade à Geladeira (b_gel)", fontweight="bold", fontsize=9.5)
    axes[2].set_xlabel("Capacidade da Geladeira (Litros)")
    axes[2].set_ylabel("Custo Ótimo Z* (R$/sem)")
    axes[2].legend(fontsize=7.5)
    axes[2].grid(alpha=0.25)

    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fig, "fig4_sensibilidade_curvas.png"), dpi=200)
    plt.close()

    # --------------------------------------------------------------------------
    # FIGURA 5: Cenários Paramétricos (PL)
    # --------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(9.5, 4.2))
    df_v = df_cen.dropna(subset=["custo_sem_R$"]).copy()
    cores_c = ["#0B4F6C" if "C1" in c else ("#D62728" if "C2" in c else "#2E86AB") for c in df_v["cenario"]]
    bars = ax.barh(df_v["cenario"], df_v["custo_sem_R$"], color=cores_c, alpha=0.9)
    ax.axvline(85.0, color="#B22222", linestyle="--", linewidth=1.2, label="Teto R$ 85,00 (C6: INVIÁVEL)")
    for bar, val in zip(bars, df_v["custo_sem_R$"]):
        ax.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"R$ {val:.2f}", va="center", fontsize=9, fontweight="bold")
    ax.set_xlim(0, 156)
    ax.set_xlabel("Custo Semanal Ótimo PL (R$)")
    ax.set_title("Análise de Cenários Paramétricos — Modelo PL", fontweight="bold")
    ax.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(os.path.join(pasta_fig, "fig5_cenarios_parametricos.png"), dpi=200)
    plt.close()