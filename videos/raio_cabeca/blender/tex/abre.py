#!/usr/bin/env python3
"""as placas, a marca e o chão quadriculado ficam no Git em .webp sem perda; os programas leem .png: este script abre todos"""
import glob, os; from PIL import Image
for f in glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/*.webp'): Image.open(f).save(f[:-5] + '.png'); print(f[:-5] + '.png')
