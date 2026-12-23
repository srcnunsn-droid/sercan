"""Bulut yogunlugunu equirect dokuya pisirir (iki motor da bunu kullanir)."""
from common import *
sc,cam=reset(4096,2048,3); sc.cycles.use_denoising=False; sc.view_settings.view_transform='Raw'; sc.view_settings.look='None'
cam.data.type='PANO'; cam.data.panorama_type='EQUIRECTANGULAR'; cam.rotation_euler=(math.pi/2,0,-math.pi/2)  # +X'e bak
t=T(sc.world.node_tree); d=t.tc('Generated'); x,y,z=t.sep(d); p=t.xyz(x,y*-1.,z)  # dogu saga gelsin
w=t.vm('MULTIPLY_ADD',t.noise(p,2.2,4,.5,out=1),(.55,.55,.3),p); x,y,z=t.sep(w); w=t.xyz(x,y,z*1.7)
a=t.noise(w,2.6,10,.62,.25); big=t.noise(p,1.3,3); dens=t.smooth(.50,.78,a+(big-.5)*.45)
t.out(t.n('ShaderNodeBackground',Color=dens,Strength=1.),True)
sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.color_mode='BW'; sc.render.image_settings.quality=93
sc.render.filepath=ASSET('clouds.jpg'); bpy.ops.render.render(write_still=True)
