"""Local, private reference boards. Keep these and their inputs out of the film."""
from pathlib import Path
import argparse
from PIL import Image, ImageDraw, ImageFont

WORK=Path('work/falls')
# Hand-matched approximate views, in the 1920 x 1080 HLG review frames.
# The camera tracks and focal lengths differ, so never stretch to register.
DETAILS={
    'lip':    ('Boulders and lip',175,47,(32,574,438,772)),
    'chute':  ('Entrained air',260,41,(246,478,694,908)),
    'pool':   ('Plunge pool',348,41,(434,532,1122,1080)),
    'pair':   ('Both falls',390,33,(167,501,1325,1080)),
    'shelf':  ('Side channel',390,45,(1010,138,1750,707)),
    'feeder': ('Upper fissure',528,52,(1377,196,1837,1080)),
    'wide':   ('Valley and falls',390,33,None),
    'turn':   ('Following the valley',457,49,None),
    'road':   ('Upper valley',528,52,None),
}

# Saved detail tests. The independently evolving terrain can also change.
HISTORY={
    'bounce':('Plunge pool   /   transparent paths', 'pool/0348.png',
              'proof15','proof15t96',(480,234,1190,901)),
    'centre':('Side impact   /   radial coordinates', 'pool/0348.png',
              'proof18','proof19',(1060,846,1570,1226)),
    'crest': ('Reverse check   /   shallow boulder', 'full/0006.png',
              'survey15','survey19',(837,521,1217,807)),
    'bank':  ('Lip   /   aeration against the far bank', 'lip/0175.png',
              'proof16','proof19',(186,10,1418,687)),
    'spray': ('Waterline   /   drops and entrained air', 'lip/0175.png',
              'proof20','proof21',(103,70,721,568)),
    'wake':  ('Boulders   /   two lee eddies', 'lip/0175.png',
              'proof22','native25',(129,0,1186,558)),
}


def image(path,box=None):
    with Image.open(path) as opened:
        im=opened.convert('RGB')
    return im.crop(box) if box else im


def board(out,name,heading,left,right):
    tw,th=1130,880
    ims=[]
    for label,im in [left,right]:
        scale=min(tw/im.width,th/im.height)
        ims.append((label,im.resize((round(im.width*scale),round(im.height*scale)),Image.Resampling.LANCZOS)))
    w=max(im.width for _,im in ims)
    h=max(im.height for _,im in ims)
    panel=Image.new('RGB',(w*2+60,h+128),'#12191e')
    draw=ImageDraw.Draw(panel)
    def text(x,y,t,size,fill):
        draw.text((x,y),t,font=ImageFont.load_default(size=size),fill=fill)
    text(20,12,heading,28,'#eef5f2')
    for k,(label,im) in enumerate(ims):
        x=20+k*(w+20)
        text(x,53,label,20,'#acd7ca')
        panel.paste(im,(x+(w-im.width)//2,86+(h-im.height)//2))
    text(20,h+97,'Private review   /   Approximate camera match   /   Aspect ratios preserved',17,'#a1b0b7')
    panel.save(out/f'{name}.jpg',quality=96,subsampling=0)
    panel.thumbnail((1300,570))
    panel.save(out/f'{name}-small.jpg',quality=93)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('renders',type=Path)
    parser.add_argument('--out',type=Path,default=WORK/'compare/boards')
    parser.add_argument('--full',type=Path)
    parser.add_argument('--before',type=Path)
    parser.add_argument('--history',action='store_true')
    args=parser.parse_args()
    if not args.out.resolve().is_relative_to(WORK.resolve()):
        parser.error('Private reference boards belong in work/falls')
    args.out.mkdir(parents=True,exist_ok=True)
    for name,(heading,f,t,box) in DETAILS.items():
        area=name if box else 'full'
        folder=args.renders if box else args.full or args.renders
        path=folder/area/f'{f:04d}.png'
        if not path.exists():
            print('Skipping absent',path)
            continue
        left=(f'Fossli   /   original HLG at about {t} s   /   SDR preview',
              image(WORK/f'compare/hlg/p{t}.jpg',box))
        im=image(path)
        right=(f'Blender   /   {folder.name}   /   frame {f}   /   {im.width} x {im.height}',im)
        board(args.out,name,heading,left,right)
        if args.before and (p:=args.before/area/path.name).exists():
            a=(f'Blender   /   {args.before.name}   /   frame {f}',image(p))
            board(args.out,name+'-change',heading,a,right)
    if args.history:
        for name,(title,sub,ver1,ver2,box) in HISTORY.items():
            a,b=WORK/ver1/sub,WORK/ver2/sub
            if a.exists() and b.exists():
                board(args.out,'fix-'+name,title,(ver1,image(a,box)),(ver2,image(b,box)))


if __name__=='__main__':
    main()
