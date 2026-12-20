"""Native 4K crop comparisons to judge noise, denoising and preserved texture."""
from pathlib import Path
import cv2, numpy as np,sys
cv2.setNumThreads(2)
root=Path('work/foss')
out=root/'compare'
out.mkdir(exist_ok=True)
A,B=sys.argv[1:3]
for f,crops in [(390,[(1480,780),(510,1510),(2140,1370)]),(175,[(485,720),(2270,352),(1840,1230)])]:
 a,b=[cv2.imread(str(root/key/f'{f:04}.png'),cv2.IMREAD_UNCHANGED).astype('f')/257. for key in (A,B)]
 d=np.abs(a-b)
 print(f,np.mean(d),np.percentile(d,[50,90,99,99.9,100]),np.mean(d>4.),flush=True)
 board=[]
 for left,top in crops:
  images=[]
  for label,exposure in [(A,a),(B,b),('Abs. difference x8',d*8.)]:
   box=exposure[top:top+312,left:left+603].copy()
   line=np.zeros((32,603,3),'uint8')+18
   cv2.putText(line,f'{f:04}   {label}   @ {left}, {top}',(9,22),cv2.FONT_HERSHEY_DUPLEX,.48,(238,224,211),1,cv2.LINE_AA)
   images.append(np.vstack([line,box]))
  board.append(np.hstack(images))
 cv2.imwrite(str(out/f'{A}-{B}-{f:04}.png'),np.clip(np.vstack(board),0.,255.).astype('uint8'))
