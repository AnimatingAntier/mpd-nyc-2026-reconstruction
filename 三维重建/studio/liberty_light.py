"""Final flagging for the two scales of the model.
All values multiply the intensity of physical fixtures. They are committed
as lamp powers at build time. The blackout cue is applied afterwards.
"""
from rig import *
CLOSE={
 'Reflection on print':2.54,'Upper arm contour':1.007,'Shoulder light':.733,'Storm light':.364,'Cupid bow light':.789,'Scaffold edge':2.21,
 'Rain bounce':.199,'Right construction glow':.194,'Sticker specular':3.83,
 'Watch light':.454,'Head • forehead wash':.34,'Head • chin':.281,
 'Head • contour':.072,'Head • nose strip':1.369,
 'Sleeve • silver':.181,'Sleeve • windward':.216,'Cuff uplight':.113,'Sleeve contour':.146,'Rim needle':.407,'Bronze edge':.634,'Thread of light':.109,'Upper rim':.112,'Hairline':.58,
 'Wet crease':.169,'Dew glints':1.281,'Chin • reflected street':.056,'Top lip left':.81,
 'Copper brow wash':.589,'Nose arris':.621,'Temple • hammer return':1.039,
 'Lower plane • water return':.248,'Crest • parting':.412,'Forehead crease':.576,
 'Ground reflection':.607,'Left brow':.841,'Head • eye':.617,'Eye reflector':.871,'Front apron':.047,'Drainage rake':.467,'Sill cap':.976,
 'Highlight the lip':.184,'Head • hair quarter':.886,'Wet curb return':1.366,
 'Grazing stripe under sleeve':.231,'Diagonal fold':.347,'Top of fabric':4.61,'Needle • rain':1.477}
WIDE={
 'Rain rim':.312,'Face rake':1.087,'Eastern rim':.16,'Basket silver':.36,'West standard wash':.33,
 'Machine wash':.61,'Side of clock':2.18,'One way light':.38,'Rim needle':.432,
 'Bronze edge':.212,'Sleeve • windward':.508,'Rain bounce on folds':.26,
 'Key sliver':.418,'Wet crease':.136,'Dew glints':.307,'Top of fabric':1.63,
 'Ray • high silver':1.84,'Ray • edge':1.376,'Ray • joint':1.948,'East lip':.491,
 'Jaw • silver line':.032,'Face • soft lift':.563,'Basket west':.48,'Basket rim.001':.279,
 'Stem • fine vertical strip':.541,'Stem • east strip':.257,'Bronze • rim light':.527,
 'Temple • arch':.761,'Cheek • reflected street':.341,'Grille left':.831,'Grille right':.569,
 'Copper brow wash':.684,'Nose arris':.951,'Crown • hair crest':1.179,
 'Lower plane • water return':.054,'Crest • parting':.709,'Lantern • eastern rim':1.236,
 'Lantern • dapple':.291,'Hairline on radiance.001':1.319,'Fingertip edge':.366,'Thumb return':.097,'Knuckle rim':.939,
 'Hood glimmer':.968,'Edge • thumb and thenar':.119,'Thumb • grazed from below':.361,
 'Ferrule • along the handle':.43,'Flutes • under the hood':.561,'Ground reflection':.417,
 'Head • chin':.117,'Top lip left':.221,'Head • forehead wash':1.094,'Chin • reflected street':.167,
 'Upper arm contour':.477,'Arm edge east':.69,'Sleeve at wrist':.841,
 'Backlit street':.469,'Rain bounce':.31,
 'Shoulder light':.373,'Basket floor':.863,'West column':.108,'Bin scuff':.927,
 'Hoarding reflection':.009,'Cyclist':.187,'Screen kick':1.253,'Curb left':1.039,
 'A-frame edge':.619,'Display backlight':.317,'Crossing spill':1.534,
 'Bicycle glint':.397,'Rear bicycle':.433,'Mixer box':.649,'Kicker plate':.317,'Frontal edge':1.767,
 'Cuff uplight':.117,'Sleeve contour':.466,'Crown inner arch':.064,'Crown side light':2.349,
 'Flange':.881,'Wet bin':.271,'Side of clock.001':1.15,'Dome • silver':.736,
 'Jaw • silver':.367,'Face bounce':.346,'Head • nose strip':.971,
 'Silhouette • road trestle':2.139,'Pave sheen':.881,'Pave kicker':1.28,'Head • eye':1.78,'Wet eye return':1.495,'High silver':1.298,'Rain wall':1.181,'Temple light':1.198,'Eye reflector':2.078,'Overhead light':1.613,'Index sign':.191,'Signal shell':.781,'Curb rim':.719,'Slide along thumb':.971,'Mouth  /  上唇明暗交界':1.491,'Scaffold edge':.614}
def flag(near):
    settings=CLOSE if near else WIDE
    for o in G.lights.objects:
        if o.type!='LIGHT' or o.name not in settings:continue
        o.data.energy*=settings[o.name]
    if near:
        for node in bpy.context.scene.objects:
            if node.name.startswith('Mantle • main volume'):
                node.location.x-=.237
            if node.name.startswith('Strut') and getattr(node.parent,'name','')=='Chain link':
                node.scale.x*=.79;node.scale.y*=.79
        # A long reflector runs parallel to the windward side, never
        # illuminating the far cheek or the nearer lip of the kerb.
        c=bpy.data.collections.new('Copper • windward arm only')
        for ob in bpy.context.scene.objects:
            if ob.name.startswith('Arm •') and ob.type=='MESH':c.objects.link(ob)
        q=area('Far shoulder reflector',(-7.866,2.841,2.41),(-6.074,4.853,2.979),74.,.364,1.436)
        q.light_linking.receiver_collection=c
        q=area('Sleeve wall',(-6.669,4.887,3.289),(-5.511,4.04,2.41),64.,.141,1.036)
        q.light_linking.receiver_collection=c
        q=area('Key for biceps',(-10.476,4.116,2.016),(-7.371,5.418,2.441),431.,.517,1.61)
        q.light_linking.receiver_collection=c
