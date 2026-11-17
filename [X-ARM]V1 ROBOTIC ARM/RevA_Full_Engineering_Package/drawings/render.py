"""Draw CAD-derived views plus kinematic/engineering figures, headless Matplotlib."""
from pathlib import Path
import json,sys,math,textwrap
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'control'))
from kinematics import P,points,fk
G=json.loads((ROOT/'drawings/cad_geometry.json').read_text())
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9})
for pose,parts in G['assemblies'].items():
    fig=plt.figure(figsize=(10,8),facecolor='#f8fafc');ax=fig.add_subplot(111,projection='3d')
    allv=[]
    for p in parts:
        v=np.array(p['vertices']);f=np.array(p['faces']);allv.append(v)
        color='#159c9a'
        if any(k in p['name'] for k in ('Servo','Horn')):color='#384454'
        if any(k in p['name'] for k in ('Bearing','Pin','Washer')):color='#a5b4c6'
        if 'Pad' in p['name']:color='#eea43b'
        if 'Tendon' in p['name']:color='#bf3b44'
        collection=Poly3DCollection(v[f],facecolor=color,edgecolor=(0,0,0,.07),linewidth=.15)
        ax.add_collection3d(collection)
    v=np.vstack(allv);lo=v.min(0);hi=v.max(0);center=(lo+hi)/2;half=(hi-lo).max()*.58
    ax.set(xlim=(center[0]-half,center[0]+half),ylim=(center[1]-half,center[1]+half),zlim=(max(0,center[2]-half),center[2]+half))
    ax.set_box_aspect((1,1,1));ax.view_init(24,-58);ax.set_xlabel('X mm');ax.set_ylabel('Y mm');ax.set_zlabel('Z mm')
    fig.suptitle('MOR-ARM / '+pose.upper()+' / REV A',fontsize=20,fontweight='bold')
    fig.text(.08,.04,'CAD-derived geometry. Prototype review only. Purchased interfaces require measurement.',fontsize=10)
    fig.savefig(ROOT/'drawings'/f'assembly_{pose}.png',dpi=160,bbox_inches='tight');plt.close(fig)

with PdfPages(ROOT/'drawings/part_drawings.pdf') as pdf:
    for p in G['parts']:
        fig,axes=plt.subplots(1,3,figsize=(11.7,8.3))
        for ax,inds,title in zip(axes,[(0,1),(0,2),(1,2)],['TOP X-Y','FRONT X-Z','SIDE Y-Z']):
            total=[]
            for edge in p['edges']:
                a=np.array(edge);ax.plot(a[:,inds[0]],a[:,inds[1]],color='#17333f',lw=.6);total.append(a[:,inds])
            verts=np.vstack(total);lo=verts.min(0);hi=verts.max(0);span=hi-lo
            pad=max(span.max()*.15,3)
            ax.annotate('',(lo[0],lo[1]-pad),(hi[0],lo[1]-pad),arrowprops={'arrowstyle':'<->','lw':.7})
            ax.text((lo[0]+hi[0])/2,lo[1]-pad*1.35,f'{span[0]:.2f} mm',ha='center')
            ax.annotate('',(hi[0]+pad,lo[1]),(hi[0]+pad,hi[1]),arrowprops={'arrowstyle':'<->','lw':.7})
            ax.text(hi[0]+pad*1.2,(lo[1]+hi[1])/2,f'{span[1]:.2f} mm',rotation=90,va='center')
            ax.set_aspect('equal');ax.set_xlim(lo[0]-pad,hi[0]+pad*2.5);ax.set_ylim(lo[1]-pad*2.5,hi[1]+pad)
            ax.set_title(title);ax.set_axis_off()
        fig.suptitle(p['name']+'  |  MOR-ARM REV A',fontsize=16)
        note='PROTOTYPE ENVELOPE DRAWING — mm; not a fully toleranced production drawing. Local CAD coordinates. '+(p['note'] or 'PETG printed part. Refer to source and interface register.')
        fig.text(.05,.10,'\n'.join(textwrap.wrap(note,145)),fontsize=9)
        fig.text(.05,.04,f'Solid-density estimate {p["mass_g"]:.2f} g | General prototype target +/-0.3 mm | Clearance holes M3: 3.4 mm; M4: 4.4 mm\nBearing seats 16.3 mm require fit coupon; all purchased shaft, ear, spline and fastener fits require confirmation.',fontsize=9)
        pdf.savefig(fig);fig.savefig(ROOT/'drawings'/(p['name']+'.svg'));plt.close(fig)

# Dimensioned kinematic plan: actual axis spacings and datum, independently from envelopes.
fig,axes=plt.subplots(1,2,figsize=(12,6))
for ax,pose,title in zip(axes,[P['home_deg'],P['stow_deg']],['HOME','STOW']):
    pts=np.array(points(pose));ax.plot(pts[:,0],pts[:,2],'-o',lw=7,color='#178e8c')
    ax.plot([-48,48],[0,0],lw=12,color='#384454')
    for i,label in enumerate(['shoulder','elbow','wrist','TCP']):ax.annotate(label,(pts[i,0]+5,pts[i,2]+5))
    for i,L in enumerate([95,80,50]):
        mid=(pts[i]+pts[i+1])/2;ax.text(mid[0]+4,mid[2],f'{L} mm',color='#12394e')
    ax.set(xlim=(-55,235),ylim=(-5,235),xlabel='radial X (mm)',ylabel='Z from mounting plane (mm)',title=title+' '+str(pose[:4]));ax.grid(alpha=.2);ax.set_aspect('equal')
fig.suptitle('Axis geometry — yaw at origin; pitch axes parallel Y; shoulder Z=85 mm',fontsize=14)
fig.tight_layout();fig.savefig(ROOT/'drawings/axis_dimensions.svg');fig.savefig(ROOT/'drawings/axis_dimensions.png',dpi=150);plt.close(fig)

# Workspace is geometric and subject to torque/collision restrictions.
pts=[]
for s in np.linspace(5,125,35):
    for e in np.linspace(-135,0,35):
        w=-s-e
        if -85<=w<=85:pts.append(fk([0,s,e,w])[:3])
pts=np.array(pts);fig,ax=plt.subplots(figsize=(7,5));ax.scatter(pts[:,0],pts[:,2],s=3,alpha=.4)
ax.set(title='Geometric planar workspace, horizontal tool pitch\nNOT a payload or collision-approved envelope',xlabel='radial X mm',ylabel='Z mm');ax.set_aspect('equal');ax.grid(alpha=.2)
fig.savefig(ROOT/'drawings/workspace.png',dpi=160,bbox_inches='tight');plt.close(fig)
print('CAD-derived PNG previews, per-part SVG envelope drawings, multipage PDF and axis/workspace figures generated')
