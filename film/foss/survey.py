"""Auxiliary angles to inspect topology and cross-check positions. Never for the edit."""
from mathutils import Vector
# Camera, target, lens in mm, caption
angles=[
 ((-43,95,195),(-5,-9,121),18,'Fossatromma toward Fossli'),
 ((-107,316,195),(33,-8,134),42,'RV7 reverse'),
 ((55,218,66),(22,2,89),29,'Valley trail reverse'),
 ((50,-34,446),(18,25,80),22,'Aerial directly above'),
 ((88,-119,297),(-43,23,143),26,'Hotel hillside'),
 ((-85,5,217),(6,24,37),18,'Above the stairs'),
 ((82,68,224),(-40,21,125),33,'Water gate and boulders'),
 ((-53,68,213),(103,-19,134),33,'Side fall gorge'),
 ((32,59,286),(15,-103,231),29,'Viewing deck from valley'),
 ((22,-122,257),(18,-95,240),28,'Approach behind camera'),
 ((167,72,315),(-138,213,213),28,'Road and approaches'),
 ((-203,50,314),(-35,-10,129),27,'Stair bridge from the south'),
 ((25,-102,244),(53,740,114),21,'Upper plateau'),
 ((9,-99,242),(20,-96,241.5),37,'Deck from path'),
 ((17,-28,241),(-46,17,127),57,'River, rock and foam')]
def position(scene,index):
 eye,target,lens,label=angles[index-1]
 scene.camera.location=eye
 scene.camera.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
 scene.camera.data.lens=lens
 scene.camera.data.dof.use_dof=False
 print('Survey',label,flush=True)
from math import sin,cos,tan,radians
for eye,az,el,lens in [
 ((18.06,-103.6,242.04),-60,-4,19.5), ((17.98,-104.8,242.01),-62,-5,19.5),
 ((17.79,-105.3,242.01),-68,-5,20.5), ((17.92,-102.85,242.035),-57,-5,19.8),
 ((18.52,-102.05,242.0),-59,-5,20), ((17.93,-101.91,242.09),-55,-5,19.5)]:
 target=tuple(a+b for a,b in zip(eye,(sin(radians(az)),cos(radians(az)),tan(radians(el)))))
 angles.append((eye,target,lens,'Opening • alternative'))
angles.extend([
 ((-278,26,246),(-381,36,191),22,'Old bridge from downstream'),
 ((-320,-135,270),(-227,6,164),24,'Gorge just upstream of the falls'),
 ((-240,165,243),(-99,-31,201),32,'Stair bridge and gorge'),
 ((-130,45,235),(-93,-10,206),21,'Stair bridge from lower end'),
 ((-131,-17,171),(-94,-13,209),23,'Stair bridge from below')])
angles.extend([
 ((20.,-94.84,242.),(21.,134.,1.),71,'The outflow'),
 ((20.,-94.84,242.),(-2.,261.,1.),76,'Lower bend'),
 ((20.,-94.84,242.),(75.,399.,-6.),83,'Lower rapids'),
 ((39.,20.,37.),(12.,129.,-2.),23,'Pool discharge from shore'),
 ((33.,80.,62.),(25.,142.,-1.),31,'Shingle bar from above'),
 ((31.,186.,42.),(13.,80.,-2.),34,'The throat'),
 ((36.,-44.,261.),(-48.,16.,137.),74,'Upper margin'),
 ((109.,-46.,256.),(-47.,36.,151.),57,'Lip with backwall')])
angles.extend([
 ((12.,-101.,261.),(12.,-101.,240.),27,'Vertical view of the path'),
 ((8.,-98.,244.),(16.,-103.,240.8),25,'Return along the path'),
 ((26.,-85.,246.),(12.,-99.,240.),31,'Ledge from the deck'),
 ((16.,-113.,245.),(12.,-101.,241.),32,'Downslope across the path')])
angles.extend([
 ((15.77,-104.01,241.34),(11.98,-101.04,240.101),44,'Puddle and path fork'),
 ((14.51,-100.43,241.08),(11.97,-102.81,240.27),57,'Moss and pebbled edge'),
 ((18.03,-101.89,241.28),(17.41,-100.99,241.36),36,'Mesh and upper frame'),
 ((17.89,-95.65,241.73),(17.41,-95.06,241.43),28,'Welded corner under rail'),
 ((24.37,-91.92,238.28),(11.61,-97.65,238.83),45,'Buttress below the rail'),
 ((8.38,-104.09,241.8),(9.26,-97.74,240.55),33,'Junction facing out'),
 ((10.67,-102.21,240.68),(11.83,-101.83,240.23),53,'Flower and gravel'),
 ((10.11,-101.57,241.34),(18.27,-102.54,241.02),39,'Approach in reverse')])
from placement import CAMERA
for az,el,mm in [(14.8,-31.2,13.28),(13.9,-31.8,14.61),(15.4,-32.05,15.08),
                 (11.7,-32.1,14.6),(12.95,-33.64,15.17),(15.91,-33.91,16.31),
                 (4.83,-48.9,31.8),(7.98,-47.8,27.4),(10.5,-46.6,25.2)]:
 aim=tuple(a+b for a,b in zip(CAMERA,(sin(radians(az)),cos(radians(az)),tan(radians(el)))))
 angles.append((CAMERA,aim,mm,'Lens study over the pool'))
# Angles 56–61 inspect the new break and the three-quarter views of each
# ledge. The last view looks back up the wider bend toward the twin falls.
angles.extend([
 ((-21.,49.,173.),(108.,-28.,177.),48,'Exposed orange face from the west wall'),
 ((40.,135.,84.),(121.,-19.,188.),27,'Eastern shoulder from the bottom of the valley'),
 ((87.,-32.,216.),(132.,26.,214.),35,'Ruptured northern rim'),
 ((58.,189.,153.),(-46.,99.,163.),44,'Fossatromma from the north bank'),
 ((11.,105.,84.),(-45.,99.,180.),31,'Vertical face and pale cap from below'),
 ((35.,261.,62.),(18.,5.,85.),28,'Against the flow')])
