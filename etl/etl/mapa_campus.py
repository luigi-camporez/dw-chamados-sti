"""
MAPA DO CAMPUS — converte latitude/longitude dos prédios na posição (em pixels)
sobre a imagem do campus usada como fundo do gráfico de dispersão no Power BI.

O ETL (dim_local) e o gerador da imagem (etl/gerar_mapa_campus.py) usam estas
mesmas constantes, por isso as bolhas caem sempre em cima dos prédios desenhados.

Projeção: equirretangular local (metros a partir de um ponto do campus), que é
precisa o bastante para uma área de ~400 m.
"""
import math

# Imagem de fundo (pixels). A página do Power BI usa o mesmo eixo: X de 0 a LARGURA,
# Y de 0 a ALTURA com origem embaixo (o gráfico de dispersão cresce para cima).
LARGURA, ALTURA = 1608, 1200

# Ponto de referência da projeção e janela da sede (em metros a partir dele)
LAT0, LON0 = -20.7616, -41.5360
KX = math.cos(math.radians(LAT0)) * 111320      # metros por grau de longitude
KY = 110540                                      # metros por grau de latitude
Y_MIN, Y_MAX = -168.0, 142.0                     # janela vertical (m)
ESCALA = ALTURA / (Y_MAX - Y_MIN)                # pixels por metro
X_CENTRO = 10.0
X_MIN = X_CENTRO - LARGURA / 2 / ESCALA
X_MAX = X_CENTRO + LARGURA / 2 / ESCALA

# Área Experimental de Rive (~5 km da sede): fica num quadro à parte na imagem,
# fora de escala. Posições fixas (pixels, origem no canto superior esquerdo).
QUADRO_RIVE = (1186, 34, 1572, 290)              # x0, y0, x1, y1
POSICOES_RIVE = {23: (1290, 196), 21: (1462, 204)}   # id_predio -> (px, py)

SEDE = "Sede"
RIVE = "Área Experimental de Rive"


def metros(lat: float, lon: float) -> tuple:
    return ((lon - LON0) * KX, (lat - LAT0) * KY)


def pixel_topo(lat: float, lon: float) -> tuple:
    """Pixel na imagem com origem no canto superior esquerdo (para desenhar)."""
    x, y = metros(lat, lon)
    return ((x - X_MIN) * ESCALA, (Y_MAX - y) * ESCALA)


def posicao_no_mapa(id_predio: int, lat: float, lon: float, area: str):
    """Posição (mapa_x, mapa_y) com origem embaixo, como o eixo do Power BI.
    Devolve (None, None) quando o prédio não tem posição ou cai fora da imagem."""
    if area == RIVE and id_predio in POSICOES_RIVE:
        px, py = POSICOES_RIVE[id_predio]
    elif area == SEDE and lat == lat and lon == lon:      # lat == lat descarta NaN
        px, py = pixel_topo(lat, lon)
    else:
        return None, None
    if not (0 <= px <= LARGURA and 0 <= py <= ALTURA):
        return None, None
    return round(px, 1), round(ALTURA - py, 1)
