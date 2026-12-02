# Algoritmos de Inteligência Computacional

Implementações de algoritmos clássicos de busca e otimização, feitas na disciplina de Inteligência Computacional do Instituto Federal Fluminense (IFF).

| Pasta | Algoritmos | Linguagem |
|---|---|---|
| [`busca-em-grafos`](busca-em-grafos) | Busca Gulosa, Busca de Custo Uniforme e A* | JavaScript (Node.js) |
| [`colonia-de-formigas`](colonia-de-formigas) | Otimização por Colônia de Formigas (ACO) para o Problema do Caixeiro Viajante | Python |

---

## 🗺️ Colônia de Formigas no Rio Grande do Norte

O algoritmo procura a menor rota que passa por 48 cidades do RN e volta ao ponto de partida. Os parâmetros seguem o artigo *"Algoritmo de Colônia de Formigas Aplicado ao Problema do Caixeiro Viajante: Estudo de Caso"* (Silva e Menezes, UFERSA, 2022): 10 formigas, 20 iterações, α = 1,5, β = 2,0, ρ = 0,05 e Q = 10.

![Melhor rota encontrada para 48 cidades](docs/mapa.png)

Há duas versões:

- **`colonia_formigas.py`** calcula a distância em linha reta entre as cidades (fórmula de Haversine). Não depende de nenhuma biblioteca.
- **`colonia_formigas_osrm.py`** usa a distância real de estrada, consultada no [OSRM](https://project-osrm.org/) (OpenStreetMap). Na primeira execução busca as 1.128 distâncias e salva em `matriz_distancias.json`; nas seguintes, lê direto do arquivo. O arquivo já vem no repositório, então roda sem internet.

Cada versão resolve 5 instâncias (48, 36, 24, 12 e 6 cidades) com semente fixa, para que o resultado seja reproduzível.

| Instância | Linha reta | Estrada (OSRM) |
|---|---|---|
| 48 cidades | 1.763,55 km | 2.300,88 km |

<details>
<summary>Saída completa das duas versões</summary>

![Saída da versão em linha reta](docs/aco.png)
![Saída da versão com OSRM](docs/osrm.png)

</details>

## 🔎 Busca em grafos: de Arad a Bucareste

O problema clássico do livro de Russell e Norvig: encontrar um caminho entre duas cidades do mapa da Romênia. `busca_comparacao.js` roda os três algoritmos e mostra cada passo:

| Algoritmo | Critério de escolha | Caminho encontrado | Custo |
|---|---|---|---|
| Busca Gulosa | menor h(n), distância estimada até o destino | Arad → Sibiu → Fagaras → Bucharest | 450 |
| Custo Uniforme | menor g(n), custo acumulado | Arad → Sibiu → Fagaras → Bucharest | 450 |
| A* | menor f(n) = g(n) + h(n) | Arad → Sibiu → Rimnicu Vilcea → Pitesti → Bucharest | **418** |

O A* é o único que encontra o caminho ótimo, porque combina o custo já percorrido com a estimativa do que falta. A explicação linha a linha está em [`explicacao_busca_comparacao.txt`](busca-em-grafos/explicacao_busca_comparacao.txt).

![Execução da comparação entre os algoritmos](docs/busca.png)

## ▶️ Como rodar

**Busca em grafos** (Node.js):

```bash
cd busca-em-grafos
node busca_comparacao.js
```

**Colônia de Formigas** (Python 3):

```bash
cd colonia-de-formigas
python colonia_formigas.py

pip install -r requirements.txt
python colonia_formigas_osrm.py
```

## 🛠️ Tecnologias

JavaScript (Node.js) · Python · OSRM / OpenStreetMap
