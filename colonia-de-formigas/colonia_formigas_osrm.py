"""
Algoritmo de Colônia de Formigas (ACO) — PCV / APASA
Versão com distâncias reais via OSRM (OpenStreetMap, gratuito, sem chave)

Fluxo:
  1. Na primeira execução, busca as 1128 distâncias reais de estrada no OSRM
     e salva em  matriz_distancias.json
  2. Nas execuções seguintes, carrega direto do arquivo (sem requisições)
  3. Roda o ACO com os mesmos parâmetros do artigo

Requisito: pip install requests
"""

import math, random, time, json, os, sys
import requests

# ──────────────────────────────────────────────────────────────
# 1. CIDADES
# ──────────────────────────────────────────────────────────────

class Cidade:
    def __init__(self, nome, lat, lon):
        self.nome = nome
        self.lat  = lat
        self.lon  = lon
    def __repr__(self):
        return self.nome


DADOS_CIDADES = [
    ("Angicos",                -5.662207408152761,  -36.60098082029426),
    ("São Rafael",             -5.801164191667202,  -36.88357885094829),
    ("Itajá",                  -5.6369427768815745, -36.87063612029987),
    ("Assú",                   -5.5755675904265045, -36.91520448709749),
    ("Jucurutu",               -6.03379285917003,   -37.01832267418172),
    ("Mossoró",                -5.192838053466112,  -37.34267571288137),
    ("Natal",                  -5.784147852521597,  -35.1953827275561),
    ("Afonso Bezerra",         -5.499751257351474,  -36.50709122897122),
    ("Pedro Avelino",          -5.520059084047472,  -36.38716189018629),
    ("Fernando Pedrosa",       -5.6968777546277485, -36.531616489601284),
    ("Santana do Matos",       -5.957167634305124,  -36.65511992022747),
    ("Lajes",                  -5.698039244515467,  -36.243644611795595),
    ("Santa Cruz",             -6.226347952958484,  -36.02073273228154),
    ("Caicó",                  -6.4591079741880835, -37.097054899590525),
    ("São Miguel",             -6.211149920568611,  -38.49234911204959),
    ("São José do Mipibú",     -6.074768801051706,  -35.236452374192574),
    ("São Gonçalo do Amarante",-5.792280372473109,  -35.32921264962568),
    ("Pau dos Ferros",         -6.111648009414993,  -38.20284364566208),
    ("Parnamirim",             -5.92567590925926,   -35.25779842701781),
    ("Macaíba",                -5.857391277202866,  -35.35352202810957),
    ("Macau",                  -5.113301134262778,  -36.635566275354456),
    ("João Câmara",            -5.536374643846872,  -35.814185073878356),
    ("Ipanguçu",               -5.508617650468662,  -36.86027322281361),
    ("Currais Novos",          -6.263298809910825,  -36.51350855842326),
    ("Ceará-Mirim",            -5.6510036804711135, -35.42536611553994),
    ("Canguaretama",           -6.379675623939447,  -35.131396213762144),
    ("Baraúna",                -5.07856567499827,   -37.617250320419494),
    ("Apodi",                  -5.662283338375178,  -37.79857124427886),
    ("Acari",                  -6.43659608236902,   -36.63916565874317),
    ("Areia Branca",           -4.95164812742157,   -37.12690773687996),
    ("Extremoz",               -5.705203161695306,  -35.303174658914166),
    ("Goianinha",              -6.265667297044146,  -35.20873943604353),
    ("Monte Alegre",           -6.066997877425816,  -35.3347058837564),
    ("Nísia Floresta",         -6.090557167666353,  -35.20681488320463),
    ("Nova Cruz",              -6.47972784796227,   -35.431455523150284),
    ("Touros",                 -5.199827888283578,  -35.45930268846761),
    ("Tangará",                -6.198068396983111,  -35.80045351386456),
    ("São Paulo do Potengi",   -5.895266380090149,  -35.763581029699814),
    ("Santo Antônio",          -6.311375593421512,  -35.479059460411484),
    ("Taipu",                  -5.621446848870515,  -35.59568332933943),
    ("Upanema",                -5.640808260543629,  -37.257822752471725),
    ("Pedro Velho",            -6.437362468058068,  -35.21961703709391),
    ("Parelhas",               -6.688302588083995,  -36.65665210510354),
    ("Caraúbas",               -5.7844461614480025, -37.55821703724723),
    ("Alexandria",             -6.414877557932615,  -38.01193092175681),
    ("Jardim de Piranhas",     -6.378523354217902,  -37.3475004306853),
    ("São José do Campestre",  -6.317817678306346,  -35.70957913081642),
    ("Poço Branco",            -5.622035386811821,  -35.663148897017166),
]

INSTANCIAS = {
    "48 cidades": list(range(48)),
    "36 cidades": list(range(36)),
    "24 cidades": list(range(24)),
    "12 cidades": list(range(12)),
    "6 cidades":  list(range(6)),
}

ARQUIVO_MATRIZ = "matriz_distancias.json"


# ──────────────────────────────────────────────────────────────
# 2. MATRIZ DE DISTÂNCIAS REAIS VIA OSRM
# ──────────────────────────────────────────────────────────────

def distancia_osrm(c1: Cidade, c2: Cidade) -> float:
    """
    Consulta a API pública do OSRM e retorna a distância de estrada em km.
    Nota: lon vem antes de lat na URL do OSRM.
    """
    url = (
        f"http://router.project-osrm.org/route/v1/driving/"
        f"{c1.lon},{c1.lat};{c2.lon},{c2.lat}"
        f"?overview=false"
    )
    try:
        r = requests.get(url, timeout=15)
        dados = r.json()
        return dados["routes"][0]["distance"] / 1000.0  # metros → km
    except Exception as e:
        print(f"  [AVISO] Falha OSRM {c1.nome}↔{c2.nome}: {e}. Usando Haversine.")
        return _haversine(c1, c2)


def _haversine(c1: Cidade, c2: Cidade) -> float:
    R = 6371.0
    lat1, lon1 = math.radians(c1.lat), math.radians(c1.lon)
    lat2, lon2 = math.radians(c2.lat), math.radians(c2.lon)
    dlat, dlon = lat2 - lat1, lon2 - lon1
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return R * 2 * math.asin(math.sqrt(a))


def construir_matriz(cidades: list[Cidade]) -> list[list[float]]:
    """
    Monta a matriz n×n consultando o OSRM para cada par (i,j) com i<j.
    Exibe progresso e salva em JSON ao final.
    """
    n = len(cidades)
    total_pares = n * (n - 1) // 2
    matriz = [[0.0] * n for _ in range(n)]

    print(f"\nBuscando {total_pares} distâncias reais via OSRM...")
    print("(Isso pode levar alguns minutos — será salvo em disco para não repetir)\n")

    feitos = 0
    for i in range(n):
        for j in range(i + 1, n):
            feitos += 1
            d = distancia_osrm(cidades[i], cidades[j])
            matriz[i][j] = d
            matriz[j][i] = d
            # progresso a cada 50 pares
            if feitos % 50 == 0 or feitos == total_pares:
                pct = feitos / total_pares * 100
                print(f"  {feitos}/{total_pares} ({pct:.0f}%)  "
                      f"{cidades[i].nome} ↔ {cidades[j].nome} = {d:.2f} km")
            time.sleep(0.15)   # respeita rate-limit da API pública

    # Salva em disco
    payload = {
        "nomes":  [c.nome for c in cidades],
        "matriz": matriz,
    }
    with open(ARQUIVO_MATRIZ, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"\nMatriz salva em '{ARQUIVO_MATRIZ}'.")
    return matriz


def carregar_ou_construir_matriz(cidades: list[Cidade]) -> list[list[float]]:
    """
    Carrega a matriz do arquivo JSON se ele existir e estiver atualizado;
    caso contrário, constrói consultando o OSRM.
    """
    if os.path.exists(ARQUIVO_MATRIZ):
        with open(ARQUIVO_MATRIZ, encoding="utf-8") as f:
            payload = json.load(f)
        nomes_salvos = payload["nomes"]
        nomes_atuais = [c.nome for c in cidades]
        if nomes_salvos == nomes_atuais:
            print(f"Matriz carregada de '{ARQUIVO_MATRIZ}' (sem novas requisições).")
            return payload["matriz"]
        else:
            print("Arquivo encontrado, mas cidades divergem. Reconstruindo...")

    return construir_matriz(cidades)


# ──────────────────────────────────────────────────────────────
# 3. ALGORITMO DE COLÔNIA DE FORMIGAS
# ──────────────────────────────────────────────────────────────

class ColoniaFormigas:
    def __init__(self, cidades, matriz_dist,
                 num_formigas=10, num_iter=20,
                 alfa=1.5, beta=2.0, rho=0.05,
                 Q=10.0, feromonio_inicial=0.1, semente=None):

        self.cidades          = cidades
        self.n                = len(cidades)
        self.dist             = matriz_dist
        self.num_formigas     = num_formigas
        self.num_iter         = num_iter
        self.alfa             = alfa
        self.beta             = beta
        self.rho              = rho
        self.Q                = Q
        self.feromonio        = [[feromonio_inicial]*self.n for _ in range(self.n)]
        self.melhor_rota      = None
        self.melhor_distancia = float("inf")

        if semente is not None:
            random.seed(semente)

    # Método da roleta — linha 08 do pseudocódigo
    def _roleta(self, valores):
        total = sum(valores)
        if total == 0:
            return random.randrange(len(valores))
        r = random.uniform(0, total)
        acc = 0.0
        for idx, v in enumerate(valores):
            acc += v
            if acc >= r:
                return idx
        return len(valores) - 1

    # Construção da rota — linhas 06-10
    def _construir_rota(self, inicio):
        visitadas = [False] * self.n
        rota = [inicio]
        visitadas[inicio] = True
        for _ in range(self.n - 1):
            i = rota[-1]
            nums, cands = [], []
            for j in range(self.n):
                if not visitadas[j] and self.dist[i][j] > 0:
                    eta = 1.0 / self.dist[i][j]
                    nums.append((self.feromonio[i][j] ** self.alfa) * (eta ** self.beta))
                    cands.append(j)
            if not cands:
                break
            prox = cands[self._roleta(nums)]
            rota.append(prox)
            visitadas[prox] = True
        return rota

    def _dist_rota(self, rota):
        d = sum(self.dist[rota[k]][rota[k+1]] for k in range(len(rota)-1))
        return d + self.dist[rota[-1]][rota[0]]

    # Atualização do feromônio — linha 14 + Equações (2) e (3)
    def _atualizar_feromonio(self, rotas, distancias):
        for i in range(self.n):
            for j in range(self.n):
                self.feromonio[i][j] *= (1 - self.rho)
        for rota, dk in zip(rotas, distancias):
            delta = self.Q / dk
            for k in range(len(rota)-1):
                i, j = rota[k], rota[k+1]
                self.feromonio[i][j] += delta
                self.feromonio[j][i] += delta
            i, j = rota[-1], rota[0]
            self.feromonio[i][j] += delta
            self.feromonio[j][i] += delta

    # Loop principal — Figura 4 do artigo
    def executar(self):
        for _ in range(self.num_iter):
            rotas, dists = [], []
            for f in range(self.num_formigas):
                r = self._construir_rota(f % self.n)
                d = self._dist_rota(r)
                rotas.append(r); dists.append(d)
                if d < self.melhor_distancia:
                    self.melhor_distancia = d
                    self.melhor_rota = r[:]
            self._atualizar_feromonio(rotas, dists)
        return self.melhor_rota, self.melhor_distancia

    def exibir_resultado(self):
        nomes = [self.cidades[i].nome for i in self.melhor_rota] + [self.cidades[self.melhor_rota[0]].nome]
        print(" --> ".join(nomes))
        print(f"Distância total = {self.melhor_distancia:.2f} Km")


# ──────────────────────────────────────────────────────────────
# 4. MAIN
# ──────────────────────────────────────────────────────────────

def main():
    print("=" * 70)
    print("  ACO — PCV  |  Distâncias reais via OSRM (OpenStreetMap)")
    print("=" * 70)

    # Cria objetos Cidade
    todas = [Cidade(*d) for d in DADOS_CIDADES]

    # Carrega ou constrói a matriz completa (48×48)
    matriz_completa = carregar_ou_construir_matriz(todas)

    print("\nParâmetros:")
    print("  Iterações=20 | Formigas=10 | alfa=1.5 | beta=2.0 | rho=0.05 | Q=10")

    for nome_inst, indices in INSTANCIAS.items():
        cidades_inst = [todas[i] for i in indices]
        # Extrai submatriz
        sub = [[matriz_completa[i][j] for j in indices] for i in indices]

        aco = ColoniaFormigas(
            cidades_inst, sub,
            num_formigas=10, num_iter=20,
            alfa=1.5, beta=2.0, rho=0.05,
            Q=10.0, feromonio_inicial=0.1,
            semente=42,
        )

        print(f"\n{'='*70}")
        print(f"# Instância: {nome_inst}")
        print(f"{'='*70}")
        t0 = time.time()
        aco.executar()
        print(f"Tempo de execução = {time.time()-t0:.4f} s")
        aco.exibir_resultado()

    print(f"\n{'='*70}")
    print("Execução concluída.")


if __name__ == "__main__":
    main()
