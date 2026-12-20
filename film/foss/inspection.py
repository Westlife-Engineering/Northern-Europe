"""Native-scale crops used to review the two render snapshots before production."""
from pathlib import Path
from PIL import Image,ImageDraw
root=Path("work/foss")
out=root/"compare"
for key,versions,frame,boxes in [
 ("verge",("v22uhd28","v23uhd28"),1,[(124,1665),(1278,354),(2140,1795)]),
 ("crown",("v20uhd28","v22uhd28"),175,[(706,366),(1036,534)])]:
 canvas=Image.new("RGB",(1464,383*len(boxes)),"#131419")
 draw=ImageDraw.Draw(canvas)
 for j,v in enumerate(versions):
  src=Image.open(root/v/f"{frame:04}.png").convert("RGB")
  for i,(x,y) in enumerate(boxes):
   draw.text((j*732+8,i*383+5),f"{v}   F{frame}   1:1 @ ({x}, {y})",fill="#d9e3eb",font_size=16)
   canvas.paste(src.crop((x,y,x+732,y+352)),(j*732,i*383+31))
 canvas.save(out/(key+"-native.png"))
