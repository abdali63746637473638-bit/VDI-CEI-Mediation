"""Reproducible 2020 grid analysis; preserves original inputs and labels."""
from pathlib import Path
import argparse
import json, shutil, hashlib
import numpy as np
import pandas as pd
import geopandas as gpd
import pyogrio, shapely
from pyproj import Geod
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
from scipy.stats import norm
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description='Fit city-level and pooled building-height/ASCAT models.')
parser.add_argument('--validated-grid-csv', type=Path, default=ROOT/'data/input/validated_city_grid.csv')
parser.add_argument('--municipalities-grid-csv', type=Path, default=ROOT/'data/input/municipalities_grid.csv')
parser.add_argument('--gansu-shaanxi-grid-csv', type=Path, default=ROOT/'data/input/gansu_shaanxi_grid.csv')
parser.add_argument('--admin-boundaries', type=Path, default=ROOT/'data/input/county_boundaries.shp')
parser.add_argument('--output-dir', type=Path, default=ROOT/'results/generated')
args=parser.parse_args()
OUT=args.output_dir.resolve(); OUT.mkdir(parents=True,exist_ok=True)
CITY=OUT/'individual_cities';CITY.mkdir(exist_ok=True)
names=dict(zip('Fuzhou Xiamen Guiyang Chengdu Nanjing Suzhou Nantong Xuzhou Zhenjiang Shenyang Dalian Hefei Nanchang Changchun Harbin Changsha Guangzhou Shenzhen Zhuhai Foshan Dongguan Wuhan Taiyuan Kunming Nanning Zhengzhou Beijing Chongqing Shanghai Tianjin Lanzhou Tianshui Zhangye Wuwei Baiyin Xian Ankang Baoji Yanan Yulin Hanzhong Weinan Xianyang Tongchuan'.split(), '福州 厦门 贵阳 成都 南京 苏州 南通 徐州 镇江 沈阳 大连 合肥 南昌 长春 哈尔滨 长沙 广州 深圳 珠海 佛山 东莞 武汉 太原 昆明 南宁 郑州 北京 重庆 上海 天津 兰州 天水 张掖 武威 白银 西安 安康 宝鸡 延安 榆林 汉中 渭南 咸阳 铜川'.split()))
codes=['3501','3502','5201','5101','3201','3205','3206','3203','3211','2101','2102','3401','2201','2301']
city_codes={'3501':'Fuzhou','3502':'Xiamen','5201':'Guiyang','5101':'Chengdu','3201':'Nanjing','3205':'Suzhou','3206':'Nantong','3203':'Xuzhou','3211':'Zhenjiang','2101':'Shenyang','2102':'Dalian','3401':'Hefei','3601':'Nanchang','2201':'Changchun','2301':'Harbin','4301':'Changsha','4401':'Guangzhou','4403':'Shenzhen','4404':'Zhuhai','4406':'Foshan','4419':'Dongguan','4201':'Wuhan','1401':'Taiyuan','5301':'Kunming','4501':'Nanning','4101':'Zhengzhou','1101':'Beijing','1201':'Tianjin','3101':'Shanghai','5001':'Chongqing','6201':'Lanzhou','6205':'Tianshui','6207':'Zhangye','6206':'Wuwei','6204':'Baiyin','6101':'Xian','6109':'Ankang','6103':'Baoji','6106':'Yanan','6108':'Yulin','6107':'Hanzhong','6105':'Weinan','6104':'Xianyang','6102':'Tongchuan'}
paths=[args.validated_grid_csv,args.municipalities_grid_csv,args.gansu_shaanxi_grid_csv]
frames=[]
for batch,path in zip(['validated26','municipalities4','gansu_shaanxi14'],paths):
 d=pd.read_csv(path).rename(columns={'longitude':'lon','latitude':'lat','grid_lon':'lon','grid_lat':'lat','height_area_weighted_mean_m':'height','ASCAT2020_summer_mean_pr':'pr'})
 d['source_row']=np.arange(len(d));d['batch']=batch;d['source_city']=d.city
 if batch=='gansu_shaanxi14':d['city']=d.city.str.removesuffix('市').map({v:k for k,v in names.items()})
 d['source_coverage']=d['building_coverage'] if 'building_coverage' in d else d.core_building_coverage
 cols=['lon','lat','height','pr','footprint_area_sum_m2','n_buildings','source_row','batch','source_city','city','source_coverage']
 if 'n_height_valid' in d:cols+=['n_height_valid']
 frames.append(d[cols])
d=pd.concat(frames,ignore_index=True)
d['ix']=np.floor((d.lon+180)/.05+1e-8).astype(int);d['iy']=np.floor((d.lat+90)/.05+1e-8).astype(int)
geod=Geod(ellps='WGS84')
d['grid_area_m2']=[abs(geod.polygon_area_perimeter([x-.025,x+.025,x+.025,x-.025],[y-.025,y-.025,y+.025,y+.025])[0]) for x,y in zip(d.lon,d.lat)]
d['coverage']=d.footprint_area_sum_m2/d.grid_area_m2
d['pre_admin_city']=d.city
# Area-majority assignment is a grid-level convention, not re-extraction of buildings.
adm=pyogrio.read_dataframe(args.admin_boundaries).to_crs(4326)
adm['code']=adm.gb.astype(str).str[-6:-2]
for prefix in ['11','12','31','50']:adm.loc[adm.code.str.startswith(prefix),'code']=prefix+'01'
adm=adm.dissolve('code').to_crs(6933)
cells=gpd.GeoSeries(shapely.box(d.lon-.025,d.lat-.025,d.lon+.025,d.lat+.025),crs=4326).to_crs(6933)
best=np.zeros(len(d));bestcode=np.full(len(d),'',dtype=object)
for code,g in adm.geometry.items():
 candidates=np.flatnonzero(shapely.intersects(cells.to_numpy(),g))
 if not len(candidates):continue
 area=shapely.area(shapely.intersection(cells.iloc[candidates].to_numpy(),g));take=area>best[candidates]
 idx=candidates[take];best[idx]=area[take];bestcode[idx]=code
d['admin_code']=bestcode;d['admin_city']=pd.Series(bestcode).map(city_codes)
d['admin_fraction']=best/cells.area.to_numpy();d['city']=d.admin_city
d['label_changed']=d.city.ne(d.pre_admin_city)
excluded={'Foshan','Zhuhai','Dongguan'}
excluded.update({'Fuzhou','Lanzhou','Guiyang','Dalian'})
keep=((d.batch.eq('validated26')&~d.city.isin(excluded))|
      d.batch.eq('municipalities4')|
      (d.batch.eq('gansu_shaanxi14')&d.city.isin({'Xian'})))
d=d.loc[keep].copy().reset_index(drop=True)
valid=np.isfinite(d[['height','pr','coverage']]).all(axis=1)&d.height.gt(0)&d.pr.gt(0)&d.coverage.between(0,1)&d.n_buildings.ge(3)&d.admin_fraction.gt(.5)&d.city.notna()
d['exclusion_reason']=''
for mask,reason in [(~np.isfinite(d[['height','pr','coverage']]).all(axis=1),'missing_or_nonfinite'),(d.n_buildings.lt(3),'fewer_than_3_buildings'),(~d.coverage.between(0,1),'coverage_out_of_range'),(d.admin_fraction.le(.5),'no_majority_city'),(d.city.isna(),'outside_44_city_scope')]:
 d.loc[mask,'exclusion_reason']+=reason+';'
d['in_model']=valid
d.to_csv(OUT/'all_grid_audit.csv',index=False,encoding='utf-8-sig')
d.loc[d.label_changed].to_csv(OUT/'city_assignment_changes.csv',index=False,encoding='utf-8-sig')
a=d.loc[valid].copy().reset_index(drop=True)
duplicates=a[a.duplicated(['ix','iy'],False)]
duplicates.to_csv(OUT/'duplicate_grid_audit.csv',index=False,encoding='utf-8-sig')
assert duplicates.empty,'Overlapping physical grids require explicit resolution'
assert a.city.nunique()==25, a.groupby('city').size().to_dict()
a['city_cn']=a.city.map(names)
a.to_csv(OUT/'all_cities_grid_data.csv',index=False,encoding='utf-8-sig')
def fit(g,pooled=False,cluster=False):
 m=smf.ols('pr ~ height + coverage'+(' + C(city)' if pooled else ''),g)
 return m.fit(cov_type='cluster',cov_kwds={'groups':g.city},use_t=True) if cluster else m.fit(cov_type='HC3')
def record(f,label,g):
 ci=f.conf_int().loc['height']
 reduced=smf.ols('pr ~ coverage'+(' + C(city)' if g.city.nunique()>1 else ''),g).fit()
 return dict(city=label,city_cn=names.get(label,label),n=int(f.nobs),n_cities=g.city.nunique(),beta=f.params['height'],ci_low=ci.iloc[0],ci_high=ci.iloc[1],p_hc3=f.pvalues['height'],r2=f.rsquared,partial_r2_height=(reduced.ssr-f.ssr)/reduced.ssr,coverage_beta=f.params['coverage'],height_min=g.height.min(),height_max=g.height.max())
pooled=fit(a,True); fits={c:fit(g) for c,g in a.groupby('city',sort=False)}
stats=pd.DataFrame([record(fits[c],c,g) for c,g in a.groupby('city',sort=False)])
stats['q_BH']=multipletests(stats.p_hc3,method='fdr_bh')[1]
stats.to_csv(OUT/'city_regression_summary.csv',index=False,encoding='utf-8-sig')
sens=[record(pooled,'All25_HC3',a)]
cl=record(fit(a,True,True),'All25_city_cluster_t',a);cl['p_hc3']=np.nan;cl['p_cluster']=fit(a,True,True).pvalues['height'];sens.append(cl)
for batch,g in a.groupby('batch'):sens.append(record(fit(g,True),batch,g))
for label,g in [('admin_fraction_ge_0.8',a[a.admin_fraction.ge(.8)]),('exclude_reassigned',a[~a.label_changed])]:sens.append(record(fit(g,True),label,g))
pd.DataFrame(sens).to_csv(OUT/'pooled_and_sensitivity.csv',index=False,encoding='utf-8-sig')
pooled.summary2().tables[1].to_csv(OUT/'pooled_coefficients.csv',encoding='utf-8-sig')
# Independent Frisch-Waugh-Lovell slope check.
rx=smf.ols('height ~ coverage + C(city)',a).fit().resid
ry=smf.ols('pr ~ coverage + C(city)',a).fit().resid
assert np.isclose(np.dot(rx,ry)/np.dot(rx,rx),pooled.params['height'],rtol=1e-10)
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans'],'font.size':10,'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False})
source=[];curve=[]
def panel(ax,g,f,label,q=None,small=False):
 x=g.height.to_numpy();idx=f.model.exog_names.index('height');design=f.model.exog.mean(axis=0)
 grid=np.linspace(x.min(),x.max(),180);X=np.tile(design,(len(grid),1));X[:,idx]=grid
 mean=X@f.params.to_numpy();se=np.sqrt(np.einsum('ij,jk,ik->i',X,f.cov_params().to_numpy(),X))
 adj=g.pr.mean()+f.params['height']*(x-x.mean())+f.resid.to_numpy()
 ax.scatter(x,adj,s=13 if small else 19,color='#6C9DBF',alpha=.60,edgecolors='none',rasterized=True)
 ax.fill_between(grid,mean-1.96*se,mean+1.96*se,color='#B84B35',alpha=.17,lw=0)
 ax.plot(grid,mean,color='#B84B35',lw=1.6)
 ci=f.conf_int().loc['height']; text=f"β = {f.params['height']:.4f} m⁻¹\n95% CI [{ci.iloc[0]:.4f}, {ci.iloc[1]:.4f}]\np = {f.pvalues['height']:.2g}; model R² = {f.rsquared:.3f}"
 if q is not None:text+=f'; q = {q:.2g}'
 ax.text(.03,.98,text,transform=ax.transAxes,va='top',fontsize=6.4 if small else 9,bbox={'facecolor':'white','edgecolor':'#D9D9D9','alpha':.92,'boxstyle':'round,pad=0.35'})
 ax.set_title(f'{label} (n={len(g)})',fontsize=10 if small else 13,fontweight='bold',pad=9)
 ax.set_xlabel('Area-weighted mean building height (m)',fontsize=7 if small else 10)
 ax.set_ylabel('Adjusted ASCAT backscatter (PR)',fontsize=7 if small else 10)
 ax.grid(alpha=.18);ax.set_axisbelow(True);ax.tick_params(labelsize=7 if small else 9);ax.margins(y=.23)
 return pd.DataFrame({'model':label,'city':g.city.to_numpy(),'ix':g.ix.to_numpy(),'iy':g.iy.to_numpy(),'height_m':x,'observed_pr':g.pr.to_numpy(),'adjusted_pr':adj}),pd.DataFrame({'model':label,'height_m':grid,'fitted_pr':mean,'ci_low':mean-1.96*se,'ci_high':mean+1.96*se})
def save(fig,path):
 for ext in ['png','pdf','svg']:fig.savefig(str(path)+'.'+ext,dpi=180,bbox_inches='tight',facecolor='white')

fig,ax=plt.subplots(figsize=(7.2,5.6));sd,cv=panel(ax,a,pooled,'All 25 selected cities | coverage + city fixed effects');source.append(sd);curve.append(cv)
fig.text(.5,.01,'2020 summer PR; one dot per native 0.05° grid. Shading: pointwise 95% HC3 mean-fit CI.\nMixed source-core definitions; city assignment uses 2024 administrative area majority.',ha='center',fontsize=8)
fig.subplots_adjust(bottom=.18);save(fig,OUT/'overall_adjusted_fit');plt.close(fig)
order=[c for c in names if c in set(a.city)]
with PdfPages(OUT/'all_25_city_individual_fits.pdf') as pdf:
 for c in order:
  g=a[a.city.eq(c)];f=fits[c];q=stats.set_index('city').loc[c,'q_BH']
  fig,ax=plt.subplots(figsize=(7.2,5.6));sd,cv=panel(ax,g,f,c,q);source.append(sd);curve.append(cv)
  fig.text(.5,.01,'Independent city model; building coverage held at the city mean.\n2020 summer PR; pointwise 95% HC3 mean-fit CI; q: BH correction across 25 cities.\nSmall samples and spatial dependence limit inference; no within-city city effect is estimable.',ha='center',fontsize=8)
  fig.subplots_adjust(bottom=.20);save(fig,CITY/c);pdf.savefig(fig,bbox_inches='tight');plt.close(fig);plt.close('all')
with PdfPages(OUT/'city_fit_panels.pdf') as pdf:
 for page,start in enumerate(range(0,25,9),1):
  page_cities=order[start:start+9]
  if len(page_cities)<9:
   fig,axes=plt.subplots(1,len(page_cities),figsize=(13,5.8),squeeze=False);fig.subplots_adjust(wspace=.30,bottom=.17,top=.84)
  else:
   fig,axes=plt.subplots(3,3,figsize=(13,11));fig.subplots_adjust(hspace=.52,wspace=.33,bottom=.10,top=.92)
  for ax,c in zip(axes.flat,page_cities):
   panel(ax,a[a.city.eq(c)],fits[c],c,stats.set_index('city').loc[c,'q_BH'],True)
  for ax in list(axes.flat)[len(page_cities):]:ax.set_visible(False)
  fig.suptitle(f'City-specific coverage-adjusted fits | {page}/3',fontsize=16,fontweight='bold')
  fig.text(.5,.025,'Independent models; axes vary by city. 2020 ASCAT PR; pointwise 95% HC3 mean-fit CI.\nq: BH correction across 25 cities. Native 0.05° grids; mixed building/core sources.',ha='center',fontsize=9)
  save(fig,OUT/f'city_panels_{page}');pdf.savefig(fig,bbox_inches='tight');plt.close(fig);plt.close('all')
pd.concat(source).to_csv(OUT/'scatter_source_data.csv',index=False,encoding='utf-8-sig')
pd.concat(curve).to_csv(OUT/'fit_curve_source_data.csv',index=False,encoding='utf-8-sig')
summary=a.groupby(['city','city_cn','batch']).agg(n=('pr','size'),mean_height_m=('height','mean'),mean_coverage=('coverage','mean'),mean_pr=('pr','mean'),reassigned_grids=('label_changed','sum')).reset_index()
summary.to_csv(OUT/'city_data_inventory.csv',index=False,encoding='utf-8-sig')
info={'n':len(a),'cities':a.city.nunique(),'excluded_requested_city_rows':int((~keep).sum()),'label_changed_included':int(a.label_changed.sum()),'excluded_invalid':int((~valid).sum()),'positive':int((stats.beta>0).sum()),'p_lt_05':int((stats.p_hc3<.05).sum()),'q_lt_05':int((stats.q_BH<.05).sum()),'pooled':sens[0],'excluded_cities':['Foshan','Zhuhai','Dongguan','Fuzhou','Lanzhou','Guiyang','Dalian'],'input_sha256':{str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*paths,args.admin_boundaries]}}
(OUT/'run_summary.json').write_text(json.dumps(info,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(info,ensure_ascii=False,indent=2))
print(pd.DataFrame(sens).to_string(index=False))
