"""화면 표시와 PNG 저장을 분리한 시각화 함수."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.colors import LinearSegmentedColormap
import numpy as np
from scipy.stats import probplot

INK, SEA, RUST, FAINT = '#183454', '#007d78', '#bd4828', '#e1e8ed'
plt.rcParams.update({'font.family':'DejaVu Sans', 'axes.spines.top':False,
                     'axes.spines.right':False, 'axes.spines.left':False,
                     'axes.edgecolor':FAINT, 'axes.titlelocation':'left',
                     'axes.titleweight':'bold', 'axes.titlepad':12,
                     'axes.labelcolor':INK, 'text.color':INK, 'xtick.color':INK,
                     'ytick.color':INK, 'legend.frameon':False, 'font.size':10})


def canvas(rows=1, cols=1, height=4):
    fig, axes = plt.subplots(rows, cols, figsize=(11,height), layout='constrained')
    for ax in fig.axes:
        ax.set_axisbelow(True)
        ax.grid(axis='y', color=FAINT, lw=.7)
        ax.tick_params(length=0, pad=6)
    return fig, axes


def gender_plot(a):
    fig, (left,right) = canvas(1,2)
    for col, color in zip(['total','male','female'],[INK,SEA,RUST]):
        left.plot(a.index,a[col],marker='o',label=col.title(),color=color,lw=2.5)
    left.set(title='Annual deaths', ylabel='People',ylim=(0,30000),xticks=a.index)
    left.legend(ncol=3,loc='lower left')
    for key, offset, shade in [('male_pct',0,SEA),('female_pct',a.male_pct,RUST)]:
        bars = right.barh(a.index,a[key],left=offset,color=shade,height=.65)
        right.bar_label(bars,fmt='%.1f%%',label_type='center',color='white')
    right.set(title='Share of deaths   /   Male   +   Female',xlim=(0,100),yticks=a.index)
    right.invert_yaxis()
    return fig


def season_plot(y):
    fig, ax = canvas(height=4.2)
    z = y.to_numpy().reshape(-1,12)
    palette = LinearSegmentedColormap.from_list('season',['#edf6f4','#7ac8bb','#136d76',INK])
    im = ax.imshow(z, cmap=palette, aspect='auto')
    ax.grid(False)
    for (i,j),value in np.ndenumerate(z):
        ax.text(j,i,f'{value:,}',ha='center',va='center',color='white' if value>2600 else INK)
    ax.set(xticks=range(12),xticklabels='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),
           yticks=range(6),yticklabels=range(1974,1980),title='Monthly deaths   /   1974–1979')
    fig.colorbar(im,ax=ax,shrink=.85)
    return fig


def winter_plot(m,w):
    fig,(ax,bx) = canvas(1,2)
    ax.errorbar(m.index,m['mean'],yerr=m['std'],color=SEA,marker='o',capsize=4)
    ax.set(title='Monthly mean ± 1 SD',xticks=m.index,xlabel='Month',ylabel='Deaths')
    bx.bar(w.index,w['max'],color=[RUST if i==1976 else INK for i in w.index])
    for i,r in w.iterrows():
        bx.text(i,r['max']+50,f"{r['idxmax']:%b}  {r['max']:,}",ha='center',size=9)
    bx.set(title='Winter peaks   /   Dec–Feb',xlabel='Year of February',ylim=(0,4400))
    return fig


def decomposition(p):
    fig, axes = canvas(4,1,7)
    for ax,col in zip(axes,['observed','seasonal','residual','rolling_sd']):
        ax.plot(p.index,p[col],color=SEA,lw=1.7)
        ax.set_ylabel({'rolling_sd':'12-month SD'}.get(col,col.title()))
    axes[0].plot(p.index,p.trend,color=RUST,lw=2.8,label='Trend')
    axes[0].legend()
    axes[0].set_title('Robust STL   /   deaths and rolling variability')
    axes[2].axhline(0,color=INK,lw=.7)
    axes[2].scatter(p.residual.abs().idxmax(),p.residual.loc[p.residual.abs().idxmax()],color=RUST)
    return fig


def differences(versions):
    fig,axes = canvas(2,2,5.6)
    for ax,(key,values) in zip(axes.flat,versions.items()):
        ax.plot(values.index,values,color=SEA,lw=1.7)
        ax.xaxis.set_major_locator(mdates.YearLocator())
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.set_title(f'{key}   /   n = {values.count()}')
        if key!='raw':
            ax.axhline(0,color=INK,lw=.8)
    return fig


def correlogram(ax,values,n,label):
    lags = np.arange(1,len(values)+1)
    border = 1.96/np.sqrt(n)
    ax.axhspan(-border,border,color='#e8f2f2')
    ax.axhline(0,lw=.8,color=INK)
    ax.vlines(lags,0,values,colors=np.where(abs(values)>border,RUST,SEA),lw=3)
    ax.set(title=label,xticks=[1,3,6,9,12,15,18],ylim=(-.85,.85))


def correlations(corr,tests):
    fig,axes = canvas(2,2,5.4)
    for i,key in enumerate(['d1','D12']):
        for j,kind in enumerate(['acf','pacf']):
            correlogram(axes[i,j],corr[key+'_'+kind].values,tests.loc[key,'n'],key+'   /   '+kind.upper())
    return fig


def comparison(scores):
    fig,ax=canvas()
    labels=[f"lag {int(r.lag)}  /  MA({int(r.q)})" for _,r in scores.iterrows()]
    bars=ax.barh(labels,scores.CV_RMSE,color=[SEA]+[INK]*(len(labels)-1))
    ax.bar_label(bars,fmt='%.2f',padding=5)
    ax.set(title='Validation RMSE   /   two 12-month forecasts',xlabel='Deaths    ·    lower is better',
           xlim=(0,1.14*scores.CV_RMSE.max()))
    ax.invert_yaxis()
    return fig


def diagnostics(resid):
    from statsmodels.tsa.stattools import acf
    fig,axes = canvas(2,2,6)
    a,b,c,d = axes.flat
    a.plot(resid.index,resid,color=INK)
    a.axhline(0,color=RUST,lw=1)
    a.set_title('Training residuals')
    a.xaxis.set_major_locator(mdates.YearLocator())
    a.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
    b.hist(resid,bins=9,color=SEA,edgecolor='white')
    b.set_title('Residual distribution')
    correlogram(c,acf(resid,nlags=18,fft=False)[1:],len(resid),'Residual ACF')
    (x,y),(slope,intercept,_) = probplot(resid)
    d.scatter(x,y,color=SEA,s=18)
    d.plot(x,slope*x+intercept,color=RUST)
    d.set_title('Normal Q–Q')
    return fig


def prediction(pred):
    fig,(ax,bx)=canvas(2,1,6)
    x=pred.index.month
    ax.fill_between(x,pred.lower95,pred.upper95,color='#deeeeb',label='95% interval')
    for key,col,style in [('actual',INK,'o-'),('MA',SEA,'s-'),('prior_year',RUST,'--')]:
        ax.plot(x,pred[key],style,color=col,lw=2,label=key.replace('_',' '))
    ax.set(title='1979   /   one forecast made at the end of 1978',ylabel='Deaths',xticks=x)
    ax.legend(ncol=2)
    bx.bar(x,pred.error,color=np.where(pred.error>=0,SEA,RUST))
    bx.axhline(0,color=INK,lw=.8)
    bx.set(xticks=x,xlabel='Month',ylabel='Deaths',title='Actual minus forecast   /   negative = overprediction')
    return fig
