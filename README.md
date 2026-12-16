# Otimização do Planejamento Semanal de Dieta e Preparo de Marmitas via Programação Linear (PL)

Projeto desenvolvido para o seminário acadêmico da disciplina de **Métodos de Otimização** (curso de **Engenharia da Computação — UNILAB**, Campus das Auroras, Redenção-CE, ministrada pelo Prof. Jonas Costa Ferreira da Silva).

---

## 1. Contexto Histórico e Motivação

A conexão entre o planejamento nutricional e a Pesquisa Operacional remonta ao próprio nascimento da área:

* **1945 — George Stigler (*The Cost of Subsistence*):** Formulou o clássico **Problema da Dieta** (preços de 1939), buscando alimentar um homem moderadamente ativo (~70 kg) atendendo a 9 requisitos nutricionais dentre 77 alimentos ao menor custo anual. Sem um algoritmo exato disponível, Stigler usou heurísticas manuais e chegou a **US$ 39,93/ano**.
* **1947 — George Dantzig & Jack Laderman:** Logo após a invenção do **Método Simplex**, Laderman (no *National Bureau of Standards*) executou a primeira computação em larga escala da Programação Linear resolvendo o sistema de 9 equações em 77 variáveis do Problema de Stigler. Usando calculadoras mecânicas de mesa, **9 operadores trabalharam 120 homens-dia** até encontrar o ótimo exato de **US$ 39,69/ano** (apenas US$ 0,24 abaixo da heurística de Stigler).
* **Aplicação Atual (UNILAB, Redenção-CE):** O mesmo paradigma algébrico é aplicado hoje — em **~0,08 segundos** — a um modelo completo de **398 variáveis e 232 restrições lineares**, incorporando ciclagem esportiva, palatabilidade, proporções culinárias e capacidade física de marmitas e geladeira.

---

## 2. Descrição do Problema Real

O modelo planeja **7 dias completos (segunda a domingo)** e **4 refeições diárias** (`cafe`, `almoco`, `lanche`, `jantar`) para um estudante de ~76 kg praticante de calistenia e corrida (4 a 6 vezes/semana), com foco em **déficit de gordura corporal e ganho de força/massa muscular**:

* **Ciclagem Nutricional:**
  * **Dias de treino intenso** (Seg, Ter, Qua, Sex, Sáb): `2.750–3.000 kcal` | Proteína: `135–165 g` | Carboidrato: `360–450 g` | Gordura: `55–75 g`.
  * **Dias de descanso** (Qui e Dom): `2.250–2.500 kcal` | Proteína: `135–165 g` | Carboidrato: `250–320 g` | Gordura: `60–80 g`.
* **Saúde e Micronutrientes (diários):** Fibras $\ge 28\text{ g}$, Sódio $\le 2.300\text{ mg}$, Gordura Saturada $\le 22\text{ g}$, Água Total $\ge 3.000\text{ mL}$.
* **Logística de Cozinha e Marmitas:**
  * Preparo em lote permitido apenas no **Domingo** (cobre Seg–Qua) e na **Quarta-feira** (cobre Qui–Sáb); Domingo em casa aceita preparo fresco.
  * Recipientes disponíveis: 1 pote térmico de **1,5 L** (`1.500 g` cozidos no almoço), 1 tupperware de **1,8 L** (`1.800 g` cozidos no jantar) e espaço livre total refrigerado na geladeira de **3,3 L** (`3.300 g` cozidos).
* **Base Nutricional (TACO/TBCA) e Fator de Cocção ($\text{FC}_j$):**
  * Todos os coeficientes nutricionais (**TACO — NEPA/UNICAMP** e **TBCA — USP**) e custos de referência em Redenção-CE são modelados na **base crua (peso de compra)**, usando $\text{FC}_j$ apenas para converter peso cru em peso pronto/cozido (potes, geladeira e razão feijão/arroz).

---

## 3. Formulação Matemática Completa (Modelo PL)

### 3.1 Conjuntos e Índices
* $D = \{0, 1, 2, 3, 4, 5, 6\}$: dias da semana (Seg a Dom), com $D_{\text{treino}} = \{0, 1, 2, 4, 5\}$ e $D_{\text{desc}} = \{3, 6\}$.
* $D_1 = \{0, 1, 2\}$ (janela abastecida pelo lote de Domingo) e $D_2 = \{3, 4, 5\}$ (janela abastecida pelo lote de Quarta).
* $R = \{\text{cafe}, \text{almoco}, \text{lanche}, \text{jantar}\}$: refeições diárias.
* $J$ ($|J| = 22$): alimentos elegíveis (excluindo fígado, sardinha e soja):
  * Carboidratos ($8$): arroz branco, arroz parboilizado, feijão mulatinho, macarrão, batata-doce, macaxeira, flocão de milho (cuscuz), aveia em flocos;
  * Proteínas ($4$): peito de frango sem pele, sobrecoxa sem pele, patinho moído, ovo inteiro;
  * Gordura ($1$): óleo de soja;
  * Frutas ($4$): banana prata, mamão formosa, goiaba vermelha, acerola;
  * Vegetais ($5$): cenoura, beterraba, tomate, abóbora cabotiá, alface lisa.
* $J_{\text{lote}} \subset J$: subconjunto de alimentos cozinháveis em lote.
* $\mathcal{M}_j \subseteq R$: refeições gastronomicamente válidas para o alimento $j$.

### 3.2 Parâmetros Determinísticos
* $c_j$: preço em Redenção-CE por $100\text{ g}$ crus ($\text{R\$}/100\text{ g}$);
* $c^{\text{ag}} = 0{,}05\text{ R\$/L}$, $c^{\text{crea}} = 0{,}50\text{ R\$/dose}$, $c^{\text{caf}} = 0{,}35\text{ R\$/dose}$, $c^{\text{em}} = 13{,}50\text{ R\$/refeição}$;
* $a_j^k$: teor do nutriente $k \in \{\text{kcal}, \text{prot}, \text{carb}, \text{gord}, \text{fib}, \text{sod}, \text{sat}, \text{ag}\}$ por $100\text{ g}$ crus;
* $\text{FC}_j$: fator de cocção ($\text{massa cozida}/\text{massa crua}$);
* $t_j^{\text{cafe}}$: tempo unitário de preparo matinal ($\text{min}/100\text{ g}$);
* $L_{k,d}^{\min}, L_{k,d}^{\max}$: metas nutricionais diárias; $G_{\max} = 33{,}0$ ($3{,}3\text{ L}$).

### 3.3 Variáveis de Decisão Contínuas ($\ge 0$)
* $x_{j,d,r} \ge 0$: quantidade consumida (em $100\text{ g}$ crus) do alimento $j$, dia $d$, refeição $r \in \mathcal{M}_j$ ($x_{\text{aveia},d,r} \le 1{,}0$);
* $p_j^{\text{dom}}, p_j^{\text{qua}}, f_j^{\text{dom}} \ge 0$: quantidade preparada no lote de Domingo ($D_1$), lote de Quarta ($D_2$) e preparo fresco de Domingo ($j \in J_{\text{lote}}$);
* $w_j^{\text{sob}} \ge 0$: sobra/desperdício semanal de preparo em lote;
* $a_d \in [0, 10]$: água livre bebida no dia $d$ (Litros);
* $\text{crea}_d, \text{caf}_d \in [0, 1]$: doses opcionais diárias de creatina e cafeína;
* $e_d \in [0, 2]$: refeição de emergência na cantina/RU da UNILAB.

### 3.4 Função Objetivo Linear
$$\min Z_{\text{PL}} = \sum_{j \in J}\sum_{d \in D}\sum_{r \in \mathcal{M}_j} c_j x_{j,d,r} + \sum_{j \in J_{\text{lote}}} c_j w_j^{\text{sob}} + \sum_{d \in D}\left(c^{\text{ag}} a_d + c^{\text{crea}}\text{crea}_d + c^{\text{caf}}\text{caf}_d + c^{\text{em}} e_d\right)$$

### 3.5 Sistema de Restrições Lineares ($\forall d \in D$)
1. **Energia e Macronutrientes:** $L^{\min}_{k,d} \le \sum_{j,r} a^k_j x_{j,d,r} + a^k_{\text{em}} e_d \le L^{\max}_{k,d}$.
2. **Saúde e Hidratação:** Fibras $\ge 28\text{ g}$; Sódio $\le 2.300\text{ mg}$; Gord. Saturada $\le 22\text{ g}$; Água Total $+ 1000 a_d \ge 3.000\text{ mL}$.
3. **Ovos e Refeições:** Ovos $\le 1{,}0$ ($2\text{ unid/dia}$); Café $\ge 350\text{ kcal}$ e tempo $\sum_j t^{\text{cafe}}_j x_{j,d,\text{cafe}} \le 10\text{ min}$; Lanche $\ge 200\text{ kcal}$; Almoço $\text{Prot}_{\text{total}} \ge 35\text{ g}$ e $\text{Prot}_{\text{animal}} \ge 20\text{ g}$; Frutas $\ge 150\text{ g}$; Vegetais $\ge 150\text{ g}$.
4. **Proporções Culinárias:** Feijão cozido entre $40\%$ e $100\%$ do Arroz cozido; Óleo de soja entre $10\text{ g}$ e $30\text{ g}$ por kg de proteína animal crua.
5. **Potes Individuais:** Almoço cozido $\le 15{,}0$ ($1{,}5\text{ L}$); Jantar cozido $\le 18{,}0$ ($1{,}8\text{ L}$).
6. **Estoque em Lote, Validade e Geladeira ($3{,}3\text{ L}$):**
   $$p^{\text{dom}}_j \ge \sum_{d \in D_1, r} x_{j,d,r}, \qquad p^{\text{qua}}_j \ge \sum_{d \in D_2, r} x_{j,d,r}, \qquad f^{\text{dom}}_j \ge \sum_r x_{j,6,r}$$
   $$\sum_{j \in J_{\text{lote}}} \text{FC}_j p^{\text{dom}}_j \le 33{,}0, \qquad \sum_{j \in J_{\text{lote}}} \text{FC}_j p^{\text{qua}}_j \le 33{,}0$$

---

## 4. Fundamentos Teóricos Explorados

* **Estrutura Matricial Esparsa:** Matriz tecnológica $A \in \mathbb{R}^{232 \times 398}$ com $4.896$ elementos não-nulos (**densidade de apenas $5{,}30\%$**, ou $94{,}70\%$ de zeros), estruturada em 7 blocos diários acoplados apenas pelo lote e pela geladeira.
* **Forma Padrão e Geometria:** Conversão para $\tilde{A}\tilde{x} = b, \, \tilde{x} \ge 0$ via variáveis de folga (*slack*) e excesso (*surplus*); região viável como **politopo convexo**; ótimo finito garantido em pelo menos um vértice (**Teorema Fundamental da PL**).
* **Método Simplex:** Partição $[B \mid N]$, critério de otimalidade via custos reduzidos ($\bar{c}_j = c_j - c_B^T B^{-1} A_j$), teste da razão mínima e diagnóstico de inviabilidade/degeneração.
* **Teoria da Dualidade e Pós-Otimização:** Comprovação do **Teorema da Dualidade Forte** ($Z_{\text{PL}}^* = c^T x^* = b^T \lambda^* = \text{R\$ } 88{,}97$), verificação numérica das **Folgas Complementares** ($\lambda_i^* s_i^* = 0$), interpretação dos **preços-sombra** ($\lambda_{\text{prot}} = +\text{R\$ } 0{,}1077/\text{g/dia}$; $\lambda_{\text{gel}} = -\text{R\$ } 0{,}1876/100\text{g}$ por lote) e limiares de entrada via **custos reduzidos** (ex.: patinho entra se $\le \text{R\$ } 22{,}49/\text{kg}$).

---

## 5. Resultados Obtidos e Análise do Experimento

### 5.1 Resumo Executivo (Cenário Base — C1)
* **Custo Semanal Ótimo ($Z_{\text{PL}}^*$):** **R$ 88,97** (~R$ 12,71/dia).
* **Refeições de Emergência (RU/Cantina):** **0,0** (toda a demanda foi suprida pelas marmitas e preparo fresco).
* **Uso da Geladeira:** **3.300,0 g** (100% da capacidade de 3,3 L) tanto no lote de Domingo quanto no lote de Quarta-feira.
* **Desperdício / Sobra ($w_j^{\text{sob}}$):** **0,0 g**.

### 5.2 Resumo Nutricional Diário (`outputs/resumo_diario.csv`)

| Dia | Regime | Energia (kcal) | Proteína (g) | Carboidrato (g) | Gordura (g) | Fibras (g) | Sódio (mg) | Gord. Sat. (g) | Água Total (mL) | Água Livre (L) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Segunda** | Treino | 2.821,2 | 135,0 | 450,0 | 55,0 | 52,1 | 334,7 | 13,1 | 3.000,0 | 2,40 |
| **Terça** | Treino | 2.825,7 | 135,0 | 450,0 | 55,0 | 49,2 | 352,7 | 13,3 | 3.000,0 | 2,38 |
| **Quarta** | Treino | 2.835,2 | 135,0 | 450,0 | 55,0 | 43,0 | 391,5 | 13,8 | 3.000,0 | 2,36 |
| **Quinta** | Descanso | 2.361,9 | 135,0 | 320,0 | 60,0 | 34,8 | 441,0 | 15,5 | 3.000,0 | 2,32 |
| **Sexta** | Treino | 2.827,5 | 135,0 | 450,0 | 55,0 | 48,0 | 360,1 | 13,4 | 3.000,0 | 2,38 |
| **Sábado** | Treino | 2.821,2 | 135,0 | 450,0 | 55,0 | 52,1 | 334,7 | 13,1 | 3.000,0 | 2,40 |
| **Domingo** | Descanso | 2.354,1 | 135,0 | 320,0 | 60,0 | 39,9 | 409,5 | 15,1 | 3.000,0 | 2,35 |

### 5.3 Análise Paramétrica de Cenários (`outputs/cenarios_parametricos.csv`)

| Cenário | Status | Custo Semanal (R$) | Geladeira Dom (g) | Geladeira Qua (g) | Emergências |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **C1: Semana Normal** | Optimal | 88,97 | 3.300,0 | 3.300,0 | 0,0 |
| **C2: Provas/AF (sem lote Qua)** | Optimal | 138,42 | 3.300,0 | 0,0 | 5,19 |
| **C3: Alta +20% Frango/Ovo** | Optimal | 98,95 | 3.300,0 | 3.300,0 | 0,0 |
| **C4: Com Creatina Diária** | Optimal | 92,47 | 3.300,0 | 3.300,0 | 0,0 |
| **C5: Proteína ≥ 150 g/dia** | Optimal | 100,57 | 3.300,0 | 3.300,0 | 0,0 |
| **C6: Teto Orçamento R$ 85,00** | Infeasible | — | — | — | — |
| **C7: Geladeira 4,5 L** | Optimal | 87,58 | 3.811,2 | 3.680,3 | 0,0 |

---

## 6. Figuras Geradas

### Estrutura da Matriz Tecnológica Esparsa
Visualização dos 4.896 elementos não-nulos na matriz $A \in \mathbb{R}^{232 \times 398}$ (densidade de 5,30%), evidenciando os blocos diários acoplados pelo preparo em lote e geladeira.
![Matriz Esparsa](figures/fig1_matriz_esparsa.png)

### Cardápio e Ciclagem de Macronutrientes
Distribuição diária de calorias e macronutrientes respeitando a alternância entre dias de treino e descanso.
![Cardápio e Macros](figures/fig2_cardapio_macros.png)

### Variáveis Duais (Preços-Sombra) e Custos Reduzidos
Análise de pós-otimização mostrando o impacto marginal das restrições ativas (como proteína mínima e capacidade da geladeira) e o quanto alimentos fora da base precisariam baratear para entrar na solução ótima.
![Duais e Custos Reduzidos](figures/fig3_duais_e_custos_reduzidos.png)

### Curvas de Análise de Sensibilidade
Variação do custo semanal ótimo em função de alterações nos parâmetros críticos do modelo.
![Curvas de Sensibilidade](figures/fig4_sensibilidade_curvas.png)

### Comparação de Cenários Paramétricos (C1–C7)
Impacto financeiro e logístico das variações de rotina (semana de provas, inflação de proteínas, suplementação, meta proteica e expansão de geladeira).
![Cenários Paramétricos](figures/fig5_cenarios_parametricos.png)

---

## 7. Como Executar

O projeto utiliza `uv` para gerenciamento de dependências e ambiente virtual (`pyproject.toml` e `uv.lock`).

```bash
# Executar o modelo completo, análises e geração de gráficos
uv run main.py
```

Alternativamente, utilizando `pip` em um ambiente virtual padrão:
```bash
pip install scipy numpy pandas matplotlib
python main.py
```

---

## 8. Estrutura do Repositório

* `main.py` — Script principal que resolve o modelo, executa os cenários e gera os gráficos/CSVs.
* `src/dados.py` — Base nutricional (TACO/TBCA), preços em Redenção-CE, fatores de cocção e metas.
* `src/modelo_pl.py` — Formulação do problema de Programação Linear (via `scipy.optimize.linprog` / HiGHS).
* `src/analises_e_graficos.py` — Pós-otimização (duais, custos reduzidos), cenários paramétricos e plots.
* `outputs/` — Arquivos gerados (`modelo_dieta.lp`, `resumo_diario.csv`, `cenarios_parametricos.csv`, soluções brutas).
* `figures/` — Gráficos em alta resolução (`fig1` a `fig5`).
* `slides/` — Apresentação do seminário em LaTeX (`main.tex`) e PDF compilado.
