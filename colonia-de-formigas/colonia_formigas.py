"""
Algoritmo de Colônia de Formigas (ACO) aplicado ao Problema do Caixeiro Viajante (PCV)
Baseado no artigo: "Algoritmo de Colônia de Formigas Aplicado ao Problema do Caixeiro
Viajante: Estudo de Caso" - Abdiel Jônatas Alves da Silva, Matheus da Silva Menezes
UFERSA, 2022.

Parâmetros utilizados (conforme o artigo):
  Número de iterações = 20
  Número de formigas  = 10
  alfa  = 1.5
  beta  = 2.0
  rho   = 0.05
  Q     = 10
  feromônio inicial = 0.1
"""

import math
import random
import time


# ──────────────────────────────────────────────
# 1. ESTRUTURA DE DADOS
# ──────────────────────────────────────────────

class Cidade:
    """Representa um vértice (cidade) do grafo do PCV."""

    def __init__(self, nome: str, lat: float, lon: float):
        self.nome = nome
        self.lat  = lat   # latitude  (graus decimais)
        self.lon  = lon   # longitude (graus decimais)

    def distancia_para(self, outra: "Cidade") -> float:
        """
        Distância em km usando a fórmula de Haversine.
        Garante resultados simétricos e equivalentes às distâncias em linha reta
        utilizadas no artigo de referência.
        """
        R = 6371.0  # raio médio da Terra em km
        lat1, lon1 = math.radians(self.lat),  math.radians(self.lon)
        lat2, lon2 = math.radians(outra.lat), math.radians(outra.lon)
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return R * 2 * math.asin(math.sqrt(a))

    def __repr__(self):
        return self.nome


# ──────────────────────────────────────────────
# 2. DEFINIÇÃO DAS CIDADES (48 cidades do RN)
# ──────────────────────────────────────────────

def criar_cidades() -> dict:
    dados = {
        "Angicos":                ("Angicos",                -5.662207408152761,  -36.60098082029426),
        "São Rafael":             ("São Rafael",             -5.801164191667202,  -36.88357885094829),
        "Itajá":                  ("Itajá",                  -5.6369427768815745, -36.87063612029987),
        "Assú":                   ("Assú",                   -5.5755675904265045, -36.91520448709749),
        "Jucurutu":               ("Jucurutu",               -6.03379285917003,   -37.01832267418172),
        "Mossoró":                ("Mossoró",                -5.192838053466112,  -37.34267571288137),
        "Natal":                  ("Natal",                  -5.784147852521597,  -35.1953827275561),
        "Afonso Bezerra":         ("Afonso Bezerra",         -5.499751257351474,  -36.50709122897122),
        "Pedro Avelino":          ("Pedro Avelino",          -5.520059084047472,  -36.38716189018629),
        "Fernando Pedrosa":       ("Fernando Pedrosa",       -5.6968777546277485, -36.531616489601284),
        "Santana do Matos":       ("Santana do Matos",       -5.957167634305124,  -36.65511992022747),
        "Lajes":                  ("Lajes",                  -5.698039244515467,  -36.243644611795595),
        "Santa Cruz":             ("Santa Cruz",             -6.226347952958484,  -36.02073273228154),
        "Caicó":                  ("Caicó",                  -6.4591079741880835, -37.097054899590525),
        "São Miguel":             ("São Miguel",             -6.211149920568611,  -38.49234911204959),
        "São José do Mipibú":     ("São José do Mipibú",    -6.074768801051706,  -35.236452374192574),
        "São Gonçalo do Amarante":("São Gonçalo do Amarante",-5.792280372473109,  -35.32921264962568),
        "Pau dos Ferros":         ("Pau dos Ferros",         -6.111648009414993,  -38.20284364566208),
        "Parnamirim":             ("Parnamirim",             -5.92567590925926,   -35.25779842701781),
        "Macaíba":                ("Macaíba",                -5.857391277202866,  -35.35352202810957),
        "Macau":                  ("Macau",                  -5.113301134262778,  -36.635566275354456),
        "João Câmara":            ("João Câmara",            -5.536374643846872,  -35.814185073878356),
        "Ipanguçu":               ("Ipanguçu",               -5.508617650468662,  -36.86027322281361),
        "Currais Novos":          ("Currais Novos",          -6.263298809910825,  -36.51350855842326),
        "Ceará-Mirim":            ("Ceará-Mirim",            -5.6510036804711135, -35.42536611553994),
        "Canguaretama":           ("Canguaretama",           -6.379675623939447,  -35.131396213762144),
        "Baraúna":                ("Baraúna",                -5.07856567499827,   -37.617250320419494),
        "Apodi":                  ("Apodi",                  -5.662283338375178,  -37.79857124427886),
        "Acari":                  ("Acari",                  -6.43659608236902,   -36.63916565874317),
        "Areia Branca":           ("Areia Branca",           -4.95164812742157,   -37.12690773687996),
        "Extremoz":               ("Extremoz",               -5.705203161695306,  -35.303174658914166),
        "Goianinha":              ("Goianinha",              -6.265667297044146,  -35.20873943604353),
        "Monte Alegre":           ("Monte Alegre",           -6.066997877425816,  -35.3347058837564),
        "Nísia Floresta":         ("Nísia Floresta",         -6.090557167666353,  -35.20681488320463),
        "Nova Cruz":              ("Nova Cruz",              -6.47972784796227,   -35.431455523150284),
        "Touros":                 ("Touros",                 -5.199827888283578,  -35.45930268846761),
        "Tangará":                ("Tangará",                -6.198068396983111,  -35.80045351386456),
        "São Paulo do Potengi":   ("São Paulo do Potengi",   -5.895266380090149,  -35.763581029699814),
        "Santo Antônio":          ("Santo Antônio",          -6.311375593421512,  -35.479059460411484),
        "Taipu":                  ("Taipu",                  -5.621446848870515,  -35.59568332933943),
        "Upanema":                ("Upanema",                -5.640808260543629,  -37.257822752471725),
        "Pedro Velho":            ("Pedro Velho",            -6.437362468058068,  -35.21961703709391),
        "Parelhas":               ("Parelhas",               -6.688302588083995,  -36.65665210510354),
        "Caraúbas":               ("Caraúbas",               -5.7844461614480025, -37.55821703724723),
        "Alexandria":             ("Alexandria",             -6.414877557932615,  -38.01193092175681),
        "Jardim de Piranhas":     ("Jardim de Piranhas",     -6.378523354217902,  -37.3475004306853),
        "São José do Campestre":  ("São José do Campestre",  -6.317817678306346,  -35.70957913081642),
        "Poço Branco":            ("Poço Branco",            -5.622035386811821,  -35.663148897017166),
    }
    return {nome: Cidade(*v) for nome, v in dados.items()}


# ──────────────────────────────────────────────
# 3. INSTÂNCIAS (subconjuntos de cidades)
# ──────────────────────────────────────────────

# Ordem canônica das 48 cidades (índice 0-based = número do quadro 1 – 1)
ORDEM_48 = [
    "Angicos", "São Rafael", "Itajá", "Assú", "Jucurutu", "Mossoró",
    "Natal", "Afonso Bezerra", "Pedro Avelino", "Fernando Pedrosa",
    "Santana do Matos", "Lajes", "Santa Cruz", "Caicó", "São Miguel",
    "São José do Mipibú", "São Gonçalo do Amarante", "Pau dos Ferros",
    "Parnamirim", "Macaíba", "Macau", "João Câmara", "Ipanguçu",
    "Currais Novos", "Ceará-Mirim", "Canguaretama", "Baraúna", "Apodi",
    "Acari", "Areia Branca", "Extremoz", "Goianinha", "Monte Alegre",
    "Nísia Floresta", "Nova Cruz", "Touros", "Tangará",
    "São Paulo do Potengi", "Santo Antônio", "Taipu", "Upanema",
    "Pedro Velho", "Parelhas", "Caraúbas", "Alexandria",
    "Jardim de Piranhas", "São José do Campestre", "Poço Branco",
]

# Índices (0-based) de cada instância conforme Quadro 2 do artigo
INSTANCIAS = {
    "48 cidades": list(range(48)),
    "36 cidades": list(range(36)),
    "24 cidades": list(range(24)),
    "12 cidades": list(range(12)),
    "6 cidades":  [0, 1, 2, 3, 4, 5],  # Angicos, S.Rafael, Itajá, Assú, Jucurutu, Mossoró
}


# ──────────────────────────────────────────────
# 4. ALGORITMO DE COLÔNIA DE FORMIGAS
# ──────────────────────────────────────────────

class ColoniaFormigas:
    """
    Implementação do ACO para o PCV conforme descrito no artigo (Figura 4).

    Equações utilizadas:
      (1) Probabilidade  : P_ij^k = [T_ij^(t)]^α * [η_ij]^β  /  Σ [T_il^(t)]^α * [η_il]^β
      (2) Feromônio dep. : ΔT_ij^k = Q / d_k
      (3) Atualização    : T_ij^(t) = (1-ρ) * T_ij^(t-1) + Σ ΔT_ij^k
    """

    def __init__(
        self,
        cidades: list,           # lista de objetos Cidade
        num_formigas: int = 10,
        num_iter: int = 20,
        alfa: float = 1.5,       # influência do feromônio
        beta: float = 2.0,       # influência da heurística (distância)
        rho: float = 0.05,       # taxa de evaporação
        Q: float = 10.0,         # constante de atualização do feromônio
        feromonio_inicial: float = 0.1,
        semente: int = None,
    ):
        self.cidades           = cidades
        self.n                 = len(cidades)
        self.num_formigas      = num_formigas
        self.num_iter          = num_iter
        self.alfa              = alfa
        self.beta              = beta
        self.rho               = rho
        self.Q                 = Q
        self.feromonio_inicial = feromonio_inicial

        if semente is not None:
            random.seed(semente)

        # Matrizes de distância e feromônio
        self.dist     = self._calcular_distancias()
        self.feromonio = self._inicializar_feromonios()

        # Resultados
        self.melhor_rota      = None
        self.melhor_distancia = float("inf")

    # ------------------------------------------
    # Inicialização
    # ------------------------------------------

    def _calcular_distancias(self) -> list:
        """Pré-calcula a matriz simétrica de distâncias (Km)."""
        n = self.n
        dist = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                d = self.cidades[i].distancia_para(self.cidades[j])
                dist[i][j] = d
                dist[j][i] = d
        return dist

    def _inicializar_feromonios(self) -> list:
        """Cria a matriz de feromônios com o valor inicial constante (linha 03 do pseudocódigo)."""
        n = self.n
        return [[self.feromonio_inicial] * n for _ in range(n)]

    # ------------------------------------------
    # Método da Roleta (linha 08)
    # ------------------------------------------

    def _roleta(self, probabilidades: list) -> int:
        """
        Seleciona um índice com probabilidade proporcional ao valor da lista.
        Equivalente à roleta descrita no artigo.
        """
        total = sum(probabilidades)
        if total == 0:
            return random.randrange(len(probabilidades))
        r = random.uniform(0, total)
        acumulado = 0.0
        for idx, p in enumerate(probabilidades):
            acumulado += p
            if acumulado >= r:
                return idx
        return len(probabilidades) - 1

    # ------------------------------------------
    # Construção da rota de uma formiga (linhas 06-10)
    # ------------------------------------------

    def _construir_rota(self, cidade_inicial: int) -> list:
        """
        Constrói o caminho hamiltoniano de uma formiga usando a equação (1).
        Retorna a lista de índices de cidades na ordem visitada.
        """
        n = self.n
        visitadas = [False] * n
        rota = [cidade_inicial]
        visitadas[cidade_inicial] = True

        for _ in range(n - 1):
            i = rota[-1]
            # Calcula [T_ij]^α * [η_ij]^β para cada cidade não visitada — Equação (1)
            numeradores = []
            candidatos  = []
            for j in range(n):
                if not visitadas[j]:
                    d = self.dist[i][j]
                    if d == 0:
                        continue
                    eta = 1.0 / d                          # η_ij = 1/d_ij
                    valor = (self.feromonio[i][j] ** self.alfa) * (eta ** self.beta)
                    numeradores.append(valor)
                    candidatos.append(j)

            if not candidatos:
                break

            # Método da roleta — linha 08
            idx_escolhido = self._roleta(numeradores)
            proxima = candidatos[idx_escolhido]
            rota.append(proxima)
            visitadas[proxima] = True

        return rota

    # ------------------------------------------
    # Distância total de uma rota (ida + retorno)
    # ------------------------------------------

    def _distancia_rota(self, rota: list) -> float:
        total = sum(self.dist[rota[i]][rota[i + 1]] for i in range(len(rota) - 1))
        total += self.dist[rota[-1]][rota[0]]  # retorno à cidade inicial
        return total

    # ------------------------------------------
    # Atualização do feromônio (linhas 14 + Equações 2 e 3)
    # ------------------------------------------

    def _atualizar_feromonio(self, rotas: list, distancias: list):
        """
        Evaporação + depósito de feromônio por todas as formigas.
        Equação (3): T_ij^(t) = (1-ρ)*T_ij^(t-1) + Σ ΔT_ij^k
        """
        n = self.n

        # (3a) Evaporação
        for i in range(n):
            for j in range(n):
                self.feromonio[i][j] *= (1.0 - self.rho)

        # (3b) Depósito — Equação (2): ΔT_ij^k = Q / d_k
        for rota, dk in zip(rotas, distancias):
            delta = self.Q / dk
            for k in range(len(rota) - 1):
                i, j = rota[k], rota[k + 1]
                self.feromonio[i][j] += delta
                self.feromonio[j][i] += delta
            # aresta de retorno
            i, j = rota[-1], rota[0]
            self.feromonio[i][j] += delta
            self.feromonio[j][i] += delta

    # ------------------------------------------
    # Loop principal (Figura 4 do artigo)
    # ------------------------------------------

    def executar(self) -> tuple:
        """
        Executa o algoritmo ACO e retorna (melhor_rota, melhor_distancia).

        Pseudocódigo (Figura 4):
          linha 04: melhorSol = infinito
          linha 05: PARA i = 1 até lim_iter
          linha 06:   ENQUANTO rota_nao_completa
          linha 07:     Calcula probabilidades
          linha 08:     Escolhe por roleta
          linha 09:     Atualiza custos
          linha 10:   FIM ENQUANTO
          linha 11:   SE min(Sol) < melhorSol → atualiza
          linha 14:   Atualiza matriz de feromônios
          linha 15: FIM PARA
        """
        # Linha 04
        self.melhor_rota      = None
        self.melhor_distancia = float("inf")

        # Linha 05
        for iteracao in range(1, self.num_iter + 1):
            rotas     = []
            distancias = []

            # Uma formiga por iteração, iniciando em cidades distintas (round-robin)
            for f in range(self.num_formigas):
                cidade_inicial = f % self.n          # distribui formigas pelas cidades
                rota = self._construir_rota(cidade_inicial)   # linhas 06-10
                dist = self._distancia_rota(rota)
                rotas.append(rota)
                distancias.append(dist)

                # Linhas 11-13
                if dist < self.melhor_distancia:
                    self.melhor_distancia = dist
                    self.melhor_rota      = rota[:]

            # Linha 14
            self._atualizar_feromonio(rotas, distancias)

        return self.melhor_rota, self.melhor_distancia

    # ------------------------------------------
    # Utilitário: exibe a rota com nomes
    # ------------------------------------------

    def exibir_resultado(self):
        if self.melhor_rota is None:
            print("Nenhuma solução encontrada.")
            return
        nomes = [self.cidades[i].nome for i in self.melhor_rota]
        nomes.append(nomes[0])          # retorno à origem
        print(" --> ".join(nomes))
        print(f"Distância total = {self.melhor_distancia:.2f} Km")


# ──────────────────────────────────────────────
# 5. EXECUÇÃO DAS INSTÂNCIAS
# ──────────────────────────────────────────────

def executar_instancia(nome_instancia: str, indices: list, todas_cidades: dict):
    """Executa o ACO para um subconjunto de cidades e exibe os resultados."""

    cidades_inst = [todas_cidades[ORDEM_48[i]] for i in indices]

    aco = ColoniaFormigas(
        cidades      = cidades_inst,
        num_formigas = 10,
        num_iter     = 20,
        alfa         = 1.5,
        beta         = 2.0,
        rho          = 0.05,
        Q            = 10.0,
        feromonio_inicial = 0.1,
        semente      = 42,          # semente fixa para reprodutibilidade
    )

    inicio = time.time()
    aco.executar()
    tempo  = time.time() - inicio

    print(f"\n{'='*70}")
    print(f"# Instância: {nome_instancia}")
    print(f"{'='*70}")
    aco.exibir_resultado()
    print(f"Tempo de execução = {tempo:.4f} s")


def main():
    print("=" * 70)
    print("  ALGORITMO DE COLÔNIA DE FORMIGAS — PROBLEMA DO CAIXEIRO VIAJANTE")
    print("  Estudo de Caso: APASA — Rio Grande do Norte")
    print("=" * 70)
    print("\nParâmetros:")
    print("  Número de iterações = 20")
    print("  Número de formigas  = 10")
    print("  alfa  = 1.5 | beta = 2.0 | rho = 0.05 | Q = 10")
    print("  Feromônio inicial   = 0.1")

    todas = criar_cidades()

    for nome, indices in INSTANCIAS.items():
        executar_instancia(nome, indices, todas)

    print(f"\n{'='*70}")
    print("Execução concluída.")


if __name__ == "__main__":
    main()
