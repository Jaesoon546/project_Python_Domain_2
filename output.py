"""표·그림·해석을 동일한 출력 폴더에 기록한다."""
from pathlib import Path
import sys
import shutil
from importlib.metadata import version
import matplotlib.pyplot as plt
from IPython.display import display, Image

OUT = Path('results')
OUT.mkdir(exist_ok=True)
PACKAGES = ['numpy','pandas','scipy','matplotlib','statsmodels','ipython']
ENV = '\n'.join(f'{name}=={version(name)}' for name in PACKAGES)
(OUT/'environment.txt').write_text(sys.version+'\n'+ENV,encoding='utf8')


def save_table(name,table):
    table.to_csv(OUT/(name+'.csv'),encoding='utf-8-sig')
    display(table.round(4))


def save_plot(name,fig):
    path = OUT/(name+'.png')
    fig.savefig(path,dpi=190,facecolor='white',bbox_inches='tight')
    plt.close(fig)
    display(Image(filename=str(path),width=880))
