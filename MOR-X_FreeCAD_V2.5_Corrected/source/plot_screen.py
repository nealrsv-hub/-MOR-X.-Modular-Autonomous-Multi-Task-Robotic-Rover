"""Plot numerical shoulder and drive cases using the existing WSL Matplotlib runtime."""
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from engineering_screen import ROOT, S1, evaluate, route


def main():
    evidence = json.loads((ROOT/'analysis/engineering_screen.json').read_text())
    config = evidence['shoulder']['raised_pin_concept']
    raised = (config['rate_N_per_mm'], config['free_eye_spacing_mm'], *config['anchor_relative_to_shoulder_x_z_mm'])
    pose = route()
    figure, axes = plt.subplots(1, 2, figsize=(11, 4.8), width_ratios=(1.25,1), layout='constrained')
    for name, options, color in [('Stock arm',None,'#244e65'),('Stiffer spring at existing pins',(1,28),'#ab6234'),
                                 ('Raised-pin concept',raised,'#187c68')]:
        torque = [evaluate(q,.05,options)['shoulder_screen_Nm'] for q in pose]
        axes[0].plot(range(len(torque)),torque,label=name,color=color,lw=2.1)
    axes[0].axhline(S1,ls='--',lw=1.1,color='#aa3742',label='Provisional shoulder limit')
    axes[0].set(title='Shoulder screen with 50 g payload', ylabel='Screened torque (N·m)',
                xticks=[0,70,141], xticklabels=['Stow','Home','Forward reach'])
    axes[0].legend(fontsize=8,loc='upper left')
    drive = evidence['drive']['cases']
    bar = axes[1].bar(['Forward\n5° grade','Sideways\n5° grade','Spin\nlevel'],[value['with_1_5_margin_Nm'] for value in drive],color=['#244e65','#ab6234','#187c68'],width=.64)
    axes[1].bar_label(bar,fmt='%.3f',padding=4,fontsize=9)
    axes[1].set(title='Drive requirement with 1.5× reserve',ylabel='Wheel torque (N·m)',ylim=(0,.43))
    for ax in axes:
        ax.grid(axis='y',color='#dce6ea',lw=.7)
        ax.set_axisbelow(True)
        ax.spines[['right','top']].set_visible(False)
    figure.suptitle('MOR-X V2.5  |  Analytical screens',fontweight='bold',fontsize=17,color='#17323f')
    figure.savefig(ROOT/'analysis/engineering_screens.png',dpi=175,facecolor='white')
    plt.close(figure)


if __name__ == '__main__':
    main()
