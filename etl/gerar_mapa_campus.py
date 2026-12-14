"""
Gera a imagem de fundo do mapa do campus usada na página "Mapa do Campus" do Power BI.

    python gerar_mapa_campus.py          (de dentro da pasta etl/; precisa do matplotlib)

Só é preciso rodar de novo se a geometria (dados/complementares/osm_campus_alegre.txt)
ou o enquadramento (etl/etl/mapa_campus.py) mudarem. A imagem já vem pronta no projeto.

Fontes do desenho:
- Contorno dos prédios, vias e área do campus: OpenStreetMap (© colaboradores do
  OpenStreetMap, licença ODbL), extraídos pela Overpass API.
- O texto da legenda segue as cores da formatação condicional do visual no Power BI.
"""
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import FancyBboxPatch, Polygon

import config
from etl import mapa_campus as mc

OSM = config.SEEDS_DIR / "osm_campus_alegre.txt"
SAIDA = (config.REPO_DIR / "dashboards" / "Chamados_STI.Report" / "StaticResources"
         / "RegisteredResources" / "MapaCampusAlegre.png")

FUNDO, CAMPUS, CAMPUS_BORDA = "#F7F8FB", "#E7F2EF", "#B9D8D0"
PREDIO, PREDIO_BORDA, PREDIO_FORA = "#D8DCE8", "#B8C0DA", "#E6E8EF"
TXT, CINZA = "#1B2140", "#5B6280"
# mesmas cores e pontos da formatação condicional das bolhas (% SLA Solução)
GRADIENTE = [(0.0, "#D9692B"), (0.5, "#E2A46C"), (1.0, "#0F7A6B")]     # 45% · 60% · 75%


def ler_osm():
    """Geometria compactada: tipo|nome|lat,lon iniciais (x1e5) e depois diferenças."""
    feats = []
    for linha in OSM.read_text(encoding="utf-8").splitlines():
        if not linha.strip():
            continue
        tipo, nome, cods = linha.split("|")
        la = lo = 0
        pts = []
        for par in cods.split():
            a, b = map(int, par.split(","))
            la, lo = la + a, lo + b
            pts.append(mc.metros(la / 1e5, lo / 1e5))
        feats.append((tipo, nome, pts))
    return feats


def main():
    plt.rcParams["font.family"] = ["Segoe UI", "Inter", "DejaVu Sans"]
    W, H = mc.LARGURA, mc.ALTURA
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.patch.set_facecolor(FUNDO)

    # --- mapa da sede, em metros
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(mc.X_MIN, mc.X_MAX); ax.set_ylim(mc.Y_MIN, mc.Y_MAX); ax.axis("off")
    ax.set_facecolor(FUNDO)
    feats = ler_osm()
    for tipo, nome, pts in feats:
        if tipo == "U":
            ax.add_patch(Polygon(pts, closed=True, fc=CAMPUS, ec=CAMPUS_BORDA, lw=1.6, zorder=1))
        elif tipo.startswith("L:"):
            ax.add_patch(Polygon(pts, closed=True, fc="#E3EEE7", ec="none", zorder=1.5))
    for tipo, nome, pts in feats:
        if not tipo.startswith("H:"):
            continue
        via = tipo[2:]
        if via in ("footway", "path"):
            ax.plot(*zip(*pts), color="#C9CEDD", lw=0.9, ls=(0, (2, 2)), zorder=2)
        else:
            larg = {"trunk": 6.5, "tertiary": 5.5, "residential": 4.5, "living_street": 4, "service": 3.2}.get(via, 3.2)
            ax.plot(*zip(*pts), color="#D3D7E3", lw=larg + 1.6, solid_capstyle="round", zorder=2)
            ax.plot(*zip(*pts), color="white", lw=larg, solid_capstyle="round", zorder=3)
    for tipo, nome, pts in feats:
        if tipo == "B":
            cx, cy = np.mean([p[0] for p in pts]), np.mean([p[1] for p in pts])
            dentro = cx > -150 and cy > -175          # prédios do campus x quarteirões da cidade
            ax.add_patch(Polygon(pts, closed=True, fc=PREDIO if dentro else PREDIO_FORA,
                                 ec=PREDIO_BORDA if dentro else "#D6DAE5", lw=0.8, zorder=4))

    # --- camada em pixels (origem no canto superior esquerdo)
    px = fig.add_axes([0, 0, 1, 1]); px.set_xlim(0, W); px.set_ylim(H, 0); px.axis("off")
    px.patch.set_alpha(0)

    # quadro da Área Experimental de Rive (fora de escala)
    x0, y0, x1, y1 = mc.QUADRO_RIVE
    px.add_patch(FancyBboxPatch((x0, y0), x1 - x0, y1 - y0, boxstyle="round,pad=0,rounding_size=10",
                                fc="white", ec="#C9CEDD", lw=1.2, zorder=10))
    px.add_patch(FancyBboxPatch((x0 + 24, y0 + 96), x1 - x0 - 48, y1 - y0 - 120,
                                boxstyle="round,pad=0,rounding_size=40", fc=CAMPUS, ec=CAMPUS_BORDA,
                                lw=1, zorder=11))
    px.text(x0 + 22, y0 + 40, "Área Experimental de Rive", fontsize=15, weight="bold", color=TXT, zorder=12)
    px.text(x0 + 22, y0 + 70, "≈ 5 km a leste da sede · fora de escala", fontsize=11.5, color=CINZA, zorder=12)

    # legenda de cor (mesmo gradiente das bolhas) e de tamanho
    lx, ly, lw_, lh = 24, H - 150, 560, 126
    px.add_patch(FancyBboxPatch((lx, ly), lw_, lh, boxstyle="round,pad=0,rounding_size=10",
                                fc="white", ec="#E1E4EE", lw=1, alpha=0.96, zorder=10))
    px.text(lx + 22, ly + 36, "Cor: % dentro do SLA", fontsize=12.5, weight="bold", color=CINZA, zorder=12)
    cmap = LinearSegmentedColormap.from_list("sla", GRADIENTE)
    gx = fig.add_axes([(lx + 22) / W, 1 - (ly + 70) / H, 240 / W, 20 / H])
    gx.imshow(np.linspace(0, 1, 256)[None, :], aspect="auto", cmap=cmap); gx.axis("off")
    for frac, rot in [(0, "≤ 45%"), (0.5, "60%"), (1, "≥ 75%")]:
        px.text(lx + 22 + 240 * frac, ly + 98, rot, fontsize=11, color=CINZA, ha="center" if 0 < frac < 1 else
                ("left" if frac == 0 else "right"), zorder=12)
    px.text(lx + 300, ly + 36, "Tamanho: nº de chamados", fontsize=12.5, weight="bold", color=CINZA, zorder=12)
    for i, r in enumerate([9, 16, 25]):
        cx = lx + 318 + sum(2 * q + 18 for q in [9, 16, 25][:i]) + r
        px.add_patch(plt.Circle((cx, ly + 96 - r), r, fc="none", ec="#8A94B8", lw=1.2, zorder=12))
    px.text(lx + 470, ly + 98, "menos → mais", fontsize=10.5, color=CINZA, zorder=12)

    # norte e escala de 50 m
    sx = W - 300
    px.plot([sx, sx + 50 * mc.ESCALA], [H - 58, H - 58], color=CINZA, lw=2.5, solid_capstyle="butt", zorder=12)
    for xx in (sx, sx + 50 * mc.ESCALA):
        px.plot([xx, xx], [H - 66, H - 50], color=CINZA, lw=2, zorder=12)
    px.text(sx + 25 * mc.ESCALA, H - 72, "50 m", fontsize=11, color=CINZA, ha="center", zorder=12)
    px.annotate("", xy=(W - 50, H - 118), xytext=(W - 50, H - 70), zorder=12,
                arrowprops=dict(arrowstyle="-|>", color=CINZA, lw=2, mutation_scale=22))
    px.text(W - 50, H - 128, "N", fontsize=13, weight="bold", color=CINZA, ha="center", zorder=12)
    px.text(W - 18, H - 16, "Base: © colaboradores do OpenStreetMap (ODbL) · Posição dos prédios: "
                            "Mapa do Campus Alegre (UFES)", fontsize=10, color="#8A94B8", ha="right", zorder=12)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(SAIDA, dpi=100, facecolor=FUNDO)
    print(f"Imagem gerada: {SAIDA} ({W} x {H} px)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
