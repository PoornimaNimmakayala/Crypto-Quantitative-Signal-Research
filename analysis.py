"""Independent research; fixed rules, no employer code or data."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ASSETS=['BTC-USD','ETH-USD']
START='2018-01-01'; END='2026-01-01'; SPLIT='2022-01-01'

def load(smoke=False):
    idx=pd.date_range(START,'2025-12-31',freq='D')
    if smoke:
        return pd.DataFrame(100*np.exp(np.random.default_rng(42).normal(.0003,.03,(len(idx),2)).cumsum(axis=0)),index=idx,columns=ASSETS)
    import yfinance as yf
    p=yf.download(ASSETS,start=START,end=END,auto_adjust=True,progress=False)['Close'].reindex(columns=ASSETS)
    p.index=pd.to_datetime(p.index).tz_localize(None)
    p=p.reindex(idx)
    if p.isna().any().any() or (p<=0).any().any():
        raise ValueError('Missing or invalid daily closes; inspect provider data before running.')
    return p

def signals(p):
    r=p.pct_change(); ma=p.rolling(20).mean(); sd=p.rolling(20).std(); z=(p-ma)/sd.replace(0,np.nan)
    up=r.clip(lower=0).rolling(14).mean(); down=(-r.clip(upper=0)).rolling(14).mean(); rsi=100*up/(up+down).replace(0,np.nan)
    return {'Momentum 20d':(p.pct_change(20)>0).astype(float),'Momentum 60d':(p.pct_change(60)>0).astype(float),'MA crossover':(p.rolling(10).mean()>p.rolling(50).mean()).astype(float),'Reversal 3d':(p.pct_change(3)<0).astype(float),'Z-score reversal':(z< -1).astype(float),'RSI reversal':(rsi<30).astype(float)}

def run(p,out):
    out.mkdir(exist_ok=True); s=signals(p); s['Equal signal ensemble']=sum(s.values())/6
    s['Passive BTC/ETH']=p*0+1
    r=p.pct_change()
    rows=[]; curves={}
    for name,signal in s.items():
        # Signal at close t, trade at close t+1, earn close t+1 to t+2.
        w=signal.shift(2)*.5
        for period,start,end in [('Development','2019-01-01','2021-12-31'),('Evaluation',SPLIT,'2025-12-31')]:
            ww=w.loc[start:end]; rr=r.loc[start:end]; gross=(ww*rr).sum(axis=1)
            prev=ww.shift(1).fillna(0)
            # Drift previous target through previous day's price change before rebalancing.
            prior_r=rr.shift(1).fillna(0); wealth=1+(prev*prior_r).sum(axis=1)
            drift=prev*(1+prior_r).div(wealth,axis=0)
            turnover=(ww-drift).abs().sum(axis=1)
            for bps in [0,10,25]:
                net=gross-turnover*bps/10000
                equity=(1+net).cumprod(); dd=equity/equity.cummax().clip(lower=1)-1
                vol=net.std()*np.sqrt(365)
                rows.append(dict(period=period,model=name,cost_bps=bps,days=len(net),total_return=equity.iloc[-1]-1,annual_return=equity.iloc[-1]**(365/len(net))-1,annual_volatility=vol,sharpe=net.mean()*365/vol if vol else np.nan,max_drawdown=-dd.min(),mean_exposure=ww.sum(axis=1).mean(),turnover=turnover.sum()))
                if period=='Evaluation' and bps==10: curves[name]=equity
    m=pd.DataFrame(rows); m.to_csv(out/'metrics.csv',index=False)
    ev=m[(m.period=='Evaluation')&(m.cost_bps==10)].copy(); base=ev.loc[ev.model=='Passive BTC/ETH','max_drawdown'].iloc[0]; ev['relative_drawdown_reduction_pct']=100*(1-ev.max_drawdown/base); ev.to_csv(out/'evaluation.csv',index=False)
    pd.DataFrame(curves).plot(figsize=(12,6),logy=True,title='Evaluation: growth of $1 (10 bps per traded notional)'); plt.ylabel('Portfolio value'); plt.tight_layout(); plt.savefig(out/'equity_curves.png',dpi=180); plt.close()
    ev.set_index('model').max_drawdown.mul(100).plot.barh(figsize=(10,5),title='Evaluation maximum drawdown (10 bps)'); plt.xlabel('Drawdown (%)'); plt.tight_layout(); plt.savefig(out/'drawdowns.png',dpi=180); plt.close()
    print(ev.to_string(index=False))

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--smoke-test',action='store_true'); args=a.parse_args(); run(load(args.smoke_test),Path('smoke_results' if args.smoke_test else 'results'))
