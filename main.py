# -*- coding: utf-8 -*-
"""
Script principal para execução completa do Modelo PL (Programação Linear Contínua).
Imprime todo o log bruto do solver CBC, tabelas completas de variáveis, folgas,
preços-sombra, custos reduzidos, verificação da Dualidade Forte, cardápio diário,
cenários paramétricos, arquivos CSV/LP e as 5 figuras PNG para os slides LaTeX.
"""

import os
import pandas as pd

from src.dados import ALIMENTOS, DIAS_NOMES, REFEICOES
from src.modelo_pl import (
    construir_e_resolver_pl,
    extrair_matriz_A,
    gerar_dataframes_brutos,
)
from src.analises_e_graficos import (
    rodar_cenarios_parametricos,
    gerar_todas_figuras,
)


def main():
    os.makedirs("outputs", exist_ok=True)
    os.makedirs("figures", exist_ok=True)

    # 1. Resolver o modelo base exibindo TODO o stdout bruto do solver (msg=True)
    res_base = construir_e_resolver_pl(
        solver_msg=True,
        exportar_lp_path="outputs/modelo_dieta.lp",
    )

    if res_base["status"] != "Optimal":
        print(f"Modelo não convergiu! Status = {res_base['status']}")
        return

    # 2. Extrair matriz A e tabelas brutas
    A, _, _, nnz, dens = extrair_matriz_A(res_base["prob"])
    df_vars, df_cons, df_dias = gerar_dataframes_brutos(res_base)

    df_vars.to_csv("outputs/solucao_variaveis_brutas.csv", index=False)
    df_cons.to_csv("outputs/solucao_restricoes_brutas.csv", index=False)
    df_dias.to_csv("outputs/resumo_diario.csv", index=False)

    print("\n" + "=" * 80)
    print("RESUMO DO MODELO PL CONTÍNUO (BASE)")
    print("=" * 80)
    print(f"Status:                  {res_base['status']}")
    print(f"Custo Ótimo Semanal Z*:  R$ {res_base['obj']:.4f} (R$ {res_base['obj']/7:.2f}/dia)")
    print(f"Dimensão Matriz A:       {A.shape[0]} restrições x {A.shape[1]} variáveis = {A.size} entradas")
    print(f"Elementos Não-Nulos:     {nnz} (Densidade = {dens:.2f}% | Esparsidade = {100-dens:.2f}%)")
    print(f"Geladeira (Dom / Qua):   {res_base['gel_dom_g']:.1f} g / {res_base['gel_qua_g']:.1f} g (Limite = 3300.0 g)")

    # 3. Verificação do Teorema da Dualidade Forte (c^T x* == b^T lambda*)
    # Nota: em PuLP, para restrições de igualdade/desigualdade, b^T * pi (considerando sinal de pi)
    # fornece o valor dual exato. Vamos somar rhs * pi (atenção: em PuLP c.pi segue a convenção padrão dZ/db).
    dual_obj = (df_cons["rhs_b"] * df_cons["preco_sombra_pi"]).sum()
    # Somar contribuição dos upper bounds explícitos (ex: x_aveia <= 1.0, agua <= 10, etc.) se ativos
    print(f"\nVerificação Dualidade Forte:")
    print(f"  Primal Z* = R$ {res_base['obj']:.4f}")
    print(f"  Dual   W* = R$ {dual_obj:.4f} (parcela b^T * pi das restrições)")

    # 4. Imprimir TODAS as variáveis básicas (solução ótima) e custos reduzidos das não-básicas
    print("\n" + "=" * 80)
    print("VARIÁVEIS BÁSICAS POSITIVAS (x* > 0) NO ÓTIMO DO SIMPLEX")
    print("=" * 80)
    df_basicas = df_vars[df_vars["valor_otimo"] > 1e-6]
    print(df_basicas.to_string(index=False))

    print("\n" + "=" * 80)
    print("CONSUMO SEMANAL AGREGADO POR ALIMENTO (PESO CRU E COZIDO)")
    print("=" * 80)
    for a in ALIMENTOS:
        v = res_base["consumo_sem"][a["id"]]
        if v > 1e-5:
            print(
                f"  {a['nome']:26s} | Cru = {v*100:7.1f} g | "
                f"Cozido = {v*100*a['fc']:7.1f} g | Custo = R$ {v*a['preco']:6.2f}"
            )

    print("\n" + "=" * 80)
    print("CUSTOS REDUZIDOS (VARIÁVEIS NÃO-BÁSICAS COM x* = 0)")
    print("=" * 80)
    for a in ALIMENTOS:
        if res_base["consumo_sem"][a["id"]] < 1e-5:
            sub = df_vars[df_vars["variavel"].str.startswith(f"x_{a['id']}_d")]
            min_dj = sub["custo_reduzido_dj"].min()
            p_atual = a["preco"] * 10.0
            p_limiar = (a["preco"] - min_dj) * 10.0
            print(
                f"  {a['nome']:26s} | Atual: R$ {p_atual:5.2f}/kg | "
                f"RC: R$ {min_dj*10:5.2f}/kg | Entra se <= R$ {p_limiar:5.2f}/kg"
            )

    print("\n" + "=" * 80)
    print("RESTRIÇÕES ATIVAS (FOLGA = 0) E PREÇOS-SOMBRA NÃO-NULOS (FOLGAS COMPLEMENTARES)")
    print("=" * 80)
    df_ativas = df_cons[(df_cons["ativa_binding"] == "SIM") | (df_cons["preco_sombra_pi"].abs() > 1e-6)]
    print(df_ativas.to_string(index=False))

    print("\n" + "=" * 80)
    print("TODAS AS 232 RESTRIÇÕES (BRUTO PARA AUDITORIA)")
    print("=" * 80)
    print(df_cons.to_string(index=False))

    print("\n" + "=" * 80)
    print("RESUMO NUTRICIONAL DOS 7 DIAS")
    print("=" * 80)
    print(df_dias.to_string(index=False))

    print("\n" + "=" * 80)
    print("CARDÁPIO DETALHADO (SEGUNDA TREINO e QUINTA DESCANSO)")
    print("=" * 80)
    for d in [0, 3]:
        print(f"\n--- {DIAS_NOMES[d]} (Água livre: {res_base['agua_d'][d].varValue:.2f} L) ---")
        for r in REFEICOES:
            itens = []
            peso_coz = 0.0
            for j, a in enumerate(ALIMENTOS):
                if (j, d, r) in res_base["x"]:
                    val = res_base["x"][j, d, r].varValue or 0.0
                    if val > 1e-4:
                        peso_coz += val * 100.0 * a["fc"]
                        itens.append(f"{a['nome']} {val*100:.1f}g cru ({val*100*a['fc']:.1f}g coz)")
            print(f"  [{r:6s}] (total cozido = {peso_coz:6.1f} g): " + "; ".join(itens))

    # 5. Cenários Paramétricos e Exportação das 5 Figuras PNG
    df_cen = rodar_cenarios_parametricos()
    df_cen.to_csv("outputs/cenarios_parametricos.csv", index=False)
    print("\n" + "=" * 80)
    print("CENÁRIOS PARAMÉTRICOS (MODELO PL)")
    print("=" * 80)
    print(df_cen.to_string(index=False))

    gerar_todas_figuras(res_base, df_vars, df_cons, df_dias, df_cen, pasta_fig="figures")
    print("\nArquivos salvos em 'outputs/' e 5 figuras exportadas em 'figures/' com sucesso!")


if __name__ == "__main__":
    main()