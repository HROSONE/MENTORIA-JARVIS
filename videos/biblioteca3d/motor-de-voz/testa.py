#!/usr/bin/env python3
"""Testes rápidos do leitor de roteiro (sem modelo): python3 testa.py"""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
import roteiro, voz
roteiro.vozes = lambda: ['davi', 'lia']


class T(unittest.TestCase):
    def test_dialogo(s):
        d, l = roteiro.le('titulo: Oi\n# nota minha\nDavi (triste): Fui embora.\nE não voltei.\npausa: 1,5\nlia: Tá bom.')
        s.assertEqual(d['titulo'], 'Oi')
        s.assertEqual([(x['tipo'], x.get('voz'), x.get('jeito')) for x in l], [('fala', 'davi', 'triste'), ('pausa', None, None), ('fala', 'lia', 'narrador')])
        s.assertEqual(l[0]['texto'], 'Fui embora. E não voltei.'); s.assertEqual(l[1]['segundos'], 1.5)

    def test_dois_pontos_na_fala(s):
        _, l = roteiro.le('davi: Ele disse: vem.\nResultado: ninguém foi.')
        s.assertEqual(l[0]['texto'], 'Ele disse: vem. Resultado: ninguém foi.')

    def test_canto(s):
        _, l = roteiro.le('lia (canta, 90): Vem pro mar, vi-da | A3 B3:1 C#4:2 -:1 A3:.5 G3:1.5')
        s.assertEqual(l[0]['bpm'], 90); s.assertEqual([a for a, _ in l[0]['silabas']], ['Vem', 'pro', 'mar,', 'vi', 'da'])
        s.assertEqual([n for n, _ in l[0]['notas']], [57, 59, 61, None, 57, 55])

    def test_canto_livre(s):
        _, l = roteiro.le('davi (canta): Vem pro mar.')
        s.assertEqual((l[0]['tipo'], l[0]['jeito'], l[0]['texto']), ('fala', 'canta', 'Vem pro mar.'))

    def test_erros_claros(s):
        for t, diz in [('zeca (triste): oi', 'não tenho a voz'), ('davi (feliz): oi', 'não tenho o jeito'), ('oi', 'diz quem fala'), ('', 'vazio'), ('pausa: 2', 'vazio'),
                       ('davi (canta): oi vi-da | A3', '3 sílabas'), ('davi (canta): oi | H3', 'nota'), ('davi (canta): oi | A3 | B3', 'barra'), ('davi: oi\npausa: x', 'segundos'), ('davi (canta, 5): oi | A3', 'andamento')]:
            with s.assertRaises(roteiro.Erro, msg=t) as e:
                roteiro.le(t)
            s.assertIn(diz, str(e.exception))

    def test_texto_comprido(s):
        t = 'Era uma vez uma formiga, que andava, andava, e nunca chegava. ' * 12
        p = roteiro.pedacos(t); s.assertTrue(all(len(x) <= 230 for x in p)); s.assertEqual(' '.join(p).split(), t.split())
        g = 'palavra ' * 200; p = roteiro.pedacos(g); s.assertTrue(all(len(x) <= 230 for x in p)); s.assertEqual(' '.join(p).split(), g.split())

    def test_conta_erros(s):
        s.assertEqual(voz.erradas('Oi, tudo bem?', 'oi tudo bem'), 0); s.assertAlmostEqual(voz.erradas('um dois três quatro', 'um dois quatro'), .25)
        s.assertEqual(voz.erradas('Vou pra lá às seis horas, em mil novecentos e noventa e nove.', 'Vou para lá às 6 horas em 1.999'), 0)
        s.assertEqual(voz.erradas('Quando a maré voltar', 'Quando a mar é voltar.'), 0)
        s.assertEqual([voz.extenso(n) for n in (0, 14, 21, 100, 101, 1000, 1500, 2026, 2345)], ['zero', 'quatorze', 'vinte e um', 'cem', 'cento e um', 'mil', 'mil e quinhentos', 'dois mil e vinte e seis', 'dois mil trezentos e quarenta e cinco'])

    def test_legenda(s):
        s.assertEqual(voz.legenda([{'inicio': 0, 'fim': 3661.5, 'texto': 'Oi.'}]), '1\n00:00:00,000 --> 01:01:01,500\nOi.\n')


if __name__ == '__main__':
    unittest.main()
