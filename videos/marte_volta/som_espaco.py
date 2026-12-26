"""SOM das cenas do espaço (saída 0-5 s, trajetória 4,6-11,6 s, chegada 11,2-15,7 s). uso: python3 som_espaco.py saida.wav [trilha.mp3 início]
Efeitos prontos do Mixkit (mixkit.co/free-sound-effects, licença livre para vídeo; não vão para o Git): midia/som/fx/<título em inglês>.mp3, em velocidade normal.
Reprovados pelo dono: v1 (só zumbido e motor abafado) e v2 (orquestra "Titan" + gravações esticadas e filtradas). Lição: efeito nítido, reconhecível e no volume certo."""
import os, sys, numpy as np
AQ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQ + '/../biblioteca3d/sons'); from mesa import Mesa, ler, filtro, SR
FX = lambda n: AQ + f'/midia/som/fx/{n}.mp3'
def efeitos(m, LIGA=2.5, MARTE=11.35, TOT=15.7):
    def p(n, pico, t, db, ini=0.0, **k):                                                          # põe o pico do efeito no instante t
        t0 = t - pico + ini; corta = max(0.0, -t0); m.por(FX(n), t0 + corta, db, ini=ini + corta, **k)
    m.por(FX('space_ship_hum'), 0, -17, ini=4, ate=LIGA + .3, ataque=.3, soltura=.4, hp=45)                                                                    # nave perto
    p('cinematic_tunnel_reverb_woosh', .6, .75, -5, soltura=.5, pan=(-.6, .6)); p('futuristic_sweep_pass_by', .7, 1.35, -5, pan=(.7, -.5))                       # painel passa pela câmera
    m.por(FX('futuristic_machine_starting'), 1.35, -13, dur=1.2, ataque=.25, soltura=.12)                                                                       # motores armando
    p('movie_trailer_epic_impact', .9, LIGA + .02, -4, soltura=.4); m.por(FX('space_rocket_full_power_turbine'), LIGA - .03, -6, ate=5.0, ataque=.03, soltura=1.5); m.por(FX('space_shuttle_rocket_ignition_start'), LIGA, -5, ini=12, ate=5.2, ataque=.05, soltura=1.7)   # liga
    p('fast_rocket_whoosh', 1.0, 4.85, -1, pan=(.6, -.6))                                                                                                        # sobe para ver de cima
    p('spaceship_engine_whoosh_working', 4.2, 7.3, -7, ini=1.8, ate=10.2, ataque=.6, soltura=1.2, pan=(.5, -.5)); p('futuristic_zoom_move', .5, 5.7, -13)         # nave na trajetória
    for i in range(3): m.por(FX('high_tech_bleep'), 7.05 + i * .16, -17, pan=(-.5, -.3, .1)[i])                                                                   # os nomes aparecem
    p('slow_sweeping_swoosh', 2.1, 10.2, -8, pan=(.4, -.4)); m.por(FX('cinematic_drama_riser'), MARTE - 2.7, -9, ini=23.2, ate=MARTE - .05, ataque=1.2, soltura=.04)   # mergulha em Marte
    p('big_cinematic_impact', 2.1, MARTE + .02, 0, ini=1.9, soltura=1.0); p('cinematic_whoosh_deep_impact', .5, MARTE, -3); p('space_rocket_passing_by', 3.8, 13.1, -4, ini=2.0, ate=TOT, ataque=.5, soltura=1.2, pan=(-.8, .8))   # Marte, e a nave passa
    p('cinematic_whoosh_fast_transition', 1.0, .85, -6, pan=(-.7, .7)); p('cinematic_whoosh_fast_transition', 1.0, 4.85, -2, pan=(.7, -.7)); p('cinematic_whoosh_fast_transition', 1.0, MARTE - .02, -4); p('meteor_whoosh', .3, 12.9, -7, pan=(-.6, .8)); m.por(FX('rocket_ignition_flames'), LIGA, -5, ini=.3, ate=5.0, ataque=.02, soltura=1.4)
    m.mix = filtro(m.mix, hp=38) * .62 + filtro(m.mix, hp=420, lp=9000) * 2.1                      # celular não toca abaixo de ~200 Hz: o corpo do efeito tem de estar nos médios
def rms(a): return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)
def sonoriza(sai, TOT=15.7, MARTE=11.35, trilha=AQ + '/midia/som/mus/epical_drums_01.mp3', ini=-0.5, musica=-13.5, media=-18.0):
    m = Mesa(TOT); efeitos(m, MARTE=MARTE, TOT=TOT)
    if trilha: a = ler(trilha, max(0, ini), TOT); m.por(a, max(0, -ini), musica - rms(a), ataque=.25, soltura=1.2)
    n = int(TOT * SR); f = int(.6 * SR); m.mix[n - f:n] *= np.linspace(1, 0, f)[:, None] ** 1.5; m.mix[n:] = 0; m.finalizar(sai, media=media)
if __name__ == '__main__': sonoriza(sys.argv[1], **(dict(trilha=sys.argv[2], ini=float(sys.argv[3])) if len(sys.argv) > 3 else {}))
