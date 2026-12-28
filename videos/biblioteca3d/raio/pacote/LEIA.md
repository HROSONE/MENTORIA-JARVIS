# RAIO: motor de luz por raios, no processador
Abre um arquivo do Blender, calcula a luz e entrega as imagens e o vídeo. Não usa placa de vídeo.

- **Linux ou nuvem:** `bash instalar.sh`
- **Windows 10/11:** dois cliques em `instalar.bat`

O instalador baixa sozinho o que falta (bibliotecas Embree e Open Image Denoise e, se não achar, o Blender 4.2), confere a assinatura de cada arquivo e testa com uma cena de prova. Depois é só:

    raio cena.blend --rascunho      rápido, para conferir
    raio cena.blend --final         para entregar
    raio --ajuda

Precisa de processador Intel ou AMD de 2013 em diante (AVX2). Para remover: `bash instalar.sh --desinstalar` ou `instalar.bat -Desinstalar`.
Embree, oneTBB e Open Image Denoise: Intel, licença Apache 2.0. Blender: GPL, baixado do site oficial.
