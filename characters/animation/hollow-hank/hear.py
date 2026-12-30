import sherpa_onnx,soundfile as sf,glob,sys
from scipy.signal import resample_poly
import steps as Z
d='sherpa-onnx-whisper-base.en/'; R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'base.en-encoder.int8.onnx',decoder=d+'base.en-decoder.int8.onnx',tokens=d+'base.en-tokens.txt',num_threads=1)
x,sr=sf.read(sys.argv[1]); x=resample_poly(x.mean(1),1,3).astype('f4')
for e in Z.EV:
    if e['kind']=='say': s=R.create_stream(); s.accept_waveform(16000,x[max(0,int((e['t']-.15)*16000)):int((e['end']+.15)*16000)]); R.decode_stream(s); print(e['text'],'  ->  ',s.result.text.strip())
