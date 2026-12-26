# Conferência da narração cortada (repetição, gagueira, palavra comida). Modelo: onnx-community/wav2vec2-large-xlsr-53-portuguese-ONNX (model.onnx + vocab.json na pasta atual); ~4 min com 3 processos.
# transcrição literal (letra a letra, sem modelo de língua): mostra gagueira e palavra dobrada que o whisper esconde. uso: ctc.py k n
import sys,json,wave,numpy as np,onnxruntime as ort
k,n=int(sys.argv[1]),int(sys.argv[2]); V='/tmp/claude-0/s/667494073717/scratchpad/crime/voz/'
w=wave.open(V+'v16_novo.wav'); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
v={i:c for c,i in json.load(open('vocab.json')).items()}; C=json.load(open(V+'cortes.json'))['C']
o=ort.SessionOptions(); o.intra_op_num_threads=1; s=ort.InferenceSession('model.onnx',o,providers=['CPUExecutionProvider']); inp=[i.name for i in s.get_inputs()]; R=[]
for q in range(k,len(C),n):
    c=C[q]; a=x[max(0,int((c['t0']-.05)*16000)):int((c['t1']+.05)*16000)]; a=(a-a.mean())/(a.std()+1e-7)
    f={'input_values':a[None].astype(np.float32)}
    if 'attention_mask' in inp: f['attention_mask']=np.ones((1,len(a)),np.int64)
    y=s.run(None,f)[0][0].argmax(1); t='';u=-1
    for i in y:
        if i!=u and i>3: t+=' ' if v[i]=='|' else v[i]
        u=i
    R.append((q,c['trecho'],round(c['t0'],2),round(c['t1']-c['t0'],2),t)); json.dump(R,open(f'r{k}.json','w'),ensure_ascii=False)
