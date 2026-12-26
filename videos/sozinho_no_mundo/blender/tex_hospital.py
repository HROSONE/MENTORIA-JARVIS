"""papéis do hospital: carta na porta, folha solta, crachá, páginas do caderno, mostrador do despertador e do gerador"""
import numpy as np, random, math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from tex_interior import F, papel, T
TI = (34, 40, 78)
def texto(d, L, x, y, esp, tam, cor=TI, fonte='Kalam.ttf', r=None):
    f = F(fonte, tam); r = r or random.Random(3)
    for k, l in enumerate(L): d.text((x + r.uniform(-6, 6), y + k * esp), l, font=f, fill=cor, anchor='ls')
def pauta(W, H, esp=86, y0=190, cor=(168, 190, 214)):
    m = Image.new('RGB', (W, H), (246, 242, 228)); d = ImageDraw.Draw(m); [d.line([(0, y), (W, y)], fill=cor, width=3) for y in range(y0, H - 40, esp)]; d.line([(120, 0), (120, H)], fill=(222, 150, 150), width=3); return m, d
def main():
    ft = 'PermanentMarker.ttf'
    m = Image.new('RGB', (1050, 1485), (240, 238, 230)); d = ImageDraw.Draw(m); texto(d, ['Se esta porta', 'estiver aberta,', 'eu dormi.'], 120, 380, 170, 118, fonte=ft); texto(d, ['Está tudo bem.'], 120, 1020, 170, 112, fonte=ft); d.text((820, 1240), 'L.', font=F(ft, 190), fill=TI, anchor='mm'); papel(m, 12, 5).save(T + 'h_porta.png')
    m, d = pauta(1050, 1490); texto(d, ['Todo hospital tem', 'alguém teimoso', 'como eu.'], 160, 360, 172, 104); texto(d, ['Se ele acordar,', 'que ele acenda', 'uma luz.'], 160, 960, 172, 104); papel(m, 12, 6).save(T + 'h_carta.png')
    m = Image.new('RGB', (1000, 1500), (236, 240, 240)); d = ImageDraw.Draw(m); d.rectangle((0, 0, 1000, 300), fill=(34, 104, 140)); d.text((500, 130), 'HRYZ', font=F('Anton.ttf', 150), fill=(240, 246, 248), anchor='mm'); d.text((500, 240), 'HOSPITAL', font=F('BarlowCondensed-Bold.ttf', 74), fill=(200, 226, 236), anchor='mm')
    d.rectangle((270, 370, 730, 960), fill=(150, 186, 198)); g = Image.new('RGB', (460, 590), (150, 186, 198)); dg = ImageDraw.Draw(g); dg.ellipse((100, 90, 360, 400), fill=(46, 32, 28)); dg.rounded_rectangle((40, 400, 420, 700), 110, fill=(64, 142, 150)); dg.rounded_rectangle((120, 250, 340, 470), 80, fill=(46, 32, 28)); m.paste(g.filter(ImageFilter.GaussianBlur(5)), (270, 370)); d.rectangle((270, 370, 730, 960), outline=(90, 110, 118), width=6)
    d.text((500, 1100), 'LÚCIA', font=F('Anton.ttf', 200), fill=(30, 44, 54), anchor='mm'); d.text((500, 1270), 'ENFERMEIRA', font=F('BarlowCondensed-Bold.ttf', 124), fill=(34, 104, 140), anchor='mm'); [d.rectangle((250 + i * 14, 1370, 250 + i * 14 + random.Random(i).choice((4, 7, 10)), 1440), fill=(30, 40, 46)) for i in range(36)]; m.save(T + 'h_cracha.png')
    P = [(['1º dia', 'Quem dorme não acorda.', 'Mandaram todo mundo', 'para casa.', '', 'Eu tenho pacientes.', 'Eu fico.'], ['2º dia', 'O gerador parou.', '', 'Os que dependiam das', 'máquinas eu não consegui', 'salvar.', 'Fiquei segurando a mão.']), (['3º dia', 'Sobrou o rapaz da bicicleta.', 'Ele respira sozinho.', '', 'Coma não é sono.', 'Quem já estava em coma', 'ficou de fora.', 'Ele pode acordar!'], ['4º dia', 'Espalhei despertador pelo', 'andar inteiro.', 'Se eu sento, eu perco.', '', 'Cada vez que toca eu desço', 'e cuido dele.']), (['5º dia', 'Conto histórias para ele.', 'Não sei se ele escuta.'], ['6º dia', 'Está amanhecendo.', 'Troquei o soro, deixei cheio.', 'Deixei água perto da mão.', '', 'Vou subir só para dar corda', 'no despertador.']), ([], [])]
    for i, (a, b) in enumerate(P):
        m = Image.new('RGB', (2200, 1500))
        for k, L in enumerate((a, b)):
            p, d = pauta(1100, 1500)
            if L: r = random.Random(i * 2 + k); d.text((170, 262), L[0], font=F(ft, 96), fill=(150, 40, 36), anchor='ls'); texto(d, L[1:], 160, 440, 172, 71, r=r)
            m.paste(p, (1100 * k, 0))
        a_ = np.asarray(papel(m, 11, 7 + i), np.float32); u = np.abs(np.arange(2200) - 1100) / 120; Image.fromarray(np.clip(a_ * (1 - .45 * np.exp(-u ** 1.2))[None, :, None], 0, 255).astype('u1')).save(T + f'h_caderno{i}.png')
    for n, (fu, tx) in enumerate((((242, 238, 224), (30, 30, 34)), ((226, 238, 240), (24, 40, 60)), ((30, 34, 40), (232, 228, 210)))):
        m = Image.new('RGB', (900, 900), fu); d = ImageDraw.Draw(m)
        for k in range(60): a = k * math.pi / 30; r0 = 392 if k % 5 else 366; d.line([(450 + r0 * math.sin(a), 450 - r0 * math.cos(a)), (450 + 420 * math.sin(a), 450 - 420 * math.cos(a))], fill=tx, width=5 if k % 5 else 13)
        for h in range(1, 13): a = h * math.pi / 6; d.text((450 + 306 * math.sin(a), 450 - 306 * math.cos(a)), str(h), font=F('Oswald.ttf', 96), fill=tx, anchor='mm')
        d.text((450, 606), 'HRYZ', font=F('Anton.ttf', 54), fill=tx, anchor='mm'); m.save(T + f'h_relogio{n}.png')
    m = Image.new('RGB', (1000, 1000), (24, 26, 28)); d = ImageDraw.Draw(m)
    for k in range(41): a = math.radians(-120 + k * 6); r0 = 380 if k % 5 else 340; c = (220, 60, 46) if k < 9 else (236, 236, 226); d.line([(500 + r0 * math.sin(a), 540 - r0 * math.cos(a)), (500 + 420 * math.sin(a), 540 - 420 * math.cos(a))], fill=c, width=6 if k % 5 else 14)
    for a, t, c in ((-120, 'VAZIO', (220, 60, 46)), (120, 'CHEIO', (236, 236, 226)), (0, '1/2', (236, 236, 226))): a = math.radians(a); d.text((500 + 262 * math.sin(a) * (1 if t == '1/2' else 1.02), 540 - 262 * math.cos(a) + (0 if t == '1/2' else -30)), t, font=F('BarlowCondensed-Bold.ttf', 88), fill=c, anchor='mm')
    d.text((500, 860), 'COMBUSTÍVEL', font=F('BarlowCondensed-Bold.ttf', 92), fill=(236, 236, 226), anchor='mm'); d.text((500, 400), 'HRYZ', font=F('Anton.ttf', 70), fill=(110, 170, 200), anchor='mm'); m.save(T + 'h_tanque.png')
if __name__ == '__main__': main()
