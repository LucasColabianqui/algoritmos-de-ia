class Adjacente {
  constructor(vertice, custo) {
    this.vertice = vertice;
    this.custo   = custo;
  }
  getVertice() { return this.vertice; }
  getCusto()   { return this.custo;   }
}

class Vertice {
  constructor(rotulo, distObj) {
    this.rotulo     = rotulo;
    this.distObj    = distObj;
    this.visitado   = false;
    this.adjacentes = [];
  }
  getRotulo()              { return this.rotulo;     }
  getDistObj()             { return this.distObj;    }
  isVisitado()             { return this.visitado;   }
  setVisitado(v)           { this.visitado = v;      }
  getAdjacentes()          { return this.adjacentes; }
  adicionaAdjacente(adj)   { this.adjacentes.push(adj); }
}

class Grafo {
  constructor() {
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

  // Reseta o flag visitado de todas as cidades
  resetVisitados() {
    const cidades = [
      this.arad, this.zerind, this.oradea, this.sibiu,
      this.timisoara, this.lugoj, this.mehadia, this.dobreta,
      this.craiova, this.rimnicu, this.fagaras, this.pitesti,
      this.bucharest, this.giurgiu
    ];
    cidades.forEach(c => c.setVisitado(false));
  }
}

// Critério: menor heurística h(n) — distância em linha reta
// ------------------------------------------------------------
class Gulosa {
  constructor(objetivo) {
    this.objetivo   = objetivo;
    this.encontrado = false;
    this.caminho    = [];
    this.custoTotal = 0;
  }

  busca(verticeAtual, custoAnterior = 0) {
    console.log("  Atual: " + verticeAtual.getRotulo());
    this.caminho.push(verticeAtual.getRotulo());

    if (verticeAtual.getRotulo() === this.objetivo.getRotulo()
        || verticeAtual.getDistObj() === 0) {
      this.encontrado = true;
      this.custoTotal = custoAnterior;
      console.log("  --- Destino encontrado! ---");
      console.log("  Caminho: " + this.caminho.join(" -> "));
      console.log("  Custo total: " + this.custoTotal);
      return;
    }

    const adjacentes    = verticeAtual.getAdjacentes();
    const vetorOrdenado = [];

    for (const adj of adjacentes) {
      const v = adj.getVertice();
      if (!v.isVisitado()) {
        v.setVisitado(true);
        let inserido = false;
        for (let i = 0; i < vetorOrdenado.length; i++) {
          if (v.getDistObj() < vetorOrdenado[i].vertice.getDistObj()) {
            vetorOrdenado.splice(i, 0, { vertice: v, custo: adj.getCusto() });
            inserido = true;
            break;
          }
        }
        if (!inserido) vetorOrdenado.push({ vertice: v, custo: adj.getCusto() });
      }
    }

    vetorOrdenado.forEach((item, i) => {
      console.log("    " + i + " - " + item.vertice.getRotulo()
                + " | h(n)=" + item.vertice.getDistObj());
    });
    console.log("  --------");

    if (vetorOrdenado.length > 0) {
      const proximoVertice = vetorOrdenado[0].vertice;
      const custoDaAresta = vetorOrdenado[0].custo;
      this.busca(proximoVertice, custoAnterior + custoDaAresta);
    }
  }
}

// Busca em Largura (custo uniforme)
// Critério: menor custo real g(n) — distância de estrada
// ------------------------------------------------------------
class Largura {
  constructor(objetivo) {
    this.objetivo   = objetivo;
    this.encontrado = false;
  }

  busca(verticeInicial) {
    // Fila de prioridade: { vertice, custoAcumulado, caminho }
    const fila = [{ vertice: verticeInicial, g: 0, caminho: [verticeInicial.getRotulo()] }];
    verticeInicial.setVisitado(true);

    while (fila.length > 0) {
      // Ordena pela menor distância real acumulada g(n)
      fila.sort((a, b) => a.g - b.g);
      const atual = fila.shift();

      console.log("  Atual: " + atual.vertice.getRotulo()
                + " | g(n)=" + atual.g
                + " | caminho: " + atual.caminho.join(" -> "));

      if (atual.vertice.getRotulo() === this.objetivo.getRotulo()) {
        this.encontrado = true;
        console.log("  --- Destino encontrado! ---");
        console.log("  Caminho: " + atual.caminho.join(" -> "));
        console.log("  Custo total: " + atual.g);
        return;
      }

      for (const adj of atual.vertice.getAdjacentes()) {
        const v = adj.getVertice();
        if (!v.isVisitado()) {
          v.setVisitado(true);
          fila.push({
            vertice: v,
            g: atual.g + adj.getCusto(),
            caminho: [...atual.caminho, v.getRotulo()]
          });
        }
      }
    }
  }
}

// Busca A*
// Critério: menor f(n) = g(n) + h(n)
// g(n) = custo real percorrido
// h(n) = heurística (distância em linha reta)
// ------------------------------------------------------------
class AEstrela {
  constructor(objetivo) {
    this.objetivo   = objetivo;
    this.encontrado = false;
  }

  busca(verticeInicial) {
    // Fila de prioridade: { vertice, g, f, caminho }
    const fila = [{
      vertice: verticeInicial,
      g: 0,
      f: verticeInicial.getDistObj(),
      caminho: [verticeInicial.getRotulo()]
    }];
    verticeInicial.setVisitado(true);

    while (fila.length > 0) {
      // Ordena pelo menor f(n) = g(n) + h(n)
      fila.sort((a, b) => a.f - b.f);
      const atual = fila.shift();

      console.log("  Atual: " + atual.vertice.getRotulo()
                + " | g(n)=" + atual.g
                + " | h(n)=" + atual.vertice.getDistObj()
                + " | f(n)=" + atual.f
                + " | caminho: " + atual.caminho.join(" -> "));

      if (atual.vertice.getRotulo() === this.objetivo.getRotulo()) {
        this.encontrado = true;
        console.log("  --- Destino encontrado! ---");
        console.log("  Caminho: " + atual.caminho.join(" -> "));
        console.log("  Custo total: " + atual.g);
        return;
      }

      for (const adj of atual.vertice.getAdjacentes()) {
        const v = adj.getVertice();
        if (!v.isVisitado()) {
          v.setVisitado(true);
          const g = atual.g + adj.getCusto();
          const f = g + v.getDistObj();
          fila.push({
            vertice: v,
            g: g,
            f: f,
            caminho: [...atual.caminho, v.getRotulo()]
          });
        }
      }
    }
  }
}

// Main — Comparação entre os três métodos
// ------------------------------------------------------------
const mapa = new Grafo();

console.log("=".repeat(60));
console.log(" BUSCA GULOSA — critério: menor h(n)");
console.log("=".repeat(60));
const gulosa = new Gulosa(mapa.bucharest);
gulosa.busca(mapa.arad);

mapa.resetVisitados();

console.log("\n" + "=".repeat(60));
console.log(" BUSCA EM LARGURA — critério: menor g(n)");
console.log("=".repeat(60));
const largura = new Largura(mapa.bucharest);
largura.busca(mapa.arad);

mapa.resetVisitados();

console.log("\n" + "=".repeat(60));
console.log(" BUSCA A* — critério: menor f(n) = g(n) + h(n)");
console.log("=".repeat(60));
const aestrela = new AEstrela(mapa.bucharest);
aestrela.busca(mapa.arad);