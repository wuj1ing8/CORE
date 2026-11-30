from pathlib import Path
import re,json,html
import sys
root=Path(__file__).resolve().parents[1]
paper=Path(sys.argv[1])
def source(name):
 return '\n'.join(re.split(r'(?<!\\)%',line)[0] for line in (paper/'Sec'/(name+'.tex')).read_text(encoding='utf-8').splitlines() if not line.lstrip().startswith('%'))
def extract(text,label,names):
 start=text.index('\\label{'+label+'}')
 start=text.index('\\begin{tabular}',start)
 block=text[start:text.index('\\end{tabular}',start)]
 rows=[]
 for row in block.split('\\\\'):
  cells=row.split('&')[1:]
  values=[]
  for cell in cells:
   cell=re.sub(r'\\textbf\{([^{}]+)\}',r'\1',cell).strip()
   if re.fullmatch(r'\d+(?:\.\d+)?',cell): values.append(float(cell))
   else: break
  if cells and len(values)==len(cells): rows.append(values)
 assert len(rows)==len(names),(label,len(rows),len(names))
 return [[name,*values] for name,values in zip(names,rows)]
m=source('Method');e=source('Experiments')
few_names=['Qwen3VL-235B','Gemma3-27B','LLaMA3.2-90B','SeedVL-1.5','HAMMER','HAMMER++','RamDG','FKA-Owl','AMD','Qwen2.5VL-3B','Gemma3-4B','CORE (Qwen)','CORE (Gemma)','CORE++']
few=extract(m,'tab:0.1k-2.5k',few_names)
assert all(len(row)==21 for row in few)
benchmarks=[{'name':'DGM⁴','sizes':[100,200,500,750]},{'name':'MDSM','sizes':[100,200,500,750]},{'name':'MMFakeBench','sizes':[100,200,300,350]},{'name':'NewsCLIPpings','sizes':[100,200,500,750]}]
data={'fewshot':{'rows':few,'benchmarks':benchmarks},'tables':[]}
def add(key,title,label,names,headers,description,ref,decimals=2):
 rows=extract(e,label,names)
 assert all(len(row)==len(headers) for row in rows),(key,rows)
 data['tables'].append(dict(key=key,title=title,rows=rows,headers=headers,description=description,source=ref,decimals=decimals))
bh=['Method','DGM⁴','MDSM','MMFakeBench','NewsCLIPpings']
add('full','Large-scale Training','tab:large-scale',['HAMMER','HAMMER++','RamDG','FKA-Owl','AMD','Qwen2.5VL-3B','Gemma3-4B','CORE (Qwen)','CORE (Gemma)','CORE++'],['Method','SAMM','MDSM','NewsCLIPpings'],'Train on the full SAMM and MDSM datasets and 200,000 randomly sampled NewsCLIPpings examples.','Table 4(a)')
add('cross','Cross-dataset Zero-shot Generalization','tab:cross_dataset_results',['HAMMER','FKA-Owl','AMD','CORE (Qwen)','CORE++'],['Method','NewsCLIPpings','DGM⁴','MMFakeBench','MDSM'],'Train on a mixed 3,000-sample subset of three datasets, then evaluate directly on the held-out fourth dataset without target-dataset adaptation.','Table 4(b)',1)
add('timely','Time-sensitive News','tab:time_sensitive_results',['AMD','HAMMER','FKA-Owl','CORE (Qwen)','CORE++'],['Method','Accuracy (%)'],'Evaluate on 100 collected time-sensitive fake news samples, most covering events from 2025. This is the manuscript’s dedicated time-sensitive evaluation set.','Table 4(d)',1)
add('prompt','Direct Prompting vs. Training','tab:prompt_vs_train',['Qwen2.5-VL-3B','Llama-3.2-Vision-90B','Seed-VL-1.6','CORE (Qwen)','CORE++'],bh,'Prompt-only baselines receive conflict-oriented instructions without MBPT or CPT. The trained CORE models use 100 adaptation samples per benchmark.','Table 4(e)',1)
add('mbpt-components','MBPT Loss Components','tab:mbpt_loss_ablation',['Without L_cl','Without L_o2vqa','Full MBPT'],['Loss configuration',*bh[1:]],'Remove contrastive alignment or object-to-visual question-answering supervision from modality bridging pre-training.','Table 6(a)')
add('cpt-components','CPT Loss Components','tab:cpt_loss_ablation',['Without L_sfp','Without L_cr','Full CPT'],['Loss configuration',*bh[1:]],'Compare the two loss-removal variants and the full conflict-perception objective. Variant names follow the source table.','Table 6(b)')
add('mbpt-objective','Alignment Objective','tab:mbpt_loss',['MSE','Contrastive'],['Alignment loss',*bh[1:]],'Compare mean-squared error and contrastive objectives for modality bridging.','Table 5(b)')
add('mbpt-volume','MBPT Training Volume','tab:mbpt_data',['MBPT-0k','MBPT-25k','MBPT-50k','MBPT-75k'],['Training setting',*bh[1:]],'Vary modality bridging pre-training volume across the settings named in the manuscript.','Table 5(a)')
add('cpt-volume','CPT Training Volume','tab:cpt_data',['CPT-0k','CPT-14k','CPT-29k','CPT-50k'],['Training setting',*bh[1:]],'Vary conflict-perception training volume. These labels denote the manuscript’s experimental training settings.','Table 5(c)')

def table(rows,headers,decimals,table_id=None):
 maxima=[max(row[i] for row in rows) for i in range(1,len(headers))]
 out='<div class="table-scroll"><table'+(' id="'+table_id+'"' if table_id else '')+'><caption class="sr-only">Reported detection accuracy (%)</caption><thead><tr>'+''.join('<th scope="col">'+html.escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
 for row in rows:
  cls='highlight' if row[0] in ['CORE++','Full MBPT','Full CPT','Contrastive','MBPT-50k','CPT-29k'] else ''
  out+='<tr class="'+cls+'"><th scope="row">'+html.escape(row[0])+'</th>'
  for i,v in enumerate(row[1:]):
   out+='<td'+(' class="best"' if v==maxima[i] else '')+'>'+format(v,f'.{decimals}f')+'</td>'
  out+='</tr>'
 return out+'</tbody></table></div>'

from bs4 import BeautifulSoup
previous=json.loads((root/'experiments-data.js').read_text(encoding='utf-8').removeprefix('window.CORE_EXPERIMENTS = ').strip().rstrip(';'))
(root/'experiments-data.js').write_text('window.CORE_EXPERIMENTS = '+json.dumps(data,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
p=root/'index.html'
page=BeautifulSoup(p.read_text(encoding='utf-8'),'html.parser')
for item in data['tables']:
    section=page.find(id='exp-'+item['key'])
    section.select_one('.table-scroll').replace_with(BeautifulSoup(table(item['rows'],item['headers'],item['decimals']),'html.parser'))
    section.select_one('.experiment-heading span').string=item['source']
    section.find('p',recursive=False).string=item['description']
rows=[[r[0],*r[1:6]] for r in few]
page.find(id='fewshot-table').clear()
page.find(id='fewshot-table').append(BeautifulSoup(table(rows,['Method','100','200','500','750','Avg.'],1),'html.parser'))
p.write_text(str(page),encoding='utf-8')
for before,after in zip(previous['tables'],data['tables']):
    if before['rows']!=after['rows']:print('Updated:',after['key'],before['rows'][-2:],'=>',after['rows'][-2:])
print('Verified 14 few-shot methods and',len(data['tables']),'additional tables from active source rows.')
