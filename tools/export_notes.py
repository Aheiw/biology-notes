"""Export the biology folder, resolving the site's five Dataview queries.

The source vault is read-only. Generated content lives in this repository.
Unknown queries stop the export instead of disappearing from the website.
"""
from pathlib import Path
import argparse,collections,json,re,shutil,hashlib
from datetime import datetime
import yaml

PROJECT=Path(__file__).resolve().parents[1]
PREFIX='Aheiw/生物/'

def split_note(p):
    s=p.read_text(encoding='utf-8-sig')
    if s.startswith('---\n'):
        _,meta,body=s.split('---\n',2)
        return yaml.safe_load(meta) or {},body
    return {},s

def cell(s):
    return str(s).replace('|','&#124;').replace('\n',' ')

def table(headers,rows):
    return '\n'.join(['| '+' | '.join(headers)+' |','| '+' | '.join('---' for _ in headers)+' |']+['| '+' | '.join(map(cell,row))+' |' for row in rows])

def query_table(query,source):
    m=re.search(r'FROM "([^"\n]+)"',query)
    if not m or not m[1].startswith(PREFIX):raise ValueError('Unrecognized Dataview source: '+query)
    folder=source/m[1][len(PREFIX):]
    records=[]
    for p in folder.rglob('*.md'):
        meta,_=split_note(p)
        if meta.get('章节'):records.append(dict(meta,p=p))
    records.sort(key=lambda r:(r['章序'],r['p'].stem))
    link=lambda r:'[['+r['p'].stem+']]'
    if 'GROUP BY 章节' in query:
        groups=collections.defaultdict(list)
        for r in records:groups[r['章节']].append(r)
        rows=[(k,'、'.join(link(r) for r in group)) for k,group in groups.items()]
        return table(['章节','知识笔记'],rows)
    if 'dateformat(file.mtime' in query:
        recent=sorted(records,key=lambda r:r['p'].stat().st_mtime,reverse=True)[:8]
        return table(['笔记','修改时间'],[(link(r),datetime.fromtimestamp(r['p'].stat().st_mtime).strftime('%m-%d %H:%M')) for r in recent])
    if 'contains(类型, "实验")' in query:
        include_flow='OR 类型 = "技术流程"' in query
        records=[r for r in records if '实验' in r.get('类型','') or (include_flow and r.get('类型')=='技术流程')]
        if include_flow:return table(['主题','类型','章节'],[(link(r),r['类型'],r['章节']) for r in records])
        return table(['实验','章节','观察与判断要点'],[(link(r),r['章节'],r['概述']) for r in records])
    if '概述 AS 核心内容' in query:
        return table(['主题','章节','核心内容'],[(link(r),r['章节'],r['概述']) for r in records])
    raise ValueError('Unrecognized Dataview query: '+query)

def homepage_link(m):
    embed,target=m.group(1),m.group(2)
    base,*alias=target.split('|',1)
    name,*anchor=base.split('#',1)
    if name in ('00 生物知识库','00 生物知识库.md','生物知识库','生物知识库.md'):
        base='index'+('#'+anchor[0] if anchor else '')
        return embed+'[['+base+'|'+(alias[0] if alias else '生物知识库')+']]'
    return m.group(0)

def export(source):
    source=source.resolve()
    home_file=source/'00 生物知识库.md' if (source/'00 生物知识库.md').is_file() else source/'生物知识库.md'
    if not home_file.is_file():raise ValueError('Expected the biology folder containing 00 生物知识库.md or 生物知识库.md')
    dest=PROJECT/'content';dest.mkdir(exist_ok=True)
    manifest_path=PROJECT/'.quartz-cache/biology-export.json'
    old=json.loads(manifest_path.read_text(encoding='utf-8')) if manifest_path.exists() else {}
    files={};queries=0
    for p in source.rglob('*'):
        if not p.is_file() or p.suffix not in ('.md','.canvas','.png','.jpg','.jpeg','.gif','.webp','.svg','.pdf'):continue
        rel=p.relative_to(source)
        if any(part.startswith('.') for part in rel.parts):continue
        if p.name in ('00 生物知识库.md','生物知识库.md'):rel=Path('index.md')
        if p.suffix=='.md':
            meta,body=split_note(p)
            def convert(m):
                nonlocal queries
                queries+=1
                return query_table(m[1],source)+'\n'
            body=re.sub(r'```dataview\s*\n(.*?)```',convert,body,flags=re.S)
            if '```dataview' in body:raise ValueError('Unresolved Dataview block: '+str(p))
            body=body.replace(PREFIX,'')
            # KaTeX text labels need text mode inside math environments.
            body=re.sub(r'(\$\$?)(.+?)\1',lambda m:m[1]+re.sub(r'([\u4e00-\u9fff]+)',lambda c:r'\text{'+c[1]+'}',m[2])+m[1],body,flags=re.S)
            body=re.sub(r'(!?)\[\[([^\]]+)\]\]',homepage_link,body)
            h=re.search(r'^# (.+)\n',body,re.M)
            meta['title']=h[1] if h else p.stem
            if h:body=body[:h.start()]+body[h.end():]
            files[rel.as_posix()]=('---\n'+yaml.safe_dump(meta,allow_unicode=True,sort_keys=False)+'---\n'+body.lstrip()).encode('utf-8')
        elif p.suffix=='.canvas':
            canvas=json.loads(p.read_text(encoding='utf-8'))
            for node in canvas['nodes']:
                if node.get('file','').startswith(PREFIX):node['file']=node['file'][len(PREFIX):]
                if node.get('file')=='生物知识库.md':node['file']='index.md'
            files[rel.as_posix()]=(json.dumps(canvas,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
        else:files[rel.as_posix()]=p.read_bytes()
    # Delete only stale files recorded as generated by this script.
    for rel in set(old)-set(files):
        stale=(dest/rel).resolve()
        if not stale.is_relative_to(dest.resolve()):raise ValueError('Invalid export path')
        if stale.is_file() and hashlib.sha256(stale.read_bytes()).hexdigest()==old[rel]:stale.unlink()
    for rel,data in files.items():
        target=dest/rel;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    manifest_path.parent.mkdir(parents=True,exist_ok=True)
    manifest_path.write_text(json.dumps({rel:hashlib.sha256(b).hexdigest() for rel,b in files.items()},ensure_ascii=False,indent=2),encoding='utf-8')
    report=dict(markdown=sum(p.endswith('.md') for p in files),canvas=sum(p.endswith('.canvas') for p in files),images=sum(p.endswith(('.png','.jpg')) for p in files),dataview_tables=queries)
    print(json.dumps(report,ensure_ascii=True))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True)
    export(parser.parse_args().source)
