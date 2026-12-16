#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif do ARA 110 com PIL.
Reflete a UI real: preto, amarelo neon, grade de cartões, números
grandes e playground com console."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
FONTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTE_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONTE_M = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
AMARELO = (250, 204, 21)

def f(tam, bold=False, mono=False):
    return ImageFont.truetype(FONTE_M if mono else (FONTE_B if bold else FONTE), tam)

def fundo(d, w, h):
    d.rectangle([0, 0, w, h], fill=(8, 8, 8))
    d.ellipse([w - 380, -300, w + 200, 280], fill=(64, 52, 6))

def vidro(d, caixa, raio=24):
    d.rounded_rectangle(caixa, radius=raio, fill=(24, 24, 24), outline=(90, 90, 90), width=2)

def pilula(d, x, y, texto):
    larg = 18 + int(d.textlength(texto, font=f(17)))
    d.rounded_rectangle([x, y, x + larg, y + 36], radius=18, fill=(40, 36, 8), outline=AMARELO)
    d.text((x + 14, y + 7), texto, font=f(17), fill=(254, 249, 195))
    return x + larg + 10

def print_png():
    w, h = 1280, 800
    img = Image.new("RGB", (w, h)); d = ImageDraw.Draw(img)
    fundo(d, w, h)
    x = pilula(d, 56, 44, "ARA 110 · 127.0.0.1:1100")
    pilula(d, x, 44, "Fundamentos & Aprendizado")
    d.rounded_rectangle([56, 104, 168, 186], radius=18, fill=AMARELO)
    d.text((78, 116), "JS", font=f(58, True), fill=(17, 17, 17))
    d.text((192, 116), "JavaScript Essencial", font=f(52, True), fill=(250, 250, 250))
    d.text((58, 200), "Variáveis, funções e DOM para dar vida às páginas.", font=f(24), fill=(212, 212, 216))
    for i, (num, rot) in enumerate([("6", "LIÇÕES"), ("160", "MINUTOS"), ("8", "PASSOS"), ("5", "VARIÁVEIS")]):
        cx = 56 + i * 296
        vidro(d, [cx, 252, cx + 272, 392])
        d.text((cx + 26, 272), num, font=f(64, True), fill=AMARELO)
        d.text((cx + 28, 348), rot, font=f(16), fill=(163, 163, 163))
    # playground
    vidro(d, [56, 420, 620, 748], 28)
    d.text((92, 446), "Playground", font=f(30, True), fill=(250, 250, 250))
    for i, (rot, val) in enumerate([("const nome =", '"Ana"'), ("let idade =", "17"),
                                    ("calcula(a, b)", "soma — a + b")]):
        y = 500 + i * 66
        d.text((92, y), rot, font=f(18), fill=(254, 249, 195))
        d.rounded_rectangle([92, y + 26, 584, y + 58], radius=12, fill=(17, 17, 17), outline=(80, 80, 80))
        d.text((108, y + 31), val, font=f(18, mono=True), fill=(250, 250, 250))
    d.rounded_rectangle([92, 706, 330, 748], radius=21, fill=AMARELO)
    d.text((122, 714), "▶ Executar passos", font=f(18, True), fill=(17, 17, 17))
    # console
    vidro(d, [644, 420, 1224, 748], 28)
    d.text((680, 446), "Console", font=f(30, True), fill=(250, 250, 250))
    linhas = [('const nome = "Ana";', "nome: string = Ana"),
              ("let idade = 17;", "idade: number = 17"),
              ("function soma(a, b) { return a + b; }", "função soma pronta"),
              ("let anoQueVem = soma(17, 1);", "→ 18 (number)"),
              ("console.log(`Olá, {nome}!`);", "Olá, Ana! Ano que vem: 18"),
              ('document.querySelector("#titulo")', "#titulo: Bem-vinda, Ana!")]
    y = 500
    for codigo, saida in linhas:
        d.text((680, y), codigo, font=f(16, mono=True), fill=(250, 250, 250))
        d.text((696, y + 20), saida, font=f(16, mono=True), fill=(253, 224, 71))
        y += 42
    img.save(ASSETS / "print.png")

def demo_gif():
    w, h = 880, 540
    linhas = [('const nome = "Ana";', "nome: string = Ana"),
              ("let idade = 17;", "idade: number = 17"),
              ("function soma(a, b) { return a + b; }", "função soma pronta (2 parâmetros)"),
              ("let anoQueVem = soma(idade, 1);", "→ 18 (number)"),
              ("console.log(`Olá, {nome}!`);", "Olá, Ana! Ano que vem você faz 18."),
              ('document.querySelector("#titulo").textContent', "Bem-vinda, Ana!")]
    quadros = []
    for i in range(len(linhas) + 3):
        img = Image.new("RGB", (w, h)); d = ImageDraw.Draw(img)
        fundo(d, w, h)
        d.rounded_rectangle([40, 34, 128, 100], radius=14, fill=AMARELO)
        d.text((56, 44), "JS", font=f(44, True), fill=(17, 17, 17))
        d.text((148, 48), "Playground ao vivo", font=f(34, True), fill=(250, 250, 250))
        vidro(d, [40, 128, 840, 500], 24)
        y = 158
        for codigo, saida in linhas[:max(0, i - 1)]:
            d.text((72, y), codigo, font=f(19, mono=True), fill=(250, 250, 250))
            d.text((92, y + 25), saida, font=f(19, mono=True), fill=(253, 224, 71))
            y += 56
        quadros.append(img)
    quadros += [quadros[-1]] * 5
    quadros[0].save(ASSETS / "demo.gif", save_all=True, append_images=quadros[1:],
                    duration=520, loop=0)

if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    print_png(); demo_gif()
    print("assets gerados: print.png, demo.gif")
