![ARA 110 JavaScript Essencial em ação](assets/demo.gif)

# ARA 110 · JavaScript Essencial

<img src="assets/logo.svg" width="96" alt="Logo do ARA 110">

**Variáveis, funções e DOM para dar vida às páginas — com um playground seguro para experimentar.**

Parte da família ARA de agentes locais e privados. O 110 roda só na sua
máquina (`127.0.0.1:1100`), sem CDN, sem telemetria e sem dependências:
Python 3 só com biblioteca padrão.

![Interface do ARA 110](assets/print.png)

## O que ele faz

- **Playground simulado, sem `eval`**: os passos são dados estruturados
  (variável, reatribuir, função, chamada, console, DOM, lista) executados
  por um interpretador pequeno. Você vê o comportamento do JavaScript —
  tipos, `const` que não reatribui, template literal, divisão por zero
  virando `Infinity`, erros `ReferenceError`/`TypeError` didáticos —
  sem executar código arbitrário.
- **Trace passo a passo**: cada passo mostra o código JavaScript
  equivalente e a saída, como um console comentado.
- **DOM de mentirinha**: `querySelector("#titulo").textContent = ...`
  muda a prévia na página, para entender o efeito antes do navegador.
- **Listas**: `push`, `map` (dobrar), `filter` (pares) e `reduce` (soma).
- **Trilha de 6 lições** (160 min): variáveis, tipos, funções, listas,
  DOM e eventos.

## Exemplo conferido (demo offline)

Saída real de `./bin/ara110 demo` (dados fixos, referência 2026-12-16):

```text
ARA 110 · JavaScript Essencial — demo offline (referência 2026-12-16)
Playground simulado (sem eval): cada passo mostra o código e a saída.

  1. const nome = "Ana";
     nome: string = Ana
  2. let idade = 17;
     idade: number = 17
  3. function soma(a, b) { return a + b; }
     função soma pronta (2 parâmetro(s))
  4. let anoQueVem = soma(17, 1);
     → 18 (number)
  5. console.log(`Olá, {nome}! Ano que vem você faz {anoQueVem}.`);
     Olá, Ana! Ano que vem você faz 18.
  6. let notas = [7, 8, 9];
     notas: array = [7, 8, 9]
  7. let totalNotas = notas.reduce((s, n) => s + n, 0);
     totalNotas = 24
  8. document.querySelector("#titulo").textContent = "Bem-vinda, Ana!";
     #titulo agora mostra: Bem-vinda, Ana!

Variáveis no fim: 5 · funções: soma · DOM: {'#titulo': {'textContent': 'Bem-vinda, Ana!'}}
Trilha: 6 lições, 160 minutos.
```

![Minutos por lição](assets/grafico.svg)

## Como rodar

Requer Python 3.10+. Nada para instalar.

```sh
./bin/ara110 demo                               # demonstração offline
./bin/ara110 executar exemplo/playground.json   # executa os passos do arquivo
./bin/ara110 grafico assets/grafico.svg         # regenera o gráfico
./bin/ara110 serve                              # http://127.0.0.1:1100/
make check                                      # testes + gráfico byte a byte
```

Os passos do `executar` são um JSON com a lista `passos` — veja
[`exemplo/playground.json`](exemplo/playground.json). Tipos de passo:
`variavel`, `reatribuir`, `funcao` (operações: soma, subtrai,
multiplica, divide, concatena, maior, modelo, dobra, quadrado),
`chamada`, `console`, `dom` e `lista`.

## API local

| Rota | O que faz |
| --- | --- |
| `GET /api/health` | `{"ok":true,"agente":"ara110","porta":1100,...}` |
| `GET /api/demo` | demo determinística completa em JSON |
| `POST /api/executar` | corpo `{"passos":[...]}`; devolve trace, variáveis, funções e DOM |

## Testes

```sh
python3 -m unittest discover -s tests -v   # 10 testes: núcleo e servidor
```

## Privacidade

Tudo local: o servidor escuta só em `127.0.0.1:1100`, nenhuma fonte,
imagem ou script vem da rede, e o playground nunca executa código
arbitrário — é uma simulação com passos estruturados.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
