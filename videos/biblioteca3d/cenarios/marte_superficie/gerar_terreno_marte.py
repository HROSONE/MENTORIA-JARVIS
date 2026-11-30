"""Terreno realista da Superfície e Litosfera de Marte (1400 m × 1400 m + horizonte de 14 km),
construído a partir de altimetria MOLA/HRSC e fotografias reais em domínio público da NASA/USGS:
  - NASA MGS MOLA / ESA MEX HRSC Blended Global DEM (USGS Astrogeology, 200 m/px): macro-relevo e cânions;
  - NASA Viking Orbiter Colorized Global Mosaic MDIM 2.1 (NASA AMES / USGS): variação regional de albedo;
  - NASA MRO HiRISE PIA24420 (Jezero Crater Dunes & Bedrock): crosta poligonal ferruginosa e areia basáltica;
  - NASA MRO HiRISE PIA19303 (Jezero Crater Aeolian Ripples): micro-ondulações eólicas para o normal map;
  - NASA Mars 2020 Perseverance Mastcam-Z PIA26481 ('Observation Rock'): textura real de rocha marciana;
  - NASA MSL Curiosity Mastcam PIA17944 ('The Kimberley', Gale Crater): estratos de arenito e cascalho ocre.

Biomas e marcos exploráveis (1400 m × 1400 m):
  1. Bacia de Pouso Jezero-Ares (0, 0): leito deltaico plano p/ pouso da nave + plataforma do Biodomo (38, -22);
  2. Desfiladeiro Valles-Norte & Cordilheira Titã (z = -680 .. -150): corredor de cânion ladeado por montanhas
     estratificadas de +75 m a +132 m (por onde a nave passa vindo da atmosfera!) + trilha até o cume (-210, -340);
  3. Cratera de Gelo Korolev (310, 280, D = 250 m): cratera profunda com depósito de gelo/permafrost no fundo
     e terraço p/ o Extrator Térmico Aquífero (266, 240);
  4. Leito Fluvial Antigo Neretva: canal sinuoso ligando a bacia central à Cratera Korolev (enche d'água na terraformação!);
  5. Mar de Dunas Escuras Séítah (-330, 230): dunas barcanas de basalto/olivina + base da Usina Geotérmica;
  6. Planalto Kimberley & Arco Marciano (360, -240, y = +32 m): mesa de arenito com rampa dirigível para o Rover 6x6
     e base da Torre da Magnetosfera (365, -245).

Uso: /usr/bin/python3 gerar_terreno_marte.py
"""
import json
import os
import urllib.request
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

AQUI = os.path.dirname(os.path.abspath(__file__))
GER = os.path.join(AQUI, "gerado")
NASA_DIR = os.path.join(GER, "nasa")
os.makedirs(NASA_DIR, exist_ok=True)

L = 1400.0          # lado do terreno jogável em metros (1,96 km² — 3x maior que a Lua!)
N = 2048            # resolução das texturas HD (albedo + normal)
NJ = 401            # malha do jogo: 401 x 401 vértices (3,5 m de passo; era 321 e as serras ficavam serrilhadas)
DX = L / N
R = np.random.default_rng(202607)

FONTES_NASA = {
    "usgs_viking_mdim21_color.jpg": "https://astrogeology.usgs.gov/ckan/dataset/7131d503-cdc9-45a5-8f83-5126c0fd397e/resource/6afad901-1caa-48a7-8b62-3911da0004c2/download/mars_viking_mdim21_clrmosaic_global_1024.jpg",
    "usgs_mola_hrsc_dem.jpg": "https://astrogeology.usgs.gov/ckan/dataset/6c177b5f-97af-4d70-adc3-92cf362b9890/resource/71f58b51-861b-4fe9-a096-5cb0bcf52c72/download/mars_hrsc_mola_blenddem_global_200mp_1024.jpg",
    "nasa_PIA24420_perseverance_jezero_color.jpg": "https://images-assets.nasa.gov/image/PIA24420/PIA24420~medium.jpg",
    "nasa_PIA19303_jezero.jpg": "https://images-assets.nasa.gov/image/PIA19303/PIA19303~medium.jpg",
    "nasa_PIA26481_observation_rock.jpg": "https://images-assets.nasa.gov/image/PIA26481/PIA26481~medium.jpg",
    "nasa_PIA17944_kimberley_sandstone.jpg": "https://images-assets.nasa.gov/image/PIA17944/PIA17944~medium.jpg",
}


def garantir_fontes_nasa():
    for nome, url in FONTES_NASA.items():
        p = os.path.join(NASA_DIR, nome)
        if not os.path.exists(p) or os.path.getsize(p) < 1024:
            print(f"Baixando textura oficial NASA/USGS: {nome}...")
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as r, open(p, "wb") as f:
                f.write(r.read())


def tornar_ladrilho_sem_costura(arr_rgb, tam=512):
    """Converte um recorte fotográfico real da NASA em textura 100% periódica (seamless) por síntese espectral/espelhada."""
    im = Image.fromarray(np.clip(arr_rgb, 0, 255).astype(np.uint8)).resize((tam, tam), Image.Resampling.LANCZOS)
    a = np.asarray(im, dtype=np.float32) / 255.0
    # Remove iluminação de baixa frequência do recorte para não marcar repetição, preservando a cor média real
    cor_media = a.mean(axis=(0, 1), keepdims=True)
    baixa = np.stack([gaussian_filter(a[..., c], tam * 0.14, mode="reflect") for c in range(3)], axis=-1)
    a = np.clip(a - baixa + cor_media, 0.02, 0.98)
    # Mistura cosseno toroidal com cópia deslocada de meio período (elimina 100% das bordas mantendo nitidez fotográfica)
    u = np.linspace(0, np.pi, tam, endpoint=False, dtype=np.float32)
    wx = np.sin(u) ** 2
    wy = np.sin(u) ** 2
    w = (wy[:, None] * wx[None, :])[..., None]
    a_shift = np.roll(np.roll(a, tam // 2, axis=0), tam // 2, axis=1)
    a_hv = (np.roll(a, tam // 2, axis=0) + np.roll(a, tam // 2, axis=1)) * 0.5
    w2 = ((1.0 - wy[:, None]) * wx[None, :] + wy[:, None] * (1.0 - wx[None, :]))[..., None] * 0.5
    peso_tot = w + (1.0 - w) * 0.65 + w2 + 1e-6
    out = (a * w + a_shift * (1.0 - w) * 0.65 + a_hv * w2) / peso_tot
    # Restaura contraste fotográfico original
    out = (out - out.mean(axis=(0, 1), keepdims=True)) * 1.22 + cor_media
    return np.clip(out, 0.02, 0.98)


def ladrilhar_em_grade(tile, n_out, repeticoes):
    """Amostra um ladrilho periódico (tam x tam x C) repetido `repeticoes` vezes em uma grade n_out x n_out."""
    tam = tile.shape[0]
    coords = (np.arange(n_out, dtype=np.float32) / n_out * repeticoes * tam) % tam
    ii = np.floor(coords).astype(int)
    ff = (coords - ii)[:, None]
    ii2 = (ii + 1) % tam
    # Interpolação bilinear rápida separável
    lin = tile[ii] * (1.0 - ff[..., None]) + tile[ii2] * ff[..., None]      # (n_out, tam, C)
    col = lin[:, ii] * (1.0 - ff[None, :, 0, None]) + lin[:, ii2] * ff[None, :, 0, None]
    return col


def ruido_fbm(n, escalas, rng):
    f = np.fft.fftfreq(n, d=DX)
    FX, FZ = np.meshgrid(f, f)
    fr = np.hypot(FX, FZ) + 1e-9
    out = np.zeros((n, n), dtype=np.float32)
    for lam, amp in escalas:
        filtro = np.exp(-((np.log(fr * lam)) ** 2) / 0.85)
        w = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * filtro).real
        out += (amp * w / (w.std() + 1e-9)).astype(np.float32)
    return out


def suave01(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


garantir_fontes_nasa()

# ==============================================================================
# 1. CARREGAR E PREPARAR AS TEXTURAS E ALTIMETRIA REAIS DA NASA / USGS
# ==============================================================================
im_mola = np.asarray(Image.open(os.path.join(NASA_DIR, "usgs_mola_hrsc_dem.jpg")).convert("L"), dtype=np.float32) / 255.0
im_viking = np.asarray(Image.open(os.path.join(NASA_DIR, "usgs_viking_mdim21_color.jpg")).convert("RGB"), dtype=np.float32) / 255.0
im_jezero_cor = np.asarray(Image.open(os.path.join(NASA_DIR, "nasa_PIA24420_perseverance_jezero_color.jpg")).convert("RGB"))
im_jezero_rip = np.asarray(Image.open(os.path.join(NASA_DIR, "nasa_PIA19303_jezero.jpg")).convert("L"), dtype=np.float32) / 255.0
im_obs_rock = np.asarray(Image.open(os.path.join(NASA_DIR, "nasa_PIA26481_observation_rock.jpg")).convert("RGB"))
im_kimberley = np.asarray(Image.open(os.path.join(NASA_DIR, "nasa_PIA17944_kimberley_sandstone.jpg")).convert("RGB"))

# Recortes limpos (100% área interna fotográfica real da NASA, zero bordas pretas de mosaico!)
tile_jezero = tornar_ladrilho_sem_costura(im_jezero_cor[40:760, 120:1160], tam=512)
tile_solo_ocre = tornar_ladrilho_sem_costura(im_kimberley[540:830, 520:1080], tam=512)
# detalhe de cor de perto (o jogo repete a cada 4 m): o cascalho da foto da Curiosity em tons de cinza, média 0,5
_lum = tile_solo_ocre.mean(axis=2); _lum = 0.5 + (_lum - _lum.mean()) / (_lum.std() * 4.0 + 1e-6) * 0.5
Image.fromarray((np.clip(_lum, 0, 1) * 255).astype(np.uint8)).save(os.path.join(AQUI, 'marte_detalhe_cor.jpg'), quality=90)
tile_rocha_nasa = tornar_ladrilho_sem_costura(im_obs_rock[250:610, 355:895], tam=512)

# Salva textura real da rocha da NASA (Perseverance Mastcam-Z PIA26481) p/ o Blender aplicar nas rochas, penhascos e arco!
Image.fromarray((tile_rocha_nasa * 255 + 0.5).astype(np.uint8)).save(os.path.join(GER, "nasa_rocha_albedo.png"))

# Salva recorte de MOLA DEM regional (região Valles Marineris / Chryse / Tharsis) p/ o Horizonte de 14 km no Blender!
mola_regiao = im_mola[195:335, 180:420]
np.save(os.path.join(GER, "mola_horizonte.npy"), mola_regiao.astype(np.float32))

xs = (np.arange(N, dtype=np.float32) + 0.5) * DX - L / 2
X, Z = np.meshgrid(xs, xs)   # linha i = z (-700..+700), coluna j = x (-700..+700)

# ==============================================================================
# 2. ESCULPIR RELEVO (MOLA DEM REAL + CÂNION DE ENTRADA + MONTANHAS + CRATERAS)
# ==============================================================================
# Base MOLA real: recorte da transição Valles Marineris -> Chryse Planitia reamostrado suavemente em 2048x2048
mola_patch = np.asarray(
    Image.fromarray((im_mola[215:305, 235:355] * 255).astype(np.uint8)).resize((N, N), Image.Resampling.BICUBIC),
    dtype=np.float32
) / 255.0
mola_patch = gaussian_filter(mola_patch, 14.0)
mola_patch = (mola_patch - np.median(mola_patch)) * 22.0

f_rug = ruido_fbm(N, [(420, 4.8), (160, 2.2), (65, 0.85), (22, 0.24)], R)
f_estratos = ruido_fbm(N, [(240, 1.0), (85, 0.45)], R)
H = mola_patch * 0.55 + f_rug

# --- BIOMA 2: CORDILHEIRA TITÃ & DESFILADEIRO VALLES-NORTE (z = -700 .. -135) ---
# Eixo sinuoso do cânion por onde a nave mergulha entre as montanhas antes de pousar em (0, 0)!
x_canion = 52.0 * np.sin((Z + 170.0) / 145.0) - 18.0 * np.cos((Z + 400.0) / 95.0)
dist_canion = np.abs(X - x_canion)
masc_norte = suave01((-Z - 125.0) / 155.0)   # sobe suavemente para o norte a partir de z = -125

# Paredes e picos das montanhas de cada lado do desfiladeiro (+75 m a +134 m de altura!)
parede_canion = suave01((dist_canion - 52.0) / 98.0)
# v2: mesas de topo plano (não picos): ruído de baixa frequência, topo achatado e degraus de sedimento no próprio relevo
mesa_ruido = ruido_fbm(N, [(420, 1.0), (180, 0.45)], R)
topo = 64.0 + 52.0 * suave01((mesa_ruido + 1.4) / 2.8)
alt_bruta_mont = masc_norte * parede_canion * topo
alt_bruta_mont = alt_bruta_mont - 6.0 * suave01((alt_bruta_mont - topo * 0.92) / 8.0) * 0     # (topo já é plano pela máscara)
# terraços: cada camada de ~8,5 m tem um patamar quase plano e uma escarpa (como as camadas do Monte Sharp)
PASSO_T = 11.0
fr_t = (alt_bruta_mont + 3.0 * f_estratos) / PASSO_T
degrau = np.floor(fr_t) + suave01((fr_t - np.floor(fr_t) - 0.66) / 0.34) ** 2.0
degraus = 0.22 * alt_bruta_mont + 0.78 * degrau * PASSO_T
# talude: o pé das escarpas ganha uma rampa de detritos suave
degraus = gaussian_filter(degraus, 0.8)
piso_canion = masc_norte * (1.0 - parede_canion) * suave01((-Z - 150.0) / 520.0) * 18.5
H = H * (1.0 - 0.55 * masc_norte * (1.0 - parede_canion)) + degraus + piso_canion

# Trilha dirigível de exploração até o Mirante Titã Oeste (-215, -335, y ≈ +64 m)
# Rampa suave subindo de (-115, -145) até (-215, -335)
t_trilha = np.clip(((X - (-115.0)) * (-100.0) + (Z - (-145.0)) * (-190.0)) / (100.0**2 + 190.0**2), 0.0, 1.0)
tx = -115.0 + (-100.0) * t_trilha + 16.0 * np.sin(t_trilha * np.pi * 2.0)
tz = -145.0 + (-190.0) * t_trilha
d_trilha = np.hypot(X - tx, Z - tz)
w_trilha = 1.0 - suave01((d_trilha - 9.0) / 14.0)
h_trilha_alvo = 3.5 + 58.0 * suave01(t_trilha)
H = H * (1.0 - w_trilha) + h_trilha_alvo * w_trilha

# Platô do Mirante Titã Oeste (-215, -335)
d_mirante = np.hypot(X - (-215.0), Z - (-335.0))
w_mir = 1.0 - suave01((d_mirante - 18.0) / 18.0)
H = H * (1.0 - w_mir) + 61.5 * w_mir

# --- BIOMA 6: PLANALTO KIMBERLEY & ARCO MARCIANO (cx = 360, cz = -240, y = +32 m) ---
d_mesa = np.hypot((X - 360.0) * 0.92, (Z - (-240.0)) * 1.08) + 12.0 * f_estratos
w_mesa = 1.0 - suave01((d_mesa - 68.0) / 34.0)
H = H * (1.0 - w_mesa) + (32.0 + 1.4 * np.sin(d_mesa * 0.15)) * w_mesa
# Rampa natural de acesso SW p/ o Rover 6x6 subir ao Planalto Kimberley: (220, -145) -> (322, -215)
t_rm = np.clip(((X - 220.0) * 102.0 + (Z - (-145.0)) * (-70.0)) / (102.0**2 + 70.0**2), 0.0, 1.0)
d_rm = np.hypot(X - (220.0 + 102.0 * t_rm), Z - (-145.0 - 70.0 * t_rm))
w_rm = 1.0 - suave01((d_rm - 11.0) / 13.0)
H = H * (1.0 - w_rm) + (2.0 + 30.0 * suave01(t_rm)) * w_rm

# --- BIOMA 5: MAR DE DUNAS ESCURAS SÉÍTAH (cx = -330, cz = 230) ---
d_dunas = np.hypot(X - (-330.0), Z - 230.0)
w_dunas = 1.0 - suave01((d_dunas - 145.0) / 95.0)
fase_duna = (X * 0.82 + Z * 0.57) / 26.0 + 1.4 * np.sin((-X * 0.57 + Z * 0.82) / 55.0)
onda_barcana = (np.sin(fase_duna) + 0.35 * np.sin(2.0 * fase_duna - 0.9)) * 3.6
H = H + w_dunas * onda_barcana

# --- BIOMA 3: CRATERA DE GELO KOROLEV (cx = 310, cz = 280, D = 250 m) ---
crateras = []


def esculpir_cratera(cx, cz, D, idade, fundo_gelo=False):
    crateras.append((float(cx), float(cz), float(D), float(idade)))
    Rr = D / 2.0
    ext = Rr * 2.2
    j0, j1 = max(0, int((cx - ext + L / 2) / DX)), min(N, int((cx + ext + L / 2) / DX) + 1)
    i0, i1 = max(0, int((cz - ext + L / 2) / DX)), min(N, int((cz + ext + L / 2) / DX) + 1)
    if j0 >= j1 or i0 >= i1:
        return
    x, z = X[i0:i1, j0:j1], Z[i0:i1, j0:j1]
    r = np.hypot(x - cx, z - cz) / Rr
    prof = (0.17 if not fundo_gelo else 0.155) * D * (1.0 - 0.65 * idade)
    borda = 0.042 * D * (1.0 - 0.72 * idade)
    piso = 1.0 - 0.42 * min(1.0, D / 130.0)
    dentro = borda - (prof + borda) * np.clip(1.0 - r ** 2, 0.0, 1.0) ** (1.0 + 0.5 * idade)
    chao_c = borda - (prof + borda) * piso
    sv = 0.032 * D
    dentro = chao_c + sv * np.logaddexp(0.0, (dentro - chao_c) / sv)
    re = ext / Rr
    fade = suave01((re - r) / (0.35 * re))
    fora = borda * np.clip(r, 1.0, None) ** -2.8 * fade
    k = suave01((r - 0.92) / 0.16)
    perfil = dentro * (1.0 - k) + fora * k
    w_in = np.clip(1.0 - r, 0.0, 1.0) ** 0.55
    base = H[i0:i1, j0:j1]
    m = base[r < 1.0].mean() if (r < 1.0).any() else base.mean()
    H[i0:i1, j0:j1] = base * (1.0 - 0.72 * w_in) + (0.0 if fundo_gelo else m) * 0.72 * w_in + perfil


esculpir_cratera(310.0, 280.0, 250.0, 0.12, fundo_gelo=True)
esculpir_cratera(-440.0, -45.0, 135.0, 0.35)
esculpir_cratera(480.0, 40.0, 95.0, 0.22)
esculpir_cratera(-130.0, 430.0, 115.0, 0.42)

# Crateras secundárias distribuídas pela lei de potência marciana (poupando bacia de pouso, cânion, mesa e rampas)
def area_protegida(x, z, D):
    if np.hypot(x, z) < 105.0 + D * 0.65:
        return True
    if z < -120.0 and abs(x - 52.0 * np.sin((z + 170.0) / 145.0)) < 95.0 + D * 0.6:
        return True
    if np.hypot(x - 360.0, z + 240.0) < 115.0 + D * 0.5:
        return True
    if np.hypot(x - 310.0, z - 280.0) < 155.0 + D * 0.5:
        return True
    if np.hypot(x + 330.0, z - 230.0) < 42.0 + D * 0.5:
        return True
    return False


u_c = R.random(420)
diams = (7.0 ** -2.0 - u_c * (7.0 ** -2.0 - 68.0 ** -2.0)) ** (-0.5)
for D in sorted(diams, reverse=True):
    cx, cz = R.uniform(-L / 2 + 45, L / 2 - 45, 2)
    if not area_protegida(cx, cz, D):
        esculpir_cratera(cx, cz, D, R.beta(1.3, 1.1))

# --- BIOMA 4: LEITO FLUVIAL ANTIGO NERETVA (liga (55, 55) até a Cratera Korolev (250, 232)) ---
t_rio = np.clip(((X - 45.0) * 215.0 + (Z - 45.0) * 195.0) / (215.0**2 + 195.0**2), 0.0, 1.0)
rx = 45.0 + 215.0 * t_rio + 24.0 * np.sin(t_rio * np.pi * 2.4)
rz = 45.0 + 195.0 * t_rio - 18.0 * np.sin(t_rio * np.pi * 2.0)
d_rio = np.hypot(X - rx, Z - rz)
w_rio = 1.0 - suave01((d_rio - 10.5) / 14.0)
prof_rio = -5.6 * suave01(t_rio * 4.0) - 3.2 * t_rio
H = H * (1.0 - w_rio * 0.85) + prof_rio * (w_rio * 0.85)

# --- BIOMA 1: BACIA DE POUSO JEZERO-ARES E BASES NIVELADAS DAS MEGAESTRUTURAS ---
# Nivela suavemente a zona central de pouso em y = 0.0 m (raio 52 m) + Biodomo (38, -22)
w_pouso = 1.0 - suave01((np.hypot(X, Z) - 38.0) / 36.0)
H = H * (1.0 - w_pouso)
H -= H[N // 2 - 16:N // 2 + 16, N // 2 - 16:N // 2 + 16].mean()

BASES_TERRAFORMACAO = [
    # (nome, x, z, raio_plano, altura_fixa_ou_None)
    ("pouso_nave", 0.0, 0.0, 18.0, 0.0),
    ("biodomo", 38.0, -22.0, 20.0, 0.35),
    ("usina_geotermica", -330.0, 230.0, 16.0, None),
    ("extrator_aquifero", 252.0, 224.0, 13.0, -8.2),
    ("torre_magnetosfera", 365.0, -245.0, 15.0, 32.2),
]

alturas_bases = {}
for nome_b, bx, bz, br, h_fixa in BASES_TERRAFORMACAO:
    db = np.hypot(X - bx, Z - bz)
    wb = 1.0 - suave01((db - br) / (br * 0.75))
    if h_fixa is None:
        m_loc = float(H[db < br].mean())
    else:
        m_loc = float(h_fixa)
    H = H * (1.0 - wb) + m_loc * wb
    alturas_bases[nome_b] = round(m_loc, 3)

# ==============================================================================
# 3. SÍNTESE DO ALBEDO 2048x2048 COM TEXTURAS REAIS DA NASA (HiRISE + Curiosity + Viking)
# ==============================================================================
# Camada 1: Solo ocre-ferrugem marciano real (Curiosity Gale Crater PIA17944)
alb_ocre = ladrilhar_em_grade(tile_solo_ocre, N, repeticoes=16.0)
# Camada 2: Dunas escuras de basalto/olivina e crosta poligonal (MRO HiRISE Jezero PIA24420)
alb_jezero = ladrilhar_em_grade(tile_jezero, N, repeticoes=11.0)
# Camada 3: Rocha matriz e penhascos estratificados (Perseverance Mastcam-Z PIA26481)
alb_rocha = ladrilhar_em_grade(tile_rocha_nasa, N, repeticoes=20.0)
# Modulação macro regional autêntica da Viking Orbiter MDIM 2.1
vik_patch = np.asarray(
    Image.fromarray((im_viking[180:310, 420:610] * 255).astype(np.uint8)).resize((N, N), Image.Resampling.BICUBIC),
    dtype=np.float32
) / 255.0
vik_mod = 0.84 + 0.32 * (vik_patch / (vik_patch.mean(axis=(0, 1), keepdims=True) + 1e-6) - 1.0 + 0.5)

gz_h, gx_h = np.gradient(H, DX)
declive = np.hypot(gx_h, gz_h)

# Mistura geológica fisicamente coerente:
# - Planícies: solo ocre-ferrugem Curiosity + manchas poligonais HiRISE Jezero
k_jezero = np.clip(0.32 + 0.62 * w_dunas + 0.25 * suave01((ruido_fbm(N, [(140, 1.0)], R) + 0.2) / 1.2), 0.0, 1.0)[..., None]
rgb = alb_ocre * (1.0 - k_jezero) + alb_jezero * k_jezero

# - Dunas Séítah: areia vulcânica escura de basalto/piroxênio (assinatura real HiRISE de Jezero/Bagnold Dunes)
areia_basalto = alb_jezero * np.array([0.52, 0.44, 0.42], dtype=np.float32)
k_areia_escura = (w_dunas * suave01((onda_barcana + 1.5) / 4.5))[..., None] * 0.72
rgb = rgb * (1.0 - k_areia_escura) + areia_basalto * k_areia_escura

# - Encostas íngremes, cânion e mesas: rocha Perseverance PIA26481 + faixas sedimentares estratificadas!
faixas_sed = 0.95 + 0.06 * np.sin(H * 0.74 + f_estratos * 2.2)[..., None] * np.array([1.04, 0.98, 0.94], dtype=np.float32)   # camadas sutis (antes eram faixas de zebra)
k_rocha = suave01((declive - 0.26) / 0.42)[..., None]
rgb = rgb * (1.0 - k_rocha) + (alb_rocha * faixas_sed) * k_rocha

# - Leito fluvial Neretva: argilas/filossilicatos claros depositados por água antiga
k_argila = (w_rio * (1.0 - k_rocha[..., 0]))[..., None] * 0.55
rgb = rgb * (1.0 - k_argila) + np.array([0.74, 0.56, 0.42], dtype=np.float32) * k_argila

# - Fundo da Cratera Korolev: calota de gelo de água / permafrost marciano exposto!
d_gelo = np.hypot(X - 310.0, Z - 280.0)
k_gelo = ((1.0 - suave01((d_gelo - 64.0) / 26.0)) * suave01((-H - 10.5) / 5.0))[..., None]
cor_gelo = np.array([0.86, 0.91, 0.96], dtype=np.float32) * (0.88 + 0.12 * alb_jezero[..., :1])
rgb = rgb * (1.0 - k_gelo) + cor_gelo * k_gelo

# Aplica modulação regional Viking e calibra saturação marciana natural
rgb = np.clip(rgb * np.clip(vik_mod, 0.86, 1.14), 0.03, 0.97)
# cascalho: pontinhos escuros (seixos de basalto) e claros (poeira) que dão escala ao chão de perto
cas = R.random((N, N)); pts_esc = (cas < 0.035)[..., None]; pts_cla = (cas > 0.975)[..., None]
rgb = np.where(pts_esc, rgb * 0.62, rgb); rgb = np.where(pts_cla, np.clip(rgb * 1.18, 0, 1), rgb)
# cor um pouco menos saturada (as fotos dos rovers são ocre-castanho, não laranja vivo)
cinza_ = rgb.mean(axis=2, keepdims=True); rgb = np.clip(cinza_ + (rgb - cinza_) * 0.86, 0.03, 0.97)
Image.fromarray((rgb * 255 + 0.5).astype(np.uint8)).save(os.path.join(GER, "albedo.png"))

# ==============================================================================
# 4. NORMAL MAP TANGENTE 2048² + DETALHE DE ONDULAÇÕES EÓLICAS NASA HiRISE PIA19303 (512²)
# ==============================================================================
# Micro-relevo fotogramétrico a partir das ondulações reais de Jezero (PIA19303)
tile_rip = tornar_ladrilho_sem_costura(np.repeat(im_jezero_rip[80:720, 160:1120, None] * 255, 3, axis=-1), tam=512)[..., 0]
rip_grade = ladrilhar_em_grade(tile_rip[..., None], N, repeticoes=28.0)[..., 0]
H_det = (H - gaussian_filter(H, 3.6)) + (rip_grade - 0.5) * 0.42
gz, gx = np.gradient(H_det, DX)
nrm = np.dstack([-gx, gz, np.ones_like(H)])
nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
Image.fromarray(((nrm * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8)).save(os.path.join(GER, "normal.png"))

# Detalhe repetível de 5 m (512x512) a partir das ondulações reais HiRISE PIA19303 + grão do regolito marciano!
dd = 5.0 / 512.0
hd = (tile_rip - tile_rip.mean()) * 0.055
fd = np.fft.fftfreq(512, d=dd)
FXd, FZd = np.meshgrid(fd, fd)
frd = np.hypot(FXd, FZd) + 1e-9
grao = np.fft.ifft2(np.fft.fft2(R.standard_normal((512, 512))) * (frd ** -1.45) * (frd > 0.4)).real
hd += (grao / (grao.std() + 1e-9)) * 0.008
gz_d, gx_d = np.gradient(hd, dd)
nd = np.dstack([-gx_d, gz_d, np.ones_like(hd)])
nd /= np.linalg.norm(nd, axis=2, keepdims=True)
det_img = Image.fromarray(((nd * 0.5 + 0.5) * 255 + 0.5).astype(np.uint8))
det_img.save(os.path.join(GER, "detalhe_normal.png"))
det_img.save(os.path.join(AQUI, "marte_detalhe_normal.jpg"), quality=92)

# Textura real de Fobos/Deimos (rocha escura craterizada) p/ as 2 luas de Marte no céu!
fobos_tex = np.clip(tile_rocha_nasa * np.array([0.72, 0.66, 0.62]), 0.04, 0.85)
Image.fromarray((fobos_tex * 255 + 0.5).astype(np.uint8)).resize((256, 256), Image.Resampling.LANCZOS).save(
    os.path.join(AQUI, "fobos.jpg"), quality=88
)

# ==============================================================================
# 5. MALHA DE ALTURA DO JOGO (321 x 321) + DISTRIBUIÇÃO GEOLÓGICA DE ROCHAS
# ==============================================================================
Hs = gaussian_filter(H, 1.35)
c = (np.linspace(-L / 2, L / 2, NJ) + L / 2) / DX - 0.5
CI, CJ = np.meshgrid(c, c, indexing="ij")
HJ = map_coordinates(Hs, [CI, CJ], order=1, mode="nearest").astype(np.float32)
HJ.tofile(os.path.join(GER, "altura_jogo.bin"))

rochas = []
# Blocos ejetados ao redor das crateras e taludes das montanhas (deixando livres a bacia, bases, trilha e cânion)
for cx, cz, D, idade in crateras:
    if D < 14 or idade > 0.65:
        continue
    n_r = int(min(90, D * 0.55 * (1.0 - idade)))
    for _ in range(n_r):
        ang = R.uniform(0, 2 * np.pi)
        rr = (D / 2.0) * (0.85 + R.exponential(0.45))
        s = min(D * 0.032, 3.8) * (R.uniform(0.25, 1.0) ** 2) + 0.22
        rochas.append([cx + rr * np.cos(ang), cz + rr * np.sin(ang), s])

# seixos e pedras pequenas perto de onde se joga (até ~320 m da base): o que mais dá cara de Marte nas fotos dos rovers
for _ in range(5200):
    a_ = R.uniform(0, 2 * np.pi); r_ = 22 + 300 * R.random() ** 0.8
    rochas.append([r_ * np.cos(a_), r_ * np.sin(a_), float(0.14 + 0.55 * R.random() ** 2.2)])
# Campos de matacões basálticos e pilares de arenito nas encostas
for _ in range(1900):
    rx_p = float(R.uniform(-L / 2 + 12, L / 2 - 12))
    rz_p = float(R.uniform(-L / 2 + 12, L / 2 - 12))
    s = float(0.18 + 1.65 * (R.random() ** 3.2))
    rochas.append([rx_p, rz_p, s])

rochas_filtradas = []
for rx_p, rz_p, s in rochas:
    if abs(rx_p) > L / 2 - 8 or abs(rz_p) > L / 2 - 8:
        continue
    # Livre na zona de pouso, Rover e Biodomo
    if np.hypot(rx_p, rz_p) < 34.0 or np.hypot(rx_p - 38.0, rz_p + 22.0) < 25.0:
        continue
    # Livre nas demais estações de terraformação
    if any(np.hypot(rx_p - bx, rz_p - bz) < br + 5.0 for _, bx, bz, br, _ in BASES_TERRAFORMACAO):
        continue
    # Livre no eixo central do cânion e na rampa do Planalto Kimberley / Trilha da Montanha
    if rz_p < -130.0 and abs(rx_p - (52.0 * np.sin((rz_p + 170.0) / 145.0) - 18.0 * np.cos((rz_p + 400.0) / 95.0))) < 38.0:
        continue
    if np.hypot(rx_p - 310.0, rz_p - 280.0) < 75.0:   # fundo de gelo limpo p/ o lago!
        continue
    rochas_filtradas.append([
        round(float(rx_p), 2),
        round(float(rz_p), 2),
        round(float(s), 2),
        round(float(R.uniform(0, 6.283)), 2),
        int(R.integers(6)),
    ])

meta_out = {
    "L": L,
    "n": NJ,
    "bases": alturas_bases,
    "rochas": rochas_filtradas,
    "fontes_nasa": list(FONTES_NASA.keys()),
}
with open(os.path.join(GER, "rochas_marte.json"), "w") as f:
    json.dump(meta_out, f)
with open(os.path.join(AQUI, "rochas_marte.json"), "w") as f:
    json.dump(meta_out, f, separators=(",", ":"))

print(
    f"OK Marte! L={L}m | altura=[{HJ.min():.1f}m .. {HJ.max():.1f}m] | "
    f"crateras={len(crateras)} | rochas={len(rochas_filtradas)} | bases={alturas_bases}"
)
