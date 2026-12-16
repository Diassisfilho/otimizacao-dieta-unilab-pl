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

## 5. Como Executar

### 5.1 Instalação das dependências
```bash
pip install -r requirements.txt