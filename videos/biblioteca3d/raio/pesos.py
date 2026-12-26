# tira da biblioteca do OIDN 2.3 (Apache 2.0) os pesos da rede de limpeza (cor + albedo + relevo) e grava como arquivo solto
import struct,sys
b=open(sys.argv[1],'rb').read(); alvo={'rapida':641480,'media':1841160}
def nomes(i):
    p=i+struct.unpack_from('<Q',b,i+4)[0]; n=struct.unpack_from('<I',b,p)[0]; p+=4; fim=0; r=[]
    for _ in range(n):
        l=struct.unpack_from('<H',b,p)[0]; nm=b[p+2:p+2+l].decode(); p+=2+l; nd=b[p]; sh=struct.unpack_from('<%dI'%nd,b,p+1); p+=1+5*nd+1+8; r.append((nm,sh))
    return r,p-i
# ordem na biblioteca: hdr (3 canais), hdr_alb (6), hdr_alb_nrm (9) = a primeira de 9 canais de cada tamanho
for q,arq in (('rapida','limpa_rapida.tza'),('media','limpa_media.tza')):
    i=0
    while True:
        i=b.find(b'\xd7\x41\x02\x00',i); assert i>=0
        t=struct.unpack_from('<Q',b,i+4)[0]
        if t+i<len(b) and abs(t-alvo[q])<3000:
            try: r,f=nomes(i)
            except Exception: i+=4; continue
            if len(r)==32 and r[0][1][1]==9: open(sys.argv[2]+'/'+arq,'wb').write(b[i:i+f]); print(arq,hex(i),f); break
        i+=4
