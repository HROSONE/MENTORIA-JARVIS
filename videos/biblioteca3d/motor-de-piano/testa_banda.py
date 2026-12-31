"""Confere a leitura da banda: python3 testa_banda.py"""
import os, unittest
import banda, piano


def le(t):
    return piano.ler_texto(t)


def vozes(t):
    return {v.nome: v for p in le(t)[1] for v in p['vozes'].values()}


class Banda(unittest.TestCase):
    def test_nomes(s):
        for nome, quer in {'violino': 'violino', 'Violinos 2': 'violinos', 'viola': 'viola', 'cello': 'violoncelo', 'contrabaixo': 'contrabaixo', 'flauta (melodia)': 'flauta', 'french horn': 'trompa',
                           'trompete': 'trompete', 'cordas': 'cordas', 'direita': 'piano', 'esquerda': 'piano', 'melodia': 'piano', 'baixo': 'piano', 'piano': 'piano', 'violão': 'piano', 'acordes': 'piano'}.items():
            s.assertEqual(banda.instrumento(nome)[0], quer, nome)
        s.assertEqual(banda.instrumento('violinos pizzicato'), ('violinos', 'pizz'))

    def test_texto_de_ia(s):
        g, p, a = le('Claro! Aqui está:\n```\ntitulo: X\ncompasso: 4\n[Parte 1]\n**Violino:** A4:2 B4:2 |\n- Flauta 1: C5:4 |\nCello: C3:4 |\nBateria: rock\n```\nEspero que goste!')
        s.assertEqual([v.inst for v in p[0]['vozes'].values()], ['violino', 'flauta', 'violoncelo', 'bateria'])
        s.assertEqual(a, [])

    def test_nome_sozinho_na_linha(s):
        v = vozes('[a]\nviolino:\nA4:2 B4:2 |\n[trompa]\nC3:4 |')
        s.assertEqual([x.inst for x in v.values()], ['violino', 'trompa'])

    def test_parte_com_nome_de_instrumento(s):
        g, p, a = le('[solo de violino]\nviolino: A4:4 |\n[entram os metais]\nmetais: C4:4 |')
        s.assertEqual([x['nome'] for x in p], ['solo de violino', 'entram os metais'])

    def test_tom_da_musica_nao_e_tambor(s):
        g, p, a = le('tom: Am\ntonalidade: Dó maior\n[a]\ndireita: C4:4 |')
        s.assertEqual(len(p), 1); s.assertEqual(list(p[0]['vozes']), ['direita'])
        s.assertEqual(vozes('[a]\ntom: x..x..x.')['tom'].inst, 'bateria')

    def test_quadradinhos(s):
        v = vozes('[a]\ndireita: C4:4 | C4:4 |\nbumbo: X... x... X... x...\nchimbal: x.o. x.o. x.o. x.o. x2')
        s.assertEqual([float(e[0]) for e in v['bumbo'].ev], [0, 1, 2, 3, 4, 5, 6, 7])        # repete até a parte acabar
        s.assertEqual(sum(banda.PECAS[e[2][0]] == 'chimbal-aberto' for e in v['chimbal'].ev), 8)
        t = vozes('[a]\ncaixa: | x..x..x..x.. |')['caixa']                                   # 12 num compasso = tercinas
        s.assertEqual([float(e[0]) for e in t.ev], [0, 1, 2, 3])

    def test_ritmo_e_virada(s):
        v = vozes('[a]\ndireita: C4:4 x8\nbateria: rock x3 virada')['bateria']
        s.assertEqual(v.t, 32)
        pratos = [float(e[0]) for e in v.ev if banda.PECAS[e[2][0]] == 'prato']
        s.assertEqual(pratos, [16])                                                          # prato depois da virada
        s.assertEqual(vozes('[a]\ncompasso: 3\ndireita: C4:3 | C4:3 |\nbateria: valsa')['bateria'].t, 6)
        s.assertEqual(vozes('[a]\nbateria: jazz x2')['bateria'].t, 8)

    def test_peca_por_peca(s):
        v = vozes('[a]\nbateria: bumbo+chimbal:1/2 chimbal caixa+chimbal! chimbal')['bateria']
        s.assertEqual([len([1 for e in v.ev if e[0] == t]) for t in (0, .5, 1, 1.5)], [2, 1, 2, 1])

    def test_crescendo_na_bateria(s):
        v = vozes('[a]\ndireita: C4:4 x4\nbumbo: @p>f:16 x...x...x...x...')['bumbo']
        s.assertLess(v.vel(0), v.vel(8)); s.assertLess(v.vel(8), v.vel(16))

    def test_jeitos(s):
        v = vozes('[a]\nviolinos: @pizz A4:1 B4 @arco C5 D5 |')['violinos']
        s.assertEqual([(float(t), j) for t, j in v.modos], [(0, 'pizz'), (2, 'longo')])

    def test_avisos(s):
        msg = ' '.join(a['msg'] for a in le('instrumento: violino\n[a]\nflauta: C2:4 |\nsaxofone: C4:4 |\nbateria: rock banana')[2])
        for x in ('violino:', 'passa do alcance', 'ainda não tenho "saxofone"', 'banana'):
            s.assertIn(x, msg)

    def test_alcance(s):
        for i in list(banda.INST) + list(banda.GRUPO):
            a, b = banda.alcance(i)
            for n in range(0, 128):
                s.assertTrue(a <= banda.cabe(i, n) <= b)
                if i in banda.GRUPO:
                    q = banda.quem(i, banda.cabe(i, n)); s.assertTrue(banda.INST[q][0] <= banda.cabe(q, banda.cabe(i, n)) <= banda.INST[q][1])

    def test_sons_no_lugar(s):
        t = banda.tabela()
        for i, js in t['instrumentos'].items():
            for j, d in js.items():
                for e in d['sons']:
                    s.assertTrue(os.path.exists(f'{banda.SONS}/{i}/{j}_{e["n"]:03d}_{e["c"]}{"ab"[e["r"]]}.opus'))
        for p in banda.PECAS:
            for e in t['bateria'][p]:
                s.assertTrue(os.path.exists(f'{banda.SONS}/bateria/{p}_{e["c"]}{"abcd"[e["r"]]}.opus'))


if __name__ == '__main__':
    unittest.main()
