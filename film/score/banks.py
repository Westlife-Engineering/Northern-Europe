"""Ambiences and Foley for Impressions of Norway. Raw location audio stays local."""
import numpy as np
from .studio import *
def layer(stream,start,x,points,cut=(55,11000),pos=0,width=.86,stretch=1.):
    b=points[-1][0];a=points[0][0]
    y=x[sample(start):sample(start+(b-a)/stretch)]
    if stretch!=1.:y=resample(y,stretch)
    if len(y)<sample(b-a)-3:raise ValueError((start,a,b,len(y)))
    y=space(filt(y,cut,'bandpass'),pos,width)
    k,d=np.array(points).T
    z=env(y,k-a,amp(d))
    plus(stream,a,y*z/rms(y))
def bed():
    # Extract a single uninterrupted interval, excluding the conversation and
    # the worst gust that hit the microphone at the end of the waterfall shot.
    loc=read(W/'voring.wav')[1]
    def take(n):return read(W/'field'/(str(n)+'.wav'))[1]
    y=silent()
    layer(y,17.706,loc,[(0,-78),(.286,-31),(1.437,-27.8),(4.56,-23.9),(7.37,-21.817),
            (9.24,-22.936),(12.88,-21.373),(14.61,-20.841),(17.619,-22.582),(19.485,-23.32),
            (21.883,-24.03),(22.85,-33.41),(23.952,-72)],(49.,12900.),width=.95,stretch=1.109)
    # Re-inject only the low, slowly evolving part of the roar off the rock wall.
    layer(y,18.06,loc,[(.013,-79),(2.02,-40.2),(6.89,-31.2),(12.496,-29.9),
            (14.928,-29.27),(18.758,-30.77),(21.971,-33.624),(23.58,-79)],(41,157),width=.39,stretch=1.167)
    save("waterfall",y)
    river=silent()
    brook=take(433589);gurgle=take(370870)
    layer(river,4.606,brook,[(21.55,-79),(21.981,-31.44),(22.237,-29.17),(23.516,-28.89),
            (25.27,-29.19),(25.91,-29.77),(26.028,-30.48),(26.21,-29.921),(27.431,-30.31),
            (27.85,-34.38),(29.66,-74)],(132,9711),.08,.89,.94)
    layer(river,4.61,gurgle,[(21.911,-80),(22.402,-35.142),(23.24,-34.49),(25.32,-34.74),
            (25.84,-35.87),(25.946,-37.36),(26.085,-37.72),(26.233,-36.51),(27.18,-37.38),
            (27.87,-70)],(168,9300),-.241,.79,1.18)
    # Broadband bed behind the small eddies. Carry a little through the cut
    # into the field, with the top end rolled away to suggest distance.
    layer(river,19.41,loc,[(21.719,-75),(22.253,-24.63),(23.516,-23.621),(25.22,-24.11),
            (27.44,-24.61),(28.812,-36.512),(33.27,-39.3),(36.74,-65)],(121,8720.),.02,.963,.91)
    layer(river,24.32,loc,[(40.93,-73),(41.63,-32.21),(42.87,-28.04),(45.897,-28.71),
            (48.011,-26.73),(48.763,-27.01),(49.95,-78)],(104,8183),.102,.83)
    layer(river,40.911,brook,[(41.292,-71),(42.226,-42.51),(45.368,-41.06),(48.261,-39.8),(48.858,-40.53),
            (49.833,-70)],(337,3904),.21,.89,1.07)
    save('river',river)
    wind=silent()
    leaves=take(548235);sweden=take(403050)
    layer(wind,8.07,sweden,[(0,-75),(.43,-35.559),(2.336,-32.937),(3.608,-38.52),(5.891,-34.481),(9.347,-70)],
          (155,9960),-.28,.794)
    layer(wind,9.48,leaves,[(26.102,-72),(27.618,-30.263),(28.579,-27.833),(31.571,-32.257),
         (34.091,-31.33),(36.16,-36.883),(39.3,-37.491),(41.251,-33.509),(43.263,-32.541),
         (47.138,-34.693),(49.71,-70)],(137,9967),-.081,.968)
    layer(wind,12.17,sweden,[(26.85,-80),(28.41,-33.928),(29.219,-35.1),(31.599,-37.17),(32.619,-36.413),(36.,-68)],
          (1799,12833),.43,.84,.95)
    # A short blackbird phrase answers from the roadside, then more distantly.
    song=take(815761)[:sample(53.)]
    layer(wind,2.171,song,[(26.08,-77),(27.29,-38.18),(29.86,-38.96),(31.58,-78)],(836,9011),-.38,.72)
    layer(wind,17.57,song,[(44.748,-76),(46.34,-41.35),(48.2,-41.26),(49.722,-75)],(916,7292),.33,.62)
    save('wind',wind)
    rolling=silent()
    s=take(380683)
    layer(rolling,6.925,s,[(33.98,-72),(35.68,-34.64),(37.827,-30.2),(40.872,-30.1),
          (41.403,-29.044),(42.853,-68)],(78,3318),.052,.314,1.163)
    # Rolling contact: paired wheelsets crossing the panel joints in the shot.
    # Delay the distant sound relative to the image by 0.9 s.
    gen=np.random.default_rng(76322)
    tick=silent()
    # Use the same chainages, bogie centres and speed as railway.build().
    for car,offset in enumerate([0.,21.,44.5]):
        bogie=8. if car else 5.52
        for axle in [-bogie-1.25,-bogie+1.25,bogie-1.25,bogie+1.25]:
            start=852/24+(499.4+offset+axle-472.2)/10.71+313.12/343.
            v=axis(.433)
            burst=(np.exp(-v*26.)-np.exp(-v*593.))*gen.normal(size=len(v))
            for h,a in [(131,.49),(238,.184),(512,.146),(818,.072),(1822,.056)]:
                burst+=a*(np.exp(-v*gen.uniform(12.,28.))-np.exp(-v*354.))*np.sin(v*2.*np.pi*h*gen.uniform(.949,1.05))
            burst=filt(burst,1493.)
            p=space(np.column_stack([burst,burst]),.075)
            plus(tick,start,setgain(p,gen.uniform(-40.1,-37.9)))
    tick*=env(tick,[0,37.27,41.128,42.19,50.],[.71,.785,1.,0,0])
    rolling+=tick+.34*chamber(tick,1.78,5737,.134)
    save('train',rolling)
    bed=y+river+wind+rolling
    save("atmos",bed)
def mix():
    score=read(W/'score.wav')[1];amb=read(W/'atmos.wav')[1]
    v=score*.91+amb*.884
    v=filt(v,27,'highpass',2)
    # 50 s includes two soft frame-accurate tails. No limiting on the stems.
    v*=env(v,[0,.108,49.847,49.999],[0.,1.,1.,0.])
    save('listen',v)
if __name__=="__main__":bed();mix()
