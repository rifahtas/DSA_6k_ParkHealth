from pathlib import Path
import json, pandas as pd, geopandas as gpd, plotly.graph_objects as go
from plotly.subplots import make_subplots
from plotly.io import to_html
import shutil
root=Path.cwd(); out=root/'visualizations/interactive'; out.mkdir(exist_ok=True)
d=pd.read_csv(root/'data/integrated/Wayne_County_Merged_Data.csv',dtype={'GEOID':str}); d['rate']=d.Park_Count/d.Adult_Population.where(d.Adult_Population>0)*1000
s=d[d.Income_Group.isin(['High Income','Low Income']) & d.Median_Household_Income.notna() & d.Physical_Inactivity_Percent.notna()].copy(); groups=['High Income','Low Income']; colors=['#155B50','#7FC9AA']; missing='#FFFFFF'
def save(fig,name):
 fig.update_layout(template='plotly_white',font=dict(family='Arial',size=13,color='#163F48'),margin=dict(l=45,r=12,t=50,b=75),paper_bgcolor='white',plot_bgcolor='white',autosize=True)

 notes = {
     'Interactive_Park_Availability.html': 'Wayne County, Michigan | 567 comparable census tracts | Unweighted tract-level averages',
     'Interactive_Physical_Inactivity.html': 'Wayne County, Michigan | 567 census tracts | Descriptive tract-level averages'
 }
 if name in notes:
     fig.update_layout(margin=dict(l=45,r=12,t=35,b=110), showlegend=False)
     for x,g,c in zip([0.39,0.61],groups,colors):
         fig.add_annotation(x=x,y=0,xref='paper',yref='paper',yshift=-66,
             text=f'<span style="color:{c}">■</span> {g}',showarrow=False,font=dict(size=11))
     fig.add_annotation(x=0.5,y=0,xref='paper',yref='paper',yshift=-92,
         text=notes[name],showarrow=False,font=dict(size=10))
 (out/name).write_text(to_html(fig,full_html=True,include_plotlyjs=True,config={'displaylogo':False,'responsive':True,'modeBarButtonsToRemove':['lasso2d','select2d']},default_height='95vh'))
f=make_subplots(rows=1,cols=3,horizontal_spacing=.12,subplot_titles=['A. Raw Park Availability','B. Population-Adjusted Availability','C. Adult Physical Inactivity'])
for j,(col,unit,fmt) in enumerate([('Park_Count','Park records per tract','.3f'),('rate','Park records per 1,000 adults','.3f'),('Physical_Inactivity_Percent','Inactivity (%)','.2f')],1):
 for i,g in enumerate(groups):
  v=s.loc[s.Income_Group==g,col].mean(); f.add_trace(go.Bar(x=[g],y=[v],name=g,marker_color=colors[i],showlegend=j==1,hovertemplate='%{x}<br>%{y:'+fmt+'} '+unit+'<extra></extra>'),row=1,col=j)
 f.update_xaxes(tickmode='array',tickvals=groups,ticktext=['High income','Low income'],tickfont=dict(size=10),row=1,col=j)
 f.update_yaxes(title_text=unit,rangemode='tozero',range=[0,s.groupby('Income_Group')[col].mean().max()*1.25],row=1,col=j)
f.update_annotations(font_size=11); f.update_yaxes(title_font=dict(size=10),tickfont=dict(size=10)); f.update_layout(showlegend=True,bargap=.35,legend=dict(orientation='h',y=-.18)); save(f,'Interactive_Park_Availability.html')
s['category']=pd.cut(s.Park_Count,[-1,0,1,2,float('inf')],labels=['0','1','2','3+']); f=go.Figure()
for i,g in enumerate(groups):
 a=s[s.Income_Group==g].groupby('category',observed=False).Physical_Inactivity_Percent.agg(['mean','count']); f.add_trace(go.Scatter(x=a.index.astype(str),y=a['mean'],customdata=a['count'],name=g,mode='lines+markers',line=dict(color=colors[i],width=4,dash='solid' if i==0 else 'dash'),marker=dict(size=12,symbol='circle' if i==0 else 'diamond',line=dict(color='#163F48',width=1)),hovertemplate='%{x} park records<br>%{y:.2f}% inactivity<br>%{customdata} tracts<extra>%{fullData.name}</extra>'))
f.update_layout(xaxis_title='Recorded park facilities per census tract',yaxis_title='Mean adult physical inactivity (%)',yaxis_range=[0,50],legend=dict(orientation='h',x=0.5,xanchor='center',y=1.12,yanchor='bottom',title_text='',font=dict(size=11))); save(f,'Interactive_Physical_Inactivity.html')
b=gpd.read_file('zip://data/geographic/tl_2024_26_tract.zip'); b=b[(b.STATEFP=='26')&(b.COUNTYFP=='163')][['GEOID','geometry']].to_crs(4326).merge(d[['GEOID','rate','Income_Group','Physical_Inactivity_Percent','Park_Count','Median_Household_Income']],on='GEOID',how='left',validate='one_to_one'); assert len(b)==627
geo=b.to_json(na='null'); lo=b.Physical_Inactivity_Percent.min(); hi=b.Physical_Inactivity_Percent.max()
html='''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"><script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script><style>body{font:16px Arial;color:#163F48;margin:10px}#grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}.map{height:65vh;background:#F2F7F5}h3{font-size:16px;margin:8px 0}.legend{font-size:13px;line-height:1.8;display:flex;flex-wrap:wrap;gap:4px 10px;padding:10px 0}.legend span.item{white-space:nowrap}.map{border:1px solid #D4E4DC;border-radius:8px}.sw{display:inline-block;width:13px;height:13px;margin-right:4px;border:1px solid #B5C5BC}button{padding:8px;background:white;border:1px solid #CCDCD3;border-radius:5px;color:#215C55}@media(max-width:700px){#grid{grid-template-columns:1fr}.map{height:48vh}}</style></head><body><button onclick="reset()">Reset all maps</button> <span id="profile">Select a tract to compare all three maps.</span><div id="grid"></div><small>Sources: park inventory, ACS, CDC PLACES, 2024 Census TIGER/Line. White = missing or unclassified.</small><script>const data=GEO,lo=LOW,hi=HIGH;const palettes=[['#EDF5EF','#C3DDCE','#87B99E','#47896D','#185C45'],['#155B50','#7FC9AA'],['#FBE5E5','#F1B4B4','#E57373','#C62828','#8B0000']];const labels=[['0–<0.5','0.5–<1','1–<2','2–<4','4+'],['High income (≥ $53,986)','Low income (< $53,986)'],Array.from({length:5},(_,i)=>`${(lo+(hi-lo)*i/5).toFixed(1)}–${(lo+(hi-lo)*(i+1)/5).toFixed(1)}%`)];const titles=['Park records per 1,000 adults','Neighborhood income','Adult physical inactivity'];let maps=[],layers=[],selected=null,busy=false,bounds;function color(p,i){let v=i===0?p.rate:i===1?p.Income_Group:p.Physical_Inactivity_Percent;if(v==null)return '#FFFFFF';if(i===1)return v==='High Income'?palettes[i][0]:v==='Low Income'?palettes[i][1]:'#FFFFFF';let k=i===0?(v<.5?0:v<1?1:v<2?2:v<4?3:4):Math.max(0,Math.min(4,Math.floor(5*(v-lo)/(hi-lo||1))));return palettes[i][k]}function style(f,i){return {color:f.properties.GEOID===selected?'#8B0000':color(f.properties,i)==='#FFFFFF'?'#B5C5BC':'white',weight:f.properties.GEOID===selected?3:.55,fillColor:color(f.properties,i),fillOpacity:1}}function val(v,d=2){return v==null?'Not available':Number(v).toFixed(d)}function select(p){selected=p.GEOID;layers.forEach((l,i)=>{l.setStyle(f=>style(f,i));l.eachLayer(x=>{if(x.feature.properties.GEOID===selected)x.bringToFront()})});document.getElementById('profile').textContent=`Tract ${p.GEOID} | Parks/1,000: ${val(p.rate)} | ${p.Income_Group||'Unclassified'} | Inactivity: ${val(p.Physical_Inactivity_Percent)}%`;}for(let i=0;i<3;i++){let panel=document.createElement('section');panel.innerHTML=`<h3>${titles[i]}</h3><div class="map" id="m${i}"></div><div class="legend">${labels[i].map((x,j)=>`<span class="item"><span class="sw" style="background:${palettes[i][j]}"></span>${x}</span>`).join('')}<span class="item"><span class="sw" style="background:#FFFFFF"></span>Missing / unclassified</span><span class="item"><span class="sw" style="border:2px solid #8B0000"></span>Selected tract</span></div>`;document.getElementById('grid').append(panel);let m=L.map('m'+i,{attributionControl:false,zoomSnap:.25});let l=L.geoJSON(data,{style:f=>style(f,i),onEachFeature:(f,x)=>{x.bindTooltip('Tract '+f.properties.GEOID);x.on('click',()=>select(f.properties))}}).addTo(m);maps.push(m);layers.push(l);bounds=l.getBounds();m.fitBounds(bounds);m.on('moveend',()=>{if(busy)return;busy=true;maps.forEach(o=>{if(o!==m)o.setView(m.getCenter(),m.getZoom(),{animate:false})});busy=false})}function reset(){busy=true;maps.forEach(m=>m.fitBounds(bounds));busy=false;selected=null;layers.forEach((l,i)=>l.setStyle(f=>style(f,i)));document.getElementById('profile').textContent='Select a tract to compare all three maps.'}</script></body></html>'''.replace('GEO,lo=LOW,hi=HIGH',geo+',lo='+str(lo)+',hi='+str(hi))
(out/'Interactive_Geographic_Comparison.html').write_text(html)
# Remove library branding only, retain any data-source attribution.
p=out/'Interactive_Wayne_County_Map.html'
if p.exists():
 t=p.read_text(); import re
 t=re.sub(r'#(?:B42338|123D65)', '#215C55', t, flags=re.I)
 t=re.sub(r'#DCEAF5', '#DCE8E1', t, flags=re.I)
 p.write_text(t)
 names=re.findall(r'var (map_[a-f0-9]+)\s*=\s*L\.map',t)
 if names and 'setPrefix(false)' not in t: p.write_text(t.replace('</body>','</body>',1)+'\n<script>window.addEventListener("load",()=>{'+names[0]+'.attributionControl?.setPrefix(false);});</script>')
print('Interactive figures generated. Website layout and statistical results preserved.')
