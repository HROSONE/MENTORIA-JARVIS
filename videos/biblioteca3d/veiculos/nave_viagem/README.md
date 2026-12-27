# Nave de viagem HRYZ (60 m)

Nave de ida a Marte, feita no Blender: cápsula, casa com janelas acesas, treliça com 4 tanques, 2 asas solares, radiadores, antena e 3 motores. 46 mil triângulos, 15 malhas (uma por material).

- `texturas.py` → `tex/` (casco com chapas, rebites e a marca HRYZ ANIMATION de pé dos dois lados; manta amassada; células solares)
- `criar_nave.py` → `nave_viagem.glb`: `blender -b --python criar_nave.py`
- No Three.js o nariz aponta para **-Z**, asas em X, motores em z = +27,4. 1 unidade = 1 m.
- Materiais úteis: `janela` (acesa, cor de lâmpada), `luz_verde`, `luz_vermelha`.
- Fogo dos motores no vácuo, sombra e reflexo do planeta: ver `videos/marte_volta/js/espaco.js`.
