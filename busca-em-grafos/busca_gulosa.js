// ============================================================
// Busca Gulosa — Arad para Bucareste
// Inteligência Computacional — IFF
// ============================================================

// ------------------------------------------------------------
// Classe Adjacente
// Representa a conexão direta entre duas cidades
// ------------------------------------------------------------
class Adjacente {
  constructor(vertice, custo) {
    this.vertice = vertice;
    this.custo   = custo;
  }

  getVertice() { return this.vertice; }
  getCusto()   { return this.custo;   }
}

// ------------------------------------------------------------
// Classe Vertice
// Representa cada cidade do mapa
// ------------------------------------------------------------
class Vertice {
  constructor(rotulo, distObj) {
    this.rotulo     = rotulo;
    this.distObj    = distObj;  
    this.visitado   = false;
    this.adjacentes = [];
  }

  getRotulo()              { return this.rotulo;    }
  getDistObj()             { return this.distObj;   }
  isVisitado()             { return this.visitado;  }
  setVisitado(v)           { this.visitado = v;     }
  getAdjacentes()          { return this.adjacentes; }

  adicionaAdjacente(adjacente) {
    this.adjacentes.push(adjacente);
  }

  exibeAdjacentes() {
    this.adjacentes.forEach((adj, i) => {
      console.log(
        `  ${i} - ${adj.getVertice().getRotulo()} - ${adj.getVertice().getDistObj()}`
      );
    });
  }
}

// ------------------------------------------------------------
// Classe Grafo
// Monta o mapa completo das cidades com suas conexões
// ------------------------------------------------------------
class Grafo {
  constructor() {
    // Cidades com distância em linha reta para Bucareste (heurística)
    this.arad      = new Vertice("Arad",           366);
    this.zerind    = new Vertice("Zerind",         374);
    this.oradea    = new Vertice("Oradea",         380);
    this.sibiu     = new Vertice("Sibiu",          253);
    this.timisoara = new Vertice("Timisoara",      329);
    this.lugoj     = new Vertice("Lugoj",          244);
    this.mehadia   = new Vertice("Mehadia",        241);
    this.dobreta   = new Vertice("Dobreta",        242);
    this.craiova   = new Vertice("Craiova",        160);
    this.rimnicu   = new Vertice("Rimnicu Vilcea", 193);
    this.fagaras   = new Vertice("Fagaras",        178);
    this.pitesti   = new Vertice("Pitesti",         98);
    this.bucharest = new Vertice("Bucharest",        0);
    this.giurgiu   = new Vertice("Giurgiu",         77);

    // Conexões — A -> B e B -> A (grafo não-direcionado)
    this.arad.adicionaAdjacente(new Adjacente(this.zerind,     75));
    this.arad.adicionaAdjacente(new Adjacente(this.sibiu,     140));
    this.arad.adicionaAdjacente(new Adjacente(this.timisoara, 118));

    this.zerind.adicionaAdjacente(new Adjacente(this.arad,    75));
    this.zerind.adicionaAdjacente(new Adjacente(this.oradea,  71));

    this.oradea.adicionaAdjacente(new Adjacente(this.zerind,  71));
    this.oradea.adicionaAdjacente(new Adjacente(this.sibiu,  151));

    this.sibiu.adicionaAdjacente(new Adjacente(this.oradea,  151));
    this.sibiu.adicionaAdjacente(new Adjacente(this.arad,    140));
    this.sibiu.adicionaAdjacente(new Adjacente(this.fagaras,  99));
    this.sibiu.adicionaAdjacente(new Adjacente(this.rimnicu,  80));

    this.timisoara.adicionaAdjacente(new Adjacente(this.arad,   118));
    this.timisoara.adicionaAdjacente(new Adjacente(this.lugoj,  111));

    this.lugoj.adicionaAdjacente(new Adjacente(this.timisoara, 111));
    this.lugoj.adicionaAdjacente(new Adjacente(this.mehadia,    70));

    this.mehadia.adicionaAdjacente(new Adjacente(this.lugoj,   70));
    this.mehadia.adicionaAdjacente(new Adjacente(this.dobreta, 75));

    this.dobreta.adicionaAdjacente(new Adjacente(this.mehadia,  75));
    this.dobreta.adicionaAdjacente(new Adjacente(this.craiova, 120));

    this.craiova.adicionaAdjacente(new Adjacente(this.dobreta, 120));
    this.craiova.adicionaAdjacente(new Adjacente(this.rimnicu, 146));
    this.craiova.adicionaAdjacente(new Adjacente(this.pitesti, 138));

    this.rimnicu.adicionaAdjacente(new Adjacente(this.sibiu,    80));
    this.rimnicu.adicionaAdjacente(new Adjacente(this.craiova, 146));
    this.rimnicu.adicionaAdjacente(new Adjacente(this.pitesti,  97));

    this.fagaras.adicionaAdjacente(new Adjacente(this.sibiu,      99));
    this.fagaras.adicionaAdjacente(new Adjacente(this.bucharest, 211));

    this.pitesti.adicionaAdjacente(new Adjacente(this.rimnicu,    97));
    this.pitesti.adicionaAdjacente(new Adjacente(this.craiova,   138));
    this.pitesti.adicionaAdjacente(new Adjacente(this.bucharest, 101));

    this.bucharest.adicionaAdjacente(new Adjacente(this.fagaras, 211));
    this.bucharest.adicionaAdjacente(new Adjacente(this.pitesti, 101));
    this.bucharest.adicionaAdjacente(new Adjacente(this.giurgiu,  90));

    this.giurgiu.adicionaAdjacente(new Adjacente(this.bucharest, 90));
  }
}

// ------------------------------------------------------------
// Classe Gulosa
// Realiza a busca gulosa a partir de um vértice inicial
// ------------------------------------------------------------
class Gulosa {
  constructor(objetivo) {
    this.objetivo   = objetivo;
    this.encontrado = false;
  }

  busca(verticeAtual) {
    // 1. Exibe o vértice atual
    console.log("Atual: " + verticeAtual.getRotulo());

    // 2. Verifica se chegou ao objetivo
    if ( verticeAtual.getRotulo() === this.objetivo.getRotulo() || verticeAtual.getDistObj() === 0) {
      this.encontrado = true;
      console.log("--- Destino encontrado! ---");
      return;
    }

    // 3. Coleta adjacentes não visitados e insere em ordem crescente de distObj
    const adjacentes    = verticeAtual.getAdjacentes();
    const vetorOrdenado = [];

    for (const adj of adjacentes) {
      const v = adj.getVertice();
      if (!v.isVisitado()) {
        v.setVisitado(true);

        // Inserção ordenada por distObj (menor heurística primeiro)
        let inserido = false;
        for (let i = 0; i < vetorOrdenado.length; i++) {
          if (v.getDistObj() < vetorOrdenado[i].getDistObj()) {
            vetorOrdenado.splice(i, 0, v);
            inserido = true;
            break;
          }
        }
        if (!inserido) vetorOrdenado.push(v);
      }
    }

    // 3.3 Exibe o vetor ordenado
    vetorOrdenado.forEach((v, i) => {
      console.log(`  ${i} - ${v.getRotulo()} - ${v.getDistObj()}`);
    });
    console.log("--------");

    // 3.4 Chama recursivamente com o melhor candidato (posição 0)
    if (vetorOrdenado.length > 0) {
      this.busca(vetorOrdenado[0]);
    }
  }
}

// ------------------------------------------------------------
// Main — equivalente ao AradToBucharest.java
// ------------------------------------------------------------
const mapa   = new Grafo();
const gulosa = new Gulosa(mapa.bucharest);

gulosa.busca(mapa.arad);
