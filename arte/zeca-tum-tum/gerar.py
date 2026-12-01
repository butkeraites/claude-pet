"""Gera a skin do Zeca Tum-Tum e sua prévia a partir da arte em pixels (Pillow)."""

import json
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parents[2]
ID = "zeca-tum-tum"
CELULA = 48
AMEIXA = "#502039"
MORANGO = "#ee405c"
CEREJA = "#b52a50"
CORAL = "#ff8290"
LUZ = "#ffe1bf"
OURO = "#ffc865"
FITA = "#ec813a"

# Cada linha descreve onde começa a metade esquerda. No topo, a segunda
# coordenada abre a fenda entre os dois gomos. A outra metade é espelhada.
GOMOS = [(6, 10), (4, 12), (3, 13), (2, 14), (1, 15)]
BORDAS = [1, 0, 0, 0, 0, 0, 0, 1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]


def corpo(expressao, olhar):
    mascara = Image.new("L", (34, 30))
    linhas = ImageDraw.Draw(mascara)
    for y, (inicio, fim) in enumerate(GOMOS, 1):
        linhas.line((inicio + 1, y, fim + 1, y), fill=255)
        linhas.line((32 - fim, y, 32 - inicio, y), fill=255)
    for y, inicio in enumerate(BORDAS, len(GOMOS) + 1):
        linhas.line((inicio + 1, y, 32 - inicio, y), fill=255)

    img = Image.new("RGBA", mascara.size)
    img.paste(AMEIXA, mask=mascara)
    interior = mascara.filter(ImageFilter.MinFilter(3))
    img.paste(CEREJA, mask=interior)
    luz = ImageChops.offset(interior, -1, -2)
    img.paste(MORANGO, mask=ImageChops.darker(interior, luz))
    d = ImageDraw.Draw(img)
    d.line([(3, 9), (3, 7), (6, 4), (9, 4)], fill=CORAL, width=2)
    d.line([(6, 4), (8, 4)], fill=LUZ)
    for x in (4, 25):
        d.rounded_rectangle((x, 14, x + 4, 16), radius=1, fill=CORAL)
    for x in (8 + olhar, 21 + olhar):
        if expressao == "sorriso":
            d.line([(x, 13), (x + 2, 11), (x + 4, 13)], fill=AMEIXA, width=2)
        elif expressao in ("sono", "pisca"):
            d.line([(x, 13), (x + 1, 14), (x + 3, 14), (x + 4, 13)], fill=AMEIXA)
        else:
            d.rounded_rectangle((x, 10, x + 3, 14), radius=1, fill=AMEIXA)
            d.point((x + 1, 11), fill="#fff1d8")
    if expressao == "sorriso":
        d.rounded_rectangle((14, 15, 19, 18), radius=1, fill=AMEIXA)
        d.line((16, 17, 18, 17), fill=CORAL)
    elif expressao in ("chama", "bocejo"):
        d.ellipse((15, 15, 18, 18), fill=AMEIXA)
    else:
        d.line([(14, 16), (15, 17), (17, 17), (18, 16)], fill=AMEIXA, width=2)
    return img


# A copa, a fita laranja e a aba seguem a mesma inclinação.
CHAPEU = (
    "....xxx........",
    "...xlllxxx.....",
    "...xllggggxx...",
    "..xxffggggggx..",
    ".xggxfffggggx..",
    "xgggggxffffx...",
    ".xxxgggggggxxx.",
    "....xxxgggggggx",
    ".......xxxxgggx",
    "...........xxx.",
)


def chapeu():
    img = Image.new("RGBA", (15, 10))
    desenho = ImageDraw.Draw(img)
    tintas = {"x": AMEIXA, "l": LUZ, "g": OURO, "f": FITA}
    for y, linha in enumerate(CHAPEU):
        for x, pixel in enumerate(linha):
            if pixel in tintas:
                desenho.point((x, y), fill=tintas[pixel])
    return img


CHAPEU_PRONTO = chapeu()


def pose(
    expressao="normal", *, largura=0, altura=0, salto=0, aba=0, olhar=0, brilho=False
):
    """A ponta do coração cresce a partir dos pés. A aba pode atrasar no pouso."""
    img = Image.new("RGBA", (CELULA, CELULA))
    d = ImageDraw.Draw(img)
    base = 44 - salto
    afastamento = min(3, salto // 2)
    for x in (15 - afastamento, 25 + afastamento):
        raiz = 21 if x < 24 else 26
        d.line((raiz, base - 7, x + 3, base - 3), fill=AMEIXA, width=2)
        d.rounded_rectangle((x, base - 4, x + 7, base), radius=2, fill=AMEIXA)
        d.line((x + 2, base - 3, x + 4, base - 3), fill="#a64762")
    tamanho = (34 + largura, 30 + altura)
    x = (CELULA - tamanho[0]) // 2
    y = base - tamanho[1] - 1
    img.alpha_composite(
        corpo(expressao, olhar).resize(tamanho, Image.Resampling.NEAREST), (x, y)
    )
    img.alpha_composite(CHAPEU_PRONTO, (x + tamanho[0] - 15, max(3, y - 1 + aba)))
    if brilho:
        d.line((4, 5, 4, 9), fill=OURO)
        d.line((2, 7, 6, 7), fill=OURO)
        d.point((8, 4), fill=LUZ)
    # Filete de rosa queimado para o contorno continuar visível em mesas escuras.
    alfa = img.getchannel("A")
    anel = Image.new("L", img.size)
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        anel = ImageChops.lighter(anel, ImageChops.offset(alfa, dx, dy))
    final = Image.new("RGBA", img.size)
    final.paste("#ad7084", mask=anel)
    final.alpha_composite(img)
    return final


def pulo(alturas, *, festa=False):
    quadros = [(pose(largura=1, altura=-1), 90)]
    expressao = "sorriso" if festa else "chama"
    pico = max(alturas)
    topo = alturas.index(pico)
    for i, h in enumerate(alturas):
        # Ao descer, o chapéu ainda está subindo. Ele só cai depois dos pés.
        aba = -max(0, h - 4)
        if festa and i > topo:
            aba = -(pico - h) * 2
        quadros.append((pose(expressao, salto=h, brilho=festa and h >= 5, aba=aba), 80))
    if festa:
        quadros.extend(
            [
                (pose(expressao, aba=-min(11, pico * 2)), 130),
                (pose(expressao, altura=-2, aba=-8), 90),
                (pose(expressao, altura=-1, aba=-5), 80),
            ]
        )
    else:
        quadros.append((pose(expressao, altura=-1), 90))
    quadros.extend([(pose(altura=-1, aba=-2), 80), (pose(), 140)])
    return quadros


def animacoes():
    parado = pose()
    atento = pose("chama")
    pulso = pose(largura=2, altura=1)
    piscada = pose("pisca")
    feliz = pose("sorriso")
    quase_dormindo = pose("sono", largura=3, altura=-5, aba=3)
    deitado = pose("sono", largura=4, altura=-6, aba=4)
    sonolento = pose("bocejo", largura=2, altura=-3, aba=2)
    aceno = [(parado, 170), (pose("pisca", altura=-2, aba=1), 180), (parado, 220)]
    chamada = pulo([2, 3, 1])
    return {
        "idle": [(parado, 420), (piscada, 110), (parado, 330)],
        "working": [
            (parado, 200),
            (pulso, 100),
            (parado, 120),
            (pose(altura=1), 110),
            (parado, 480),
        ],
        "thinking": [(pose(olhar=-1), 300), (parado, 140), (pose(olhar=1), 330)],
        "alert": [(atento, 180)] + chamada + chamada + [(atento, 300)],
        "waiting": [(atento, 480), (pose("chama", olhar=1), 170), (atento, 250)],
        "nod": aceno,
        "wave": [(parado, 160), (pose("sorriso", aba=-2, olhar=-1), 180), (feliz, 200)],
        "ready": [(feliz, 360), (pose("sorriso", altura=1), 130), (feliz, 250)],
        "done_small": pulo([2, 4, 2], festa=True),
        "done_medium": pulo([2, 4, 5, 6, 4, 2], festa=True),
        "done_big": pulo([2, 4, 5, 6, 7, 6, 4, 2], festa=True),
        "error": [(atento, 150), (pose("chama", olhar=-1, aba=-2), 130), (atento, 210)],
        "yawn": [
            (parado, 200),
            (pose("bocejo", altura=-1, aba=1), 220),
            (sonolento, 270),
            (quase_dormindo, 320),
            (deitado, 300),
        ],
        "sleep": [(deitado, 1200), (pose("sono", largura=3, altura=-5, aba=4), 1000)],
        "wake": [
            (deitado, 180),
            (quase_dormindo, 140),
            (sonolento, 180),
            (pose("pisca", altura=-1, aba=1), 120),
            (parado, 250),
        ],
        "perched": [
            (pose(altura=-3, largura=2), 540),
            (pose("pisca", altura=-3, largura=2), 140),
        ],
        "dangle": [
            (pose("chama", salto=2, altura=2, olhar=-1), 210),
            (pose("chama", salto=2, altura=1, olhar=1), 210),
        ],
        "land": [
            (pose(salto=2), 80),
            (parado, 60),
            (pose(altura=-2, largura=2), 140),
            (parado, 200),
        ],
        "giggle": [(feliz, 110), (pose("sorriso", altura=-2), 120), (feliz, 150)],
    }


def gerar():
    anims = animacoes()
    destino = RAIZ / "skins" / ID
    destino.mkdir(exist_ok=True)
    total = sum(len(frames) for frames in anims.values())
    folha = Image.new("RGBA", (12 * CELULA, ((total + 11) // 12) * CELULA))
    tags, frames = [], []
    for nome, sequencia in anims.items():
        inicio = len(frames)
        for img, ms in sequencia:
            i = len(frames)
            x, y = (i % 12) * CELULA, (i // 12) * CELULA
            folha.paste(img, (x, y))
            frames.append(
                dict(
                    frame=dict(x=x, y=y, w=48, h=48),
                    duration=ms,
                    spriteSourceSize=dict(x=0, y=0, w=48, h=48),
                    sourceSize=dict(w=48, h=48),
                )
            )
        tags.append(
            {
                "name": nome,
                "from": inicio,
                "to": len(frames) - 1,
                "direction": "forward",
            }
        )
    folha.save(destino / "sheet.png")
    estados = {nome: [nome] for nome in anims}
    estados.update(hello=["wave"], bye=["wave"])
    x, y, direita, base = anims["idle"][0][0].getbbox()
    skin = dict(
        formato=1,
        id=ID,
        nome="Zeca Tum-Tum",
        autor="projeto bichinho",
        licenca="CC0-1.0",
        redistribuivel=True,
        fonte="arte/zeca-tum-tum/gerar.py",
        folha="sheet.png",
        dados="sheet.json",
        celula=[48, 48],
        pe=[24, base],
        corpo_px=base - y,
        toque=[x, y, direita - x, base - y],
        escala_padrao=3,
        estados=estados,
        chao=["idle", "working", "thinking", "waiting", "sleep", "perched"],
    )
    meta = dict(
        image="sheet.png", size=dict(w=folha.width, h=folha.height), frameTags=tags
    )
    for arquivo, dados in [
        ("skin.json", skin),
        ("sheet.json", dict(frames=frames, meta=meta)),
    ]:
        (destino / arquivo).write_text(
            json.dumps(dados, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    # Prévia com as mesmas poses e durações que o carregador recebe.
    previa, duracoes = [], []
    for nome in ("idle", "working", "alert", "done_big", "yawn", "sleep", "wake"):
        for img, ms in anims[nome]:
            fundo = Image.new("RGB", img.size, "#fff4df")
            fundo.paste(img, mask=img.getchannel("A"))
            previa.append(fundo.resize((192, 192), Image.Resampling.NEAREST))
            duracoes.append(ms)
    previa[0].save(
        RAIZ / "docs/img/zeca-tum-tum.gif",
        save_all=True,
        append_images=previa[1:],
        duration=duracoes,
        loop=0,
    )


if __name__ == "__main__":
    gerar()
