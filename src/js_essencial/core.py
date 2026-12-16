"""Núcleo do ARA 110 JavaScript Essencial.

Um playground SIMULADO e seguro: os passos são dados estruturados
(variável, função, chamada, console, DOM, lista) executados por um
interpretador pequeno em Python. Nada de eval, nada de código
arbitrário — o aluno vê o comportamento do JavaScript (tipos,
const que não reatribui, template literal, divisão por zero virando
Infinity) sem executar código de verdade.
"""
import math
import re

VERSAO = "1.0.0"
DATA_REFERENCIA = "2026-12-16"


class ErroJS(Exception):
    """Erro didático, com cara de erro de JavaScript."""


_NOME = re.compile(r"^[A-Za-z_$][A-Za-z0-9_$]*$")


def tipo_js(valor):
    """O typeof do JavaScript para os valores do playground."""
    if isinstance(valor, bool):
        return "boolean"
    if isinstance(valor, (int, float)):
        return "number"
    if isinstance(valor, str):
        return "string"
    if isinstance(valor, list):
        return "array"  # em JS, typeof [] === "object"; aqui mostramos a intenção
    if isinstance(valor, dict):
        return "object"
    if valor is None:
        return "null"  # typeof null === "object" é a pegadinha clássica
    return "undefined"


def formatar(valor):
    """Como o console.log mostraria o valor."""
    if isinstance(valor, bool):
        return "true" if valor else "false"
    if valor is None:
        return "null"
    if isinstance(valor, float):
        if math.isinf(valor):
            return "Infinity" if valor > 0 else "-Infinity"
        if math.isnan(valor):
            return "NaN"
        if valor == int(valor):
            return str(int(valor))
    if isinstance(valor, list):
        return "[" + ", ".join(formatar(v) for v in valor) + "]"
    if isinstance(valor, dict):
        return "{ " + ", ".join(f"{k}: {formatar(v)}" for k, v in valor.items()) + " }"
    return str(valor)


def _literal(valor):
    if isinstance(valor, str):
        return f'"{valor}"'
    return formatar(valor)


OPERACOES = {
    "soma": ("a + b", lambda a, b: a + b),
    "subtrai": ("a - b", lambda a, b: a - b),
    "multiplica": ("a * b", lambda a, b: a * b),
    "divide": ("a / b", lambda a, b: _dividir(a, b)),
    "concatena": ("a + b", lambda a, b: formatar(a) + formatar(b)),
    "maior": ("a > b ? a : b", lambda a, b: a if a > b else b),
    "modelo": ("`Olá, ${a}!`", lambda a, b=None: f"Olá, {formatar(a)}!"),
    "dobra": ("a * 2", lambda a, b=None: a * 2),
    "quadrado": ("a * a", lambda a, b=None: a * a),
}


def _dividir(a, b):
    if b == 0:
        if a == 0:
            return float("nan")
        return float("inf") if a > 0 else float("-inf")
    return a / b


def _validar_nome(nome, o_que="variável"):
    if not isinstance(nome, str) or not _NOME.match(nome):
        raise ErroJS(f"nome de {o_que} inválido: {nome!r} (use letras, dígitos, _ ou $)")
    return nome


def _resolver(valor, variaveis):
    """Argumento pode ser valor direto ou {"var": "nome"}."""
    if isinstance(valor, dict) and set(valor) == {"var"}:
        nome = valor["var"]
        if nome not in variaveis:
            raise ErroJS(f"ReferenceError: {nome} não foi declarada")
        return variaveis[nome]["valor"]
    return valor


def _modelo(texto, variaveis):
    """Template literal simplificado: {nome} vira o valor da variável."""
    def troca(m):
        nome = m.group(1)
        if nome not in variaveis:
            raise ErroJS(f"ReferenceError: {nome} não foi declarada")
        return formatar(variaveis[nome]["valor"])
    return re.sub(r"\{([A-Za-z_$][A-Za-z0-9_$]*)\}", troca, str(texto))


def executar_passos(passos):
    """Executa a lista de passos e devolve trace, variáveis, funções e DOM."""
    if not isinstance(passos, list) or not passos:
        raise ErroJS("passos precisa ser uma lista não vazia")
    if len(passos) > 100:
        raise ErroJS("playground aceita no máximo 100 passos por vez")
    variaveis, funcoes, dom, trace = {}, {}, {}, []

    def registrar(codigo, saida):
        trace.append({"passo": len(trace) + 1, "codigo": codigo, "saida": saida})

    for passo in passos:
        if not isinstance(passo, dict):
            raise ErroJS("cada passo precisa ser um objeto JSON")
        tipo = passo.get("tipo")
        if tipo == "variavel":
            nome = _validar_nome(passo.get("nome"))
            if nome in variaveis:
                raise ErroJS(f"SyntaxError: {nome} já foi declarada (use reatribuir)")
            valor = _resolver(passo.get("valor"), variaveis)
            constante = bool(passo.get("constante"))
            variaveis[nome] = {"valor": valor, "tipo": tipo_js(valor), "constante": constante}
            palavra = "const" if constante else "let"
            registrar(f"{palavra} {nome} = {_literal(valor)};",
                      f"{nome}: {tipo_js(valor)} = {formatar(valor)}")
        elif tipo == "reatribuir":
            nome = _validar_nome(passo.get("nome"))
            if nome not in variaveis:
                raise ErroJS(f"ReferenceError: {nome} não foi declarada")
            if variaveis[nome]["constante"]:
                raise ErroJS(f"TypeError: Assignment to constant variable ({nome} é const)")
            valor = _resolver(passo.get("valor"), variaveis)
            variaveis[nome] = {"valor": valor, "tipo": tipo_js(valor), "constante": False}
            registrar(f"{nome} = {_literal(valor)};",
                      f"{nome}: {tipo_js(valor)} = {formatar(valor)}")
        elif tipo == "funcao":
            nome = _validar_nome(passo.get("nome"), "função")
            operacao = passo.get("operacao")
            if operacao not in OPERACOES:
                raise ErroJS(f"operação desconhecida: {operacao!r} "
                             f"(opções: {', '.join(sorted(OPERACOES))})")
            parametros = passo.get("parametros") or ["a", "b"]
            parametros = [_validar_nome(p, "parâmetro") for p in parametros]
            funcoes[nome] = {"parametros": parametros, "operacao": operacao}
            corpo = OPERACOES[operacao][0]
            registrar(f"function {nome}({', '.join(parametros)}) {{ return {corpo}; }}",
                      f"função {nome} pronta ({len(parametros)} parâmetro(s))")
        elif tipo == "chamada":
            nome = passo.get("funcao")
            if nome not in funcoes:
                raise ErroJS(f"ReferenceError: função {nome!r} não foi declarada")
            fn = funcoes[nome]
            argumentos = [_resolver(a, variaveis) for a in (passo.get("argumentos") or [])]
            if len(argumentos) != len(fn["parametros"]):
                raise ErroJS(f"{nome} espera {len(fn['parametros'])} argumento(s), "
                             f"recebeu {len(argumentos)}")
            try:
                resultado = OPERACOES[fn["operacao"]][1](*argumentos)
            except TypeError:
                raise ErroJS(f"TypeError: {nome} não conseguiu operar "
                             f"{[tipo_js(a) for a in argumentos]}")
            codigo = f"{nome}({', '.join(_literal(a) for a in argumentos)})"
            guardar = passo.get("guardar_em")
            if guardar:
                guardar = _validar_nome(guardar)
                variaveis[guardar] = {"valor": resultado, "tipo": tipo_js(resultado),
                                      "constante": False}
                codigo = f"let {guardar} = {codigo};"
            registrar(codigo, f"→ {formatar(resultado)} ({tipo_js(resultado)})")
        elif tipo == "console":
            texto = _modelo(passo.get("modelo", ""), variaveis)
            registrar(f'console.log(`{passo.get("modelo", "")}`);', texto)
        elif tipo == "dom":
            elemento = str(passo.get("elemento") or "#titulo")
            if not re.match(r"^[#.][\w-]+$", elemento):
                raise ErroJS(f"seletor de elemento inválido: {elemento!r} (ex.: #titulo)")
            propriedade = passo.get("propriedade") or "textContent"
            if propriedade not in ("textContent", "className"):
                raise ErroJS("propriedade do DOM: use textContent ou className")
            valor = _modelo(passo.get("modelo", passo.get("valor", "")), variaveis)
            dom[elemento] = {propriedade: valor}
            registrar(f'document.querySelector("{elemento}").{propriedade} = "{valor}";',
                      f"{elemento} agora mostra: {valor}")
        elif tipo == "lista":
            nome = _validar_nome(passo.get("nome"))
            if nome not in variaveis or not isinstance(variaveis[nome]["valor"], list):
                raise ErroJS(f"{nome} não é uma lista declarada")
            metodo = passo.get("metodo")
            itens = variaveis[nome]["valor"]
            if metodo == "push":
                itens = itens + [_resolver(passo.get("valor"), variaveis)]
                codigo = f"{nome}.push({_literal(passo.get('valor'))});"
            elif metodo == "map-dobra":
                itens = [v * 2 if isinstance(v, (int, float)) and not isinstance(v, bool) else v
                         for v in itens]
                codigo = f"{nome} = {nome}.map(n => n * 2);"
            elif metodo == "filter-pares":
                itens = [v for v in itens if isinstance(v, int) and v % 2 == 0]
                codigo = f"{nome} = {nome}.filter(n => n % 2 === 0);"
            elif metodo == "reduce-soma":
                total = sum(v for v in itens if isinstance(v, (int, float))
                            and not isinstance(v, bool))
                guardar = _validar_nome(passo.get("guardar_em") or "total")
                variaveis[guardar] = {"valor": total, "tipo": "number", "constante": False}
                registrar(f"let {guardar} = {nome}.reduce((s, n) => s + n, 0);",
                          f"{guardar} = {formatar(total)}")
                continue
            else:
                raise ErroJS(f"método de lista desconhecido: {metodo!r} "
                             "(push, map-dobra, filter-pares, reduce-soma)")
            variaveis[nome] = {"valor": itens, "tipo": "array",
                               "constante": variaveis[nome]["constante"]}
            registrar(codigo, f"{nome} = {formatar(itens)}")
        else:
            raise ErroJS(f"tipo de passo desconhecido: {tipo!r} "
                         "(variavel, reatribuir, funcao, chamada, console, dom, lista)")

    return {
        "trace": trace,
        "variaveis": variaveis,
        "funcoes": sorted(funcoes),
        "dom": dom,
        "total_passos": len(trace),
    }


LICOES = [
    {"titulo": "Variáveis com let e const", "minutos": 20, "nivel": "começo",
     "resumo": "Guardar valores com nome; const não reatribui."},
    {"titulo": "Tipos sem medo", "minutos": 20, "nivel": "começo",
     "resumo": "number, string, boolean, array, object — e o typeof."},
    {"titulo": "Funções que devolvem", "minutos": 30, "nivel": "base",
     "resumo": "Parâmetros, return e reutilizar sem copiar."},
    {"titulo": "Listas com map e filter", "minutos": 30, "nivel": "base",
     "resumo": "Transformar e filtrar sem laço manual."},
    {"titulo": "DOM: mudar a página", "minutos": 35, "nivel": "base",
     "resumo": "querySelector e textContent para dar vida ao HTML."},
    {"titulo": "Eventos e cliques", "minutos": 25, "nivel": "capricho",
     "resumo": "addEventListener: a página responde a você."},
]

PASSOS_DEMO = [
    {"tipo": "variavel", "nome": "nome", "valor": "Ana", "constante": True},
    {"tipo": "variavel", "nome": "idade", "valor": 17},
    {"tipo": "funcao", "nome": "soma", "parametros": ["a", "b"], "operacao": "soma"},
    {"tipo": "chamada", "funcao": "soma", "argumentos": [{"var": "idade"}, 1],
     "guardar_em": "anoQueVem"},
    {"tipo": "console", "modelo": "Olá, {nome}! Ano que vem você faz {anoQueVem}."},
    {"tipo": "variavel", "nome": "notas", "valor": [7, 8, 9]},
    {"tipo": "lista", "nome": "notas", "metodo": "reduce-soma", "guardar_em": "totalNotas"},
    {"tipo": "dom", "elemento": "#titulo", "propriedade": "textContent",
     "modelo": "Bem-vinda, {nome}!"},
]


def demo():
    resultado = executar_passos(PASSOS_DEMO)
    return {
        "agente": "ara110", "nome": "JavaScript Essencial",
        "data_referencia": DATA_REFERENCIA, "simulacao_local": True,
        "passos": PASSOS_DEMO, "resultado": resultado,
        "licoes": LICOES,
        "total_minutos": sum(l["minutos"] for l in LICOES),
    }


def relatorio_demo(d=None):
    d = d or demo()
    linhas = [
        f"ARA 110 · JavaScript Essencial — demo offline (referência {d['data_referencia']})",
        "Playground simulado (sem eval): cada passo mostra o código e a saída.",
        "",
    ]
    for t in d["resultado"]["trace"]:
        linhas.append(f"  {t['passo']}. {t['codigo']}")
        linhas.append(f"     {t['saida']}")
    linhas += ["", f"Variáveis no fim: {len(d['resultado']['variaveis'])} · "
               f"funções: {', '.join(d['resultado']['funcoes'])} · "
               f"DOM: {d['resultado']['dom']}",
               f"Trilha: {len(d['licoes'])} lições, {d['total_minutos']} minutos."]
    linhas += [f"  {i}. {l['titulo']} ({l['minutos']} min, {l['nivel']}) — {l['resumo']}"
               for i, l in enumerate(d["licoes"], 1)]
    return "\n".join(linhas) + "\n"


def grafico_svg():
    """SVG determinístico: minutos por lição, preto e amarelo neon."""
    largura, altura, base, topo = 880, 460, 390, 90
    maximo = max(l["minutos"] for l in LICOES)
    passo = (largura - 120) / len(LICOES)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" '
        f'viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" rx="24" fill="#0a0a0a"/>',
        '<text x="48" y="50" font-family="sans-serif" font-size="26" font-weight="bold" '
        'fill="#facc15">JavaScript Essencial — minutos por lição</text>',
        f'<text x="48" y="78" font-family="sans-serif" font-size="15" fill="#d4d4d8">'
        f'{len(LICOES)} lições · {sum(l["minutos"] for l in LICOES)} minutos · '
        'variáveis, funções e DOM</text>',
        f'<line x1="56" y1="{base}" x2="{largura - 40}" y2="{base}" stroke="#facc15" stroke-width="2"/>',
    ]
    for i, licao in enumerate(LICOES):
        h = round((base - topo) * licao["minutos"] / maximo)
        x = round(70 + i * passo)
        cor = "#facc15" if i % 2 == 0 else "#eab308"
        partes.append(f'<rect x="{x}" y="{base - h}" width="72" height="{h}" rx="12" fill="{cor}"/>')
        partes.append(f'<text x="{x + 36}" y="{base - h - 10}" text-anchor="middle" '
                      f'font-size="20" font-weight="bold" fill="#fef9c3">{licao["minutos"]}</text>')
        partes.append(f'<text x="{x + 36}" y="{base + 24}" text-anchor="middle" '
                      f'font-size="12" fill="#d4d4d8">{licao["titulo"].split()[0]}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
