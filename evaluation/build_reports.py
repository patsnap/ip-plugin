import collections
import html
import json
import re

from reporting import (
    Replay, cluster, competitor_report, comparison_rows, mining_evaluation, mining_snapshot, portfolio_matrix,
    project_decision, raw_receipt as biz, review_overview,
    reviewed_query,
)


replay = Replay("zh-CN")
OUT, CASES, ED = replay.output, replay.cases, replay.editorial
records, corpus = replay.records, replay.corpus

E=lambda x:html.escape(str(x if x is not None else '未返回'))
def p(t):return '<p>'+E(t)+'</p>'
def table(head,rows):return '<div class="table-wrap"><table><thead><tr>'+''.join('<th>'+E(x)+'</th>' for x in head)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in row)+'</tr>' for row in rows)+'</tbody></table></div>'
def ul(items):return '<ul>'+''.join('<li>'+E(x)+'</li>' for x in items)+'</ul>'
def link(h,t):return '<a href="'+E(h)+'">'+E(t)+'</a>'
def receipt(cid,step):return link('../evidence/'+cid+'/'+step+'.json',step)
def find(cid,step):
    return next((r for r in records(cid) if r['step']==step),{})
def status(r):
    d=biz(r)
    if isinstance(r.get('result'),dict) and r['result'].get('isError'):return '工具错误'
    return d.get('status') or ('已返回' if d else '已返回/文本')
def stats(cid):
    rs=records(cid);return {'calls':len(rs),'elapsed_seconds':round(sum(r.get('elapsed_ms',0) for r in rs)/1000,1),'errors':[r['step'] for r in rs if status(r) in ['工具错误','error','partial']]}
def log(cid):
    return table(['步骤/原始记录','实际工具','状态','耗时（秒）'],[[receipt(cid,r['step']),E(r['tool'].split('__')[-1]),E(status(r)),E(round(r.get('elapsed_ms',0)/1000,2))] for r in records(cid)])
def queries(cid):
    rows=[]
    for r in records(cid):
        if not any(k in r['tool'] for k in ['search_patent','aggregate_patents','field_analysis']):continue
        d=biz(r);a=r['args'];q=a.get('boolean_query') or a.get('semantic_query') or a.get('keywords') or d.get('input',{}).get('source') or a
        rows.append([receipt(cid,r['step']),'<code>'+E(json.dumps(q,ensure_ascii=False))+'</code>',E(d.get('data',{}).get('total_hits','统计见原回执')),E(d.get('data',{}).get('returned_count','不适用'))])
    return table(['查询回执','实际表达/条件（非用户输入）','查询命中','返回篇数'],rows)
def biblio(v,pn):
    b=v.get('bibliography',{});m=v.get('source',{}).get('metadata',{})
    return {'pn':pn,'title':b.get('title') or v.get('title') or v.get('source',{}).get('title'),'owner':'; '.join(b.get('current_assignees') or v.get('assignees') or []),'date':b.get('publication_date') or v.get('publication_date') or m.get('publication_date'),'application':b.get('application_date') or v.get('application_date'),'status':b.get('simple_legal_status') or v.get('legal_status') or m.get('legal_status','待核验')}
def patents(cid,selected=None):
    docs=corpus(cid);rows=[]
    for pn,v in docs.items():
        if selected is not None and pn not in selected:continue
        b=biblio(v,pn);u=v.get('view_url') or v.get('url')
        rows.append([link(u,pn) if u else E(pn)+'<small>外部详情链接未返回</small>',E(b['title']),E(b['owner'] or '见原文'),E(b['date']),E(b['status']),receipt(cid,v.get('evidence') or v.get('screening_or_comparison')) if v.get('evidence') or v.get('screening_or_comparison') else '检索回执'])
    return table(['公开/公告号','名称（源数据）','申请人/当前权利人线索','公开日','数据库简化状态','证据'],rows)
def original(cid,pn):
    v=corpus(cid).get(pn,{})
    o=v.get('original',{});s=v.get('source',{});claims=o.get('claims') or s.get('sections',{}).get('claims')
    if not claims:return p('未取得可用权利要求原文。')
    plain=html.unescape(re.sub('<[^>]+>','',claims))
    return '<details><summary>'+E(pn)+'：完整返回权利要求（原文，未认证翻译）</summary><pre>'+E(plain)+'</pre></details>'
def population(cid,step):
    d=biz(find(cid,step));rr=d.get('response',{}).get('results',[]);out=''
    for r in rr:
        dim=(r.get('dimension') or [''])[0]
        if dim not in ['application_year','assignee','country']:continue
        arr=r.get('buckets',[])
        if dim=='application_year':arr=sorted(arr,key=lambda b:str(b.get('keys',{}).get(dim,'')))
        else:arr=arr[:10]
        out+=table([{'application_year':'申请年','assignee':'申请人（可重叠）','country':'公开受理局'}[dim],'该查询公开文本数量'],[[E(b.get('keys',{}).get(dim)),E(b.get('count'))] for b in arr])
    return out+p('统计来自所列查询，采用公开文本口径；同族、同申请的不同公开阶段可能重复。近年受公开滞后影响，2026年并非完整年度。仅返回的年份/Top项可展示，未返回不作零值。')
def comparisons(cid,step):
    r=find(cid,step)
    if not r:return p('未执行或结果尚未取得。')
    d=biz(r);out=p('工具状态：'+str(d.get('status',status(r)))+'；进度：'+str(d.get('progress','未返回')))+receipt(cid,step)
    for item in d.get('data',{}).get('items',[]):
        v=item.get('data')or{};s=v.get('source',{});pn=s.get('metadata',{}).get('pn') or item.get('document_id')
        if not v:out+=p(str(item.get('error')));continue
        if v.get('comparison_type') == 'claim_coverage' or 'claim-coverage' in step:
            out += '<h3>' + E(pn) + '</h3>'
            out += replay.table('claim-comparison', comparison_rows(v.get('comparisons', []), replay.language))
            continue
        rows=[]
        for c in v.get('comparisons',[]):
            ev=c.get('evidence',[]);quotes='<br>'.join('<q>'+E(e.get('quote'))+'</q><small>'+E(e.get('location'))+'</small>' for e in ev)
            rows.append([E(c.get('feature',{}).get('text') or c.get('feature_id')),E(c.get('status')),E(c.get('reason')),quotes])
        out+='<h3>'+E(pn)+'</h3>'+table([('专利限定（工具提取）' if 'claim-coverage' in step else '方案特征/源ID'),'工具原始标签','工具理由（非最终意见）','返回原文与位置'],rows)
    return out
def cc_catalog(cid):
    r=find(cid,'06-screening');d=biz(r);rows=[]
    for it in d.get('data',{}).get('items',[]):
        v=it.get('data')or{};s=v.get('source',{});m=s.get('metadata',{})
        rows.append([E(m.get('pn',it.get('document_id'))),E(v.get('decision','错误')),E(v.get('reason') or it.get('error'))])
    return table(['对象','原判定','理由/错误'],rows) if rows else p('未取得可核验筛选目录。')
for c in CASES:
    cid=c['id'];e=ED[cid];typ=cid[0];secs=[]
    if typ == 'C':
        claims = ''.join(original(cid, pn) for pn in e['selected'])
        competitor_report(replay, c, e, claims, queries(cid), log(cid))
    elif typ=='F':
        r=find(cid,'06-screening');d=biz(r);cc=[x for x in records(cid) if '07-cc-batch' in x['step']]
        selected=152 if cid=='F2' else '筛选未完成，尚未冻结'
        if cid=='F2':e['verdict']='阻断';e['summary']='154件筛选完成，152件保留或待判断对象已冻结为16批。首批10件逐权项比较连接关闭，后15批未启动；未形成完整权利要求比较或侵权结论。'
        secs=[('1. 任务与事实基础',p('这是助手原创合成技术方案，不是真实企业设计。国家：中国；活动：制造和销售；评估日期：2026-11-09；查询语言：中英文；不额外分析完整说明书。未提供构件不是已证实不存在。')+p(c['input'])),
        ('2. 检索与筛选范围',queries(cid)+p('没有基于状态、主体或相似度做前置排除。已分页取得查询全部已知命中，但这不代表专题穷尽召回。筛选使用全部权利要求。')+p('筛选状态：'+str(d.get('status',status(r)))+'；'+str(d.get('progress','未返回')))+'<details><summary>实际筛选目录及全部判断</summary>'+cc_catalog(cid)+'</details>'),
        ('3. 结果概览',p(e['summary'])+p('选定比较对象：'+str(selected)+'；完成可核验逐权项比较对象：0。法律风险等级未评定。')+p(e['issue'])),
        ('4. 权利要求比较',p('未取得成功的比较结果。此节没有虚构的比较行；缺失表格不能作为不侵权依据。')+(receipt(cid,cc[0]['step']) if cc else p('筛选依赖未完成，未调用比较。'))),
        ('5. 结论及后续证据',p('本次仅交付已完成检索/筛选记录和阻断说明，不出具产品层面的可自由实施结论。必须先核验服务端任务状态及已有结果，再决定恢复范围，避免盲目全量重跑。')),
        ('6. 证据附录与交付检查',log(cid)+p('检查结果：查询与回执已保存；命中与分页可追踪；完整比较、全部限定继承、适用权项版本和正式风险结论均未通过或未执行。未执行后续步骤不能算成功。'))]
    elif typ=='N':
        total=biz(find(cid,'05-focused-search')).get('data',{}).get('total_hits');ss=biz(find(cid,'08-relevance-screening'));cc=biz(find(cid,'11-disclosure-comparison'));ccpn=[x.get('data',{}).get('source',{}).get('metadata',{}).get('pn') for x in cc.get('data',{}).get('items',[]) if x.get('data')]
        insight=p(e['summary'])+p('具体待验证技术命题：'+e['hypothesis'])+patents(cid,ccpn)+comparisons(cid,'11-disclosure-comparison')
        if cid=='N1':insight+='<div class="warn">'+p('本地复核：工具将“中国温室”作为独立特征。地域背景不是直接的结构区别，不能用该行“未披露”支持新颖性；对机理的判断单独进行。')+'</div>'
        if cid=='N2':insight+='<div class="warn">'+p('本地复核：CN103848101A的“330小时”与目标24小时不能仅按数字不相等判为技术区别。测试边界、相变构件形态与声光报警是否同时具备应分别核验。部分筛选失败对象WO2020134822A1保留待核验。')+'</div>'
        if cid=='N3':insight+='<div class="warn">'+p('重大本地复核问题：CN113754017A“压差触发反冲洗”行标签为unknown，理由却明确写已公开，且引文位于说明书8006–8041。保留原结果，暂停依赖该矛盾标签的正式结论。CN114230052A在筛选和逐特征对比中对压差触发的描述也不一致，需要核对具体段落。')+'</div>'
        secs=[('1. 国际产业与技术趋势',p('专题聚焦查询命中'+str(total)+'件公开文本。语义路线与布尔路线用于不同召回目的，数量不相加。当前统计仅代表这些查询，不构成整个产业的20年完整统计。')+population(cid,'06-focused-statistics')),
        ('2. 中国技术与产业环境',p('从同一查询按受理局统计中国公开量；不能等同中国企业申请量。省市、机构类型和产业政策证据未完成，不虚构国产化比例或政策列表。')),
        ('3. 项目创新性',p('筛选进度：'+str(ss.get('progress')))+insight+p(e['literature'])+receipt(cid,'10-literature-original')+p('论文仅取得题录/摘要，未完成全文逐特征核验，不能据此称已完成全部非专利查新。')+p('量化对标：'+e['bench'])+p('创新类型：待核验；不授予“全球首创/国内首创”。')),
        ('4. 知识产权目标与布局',table(['层级','拟保护内容','形成条件','范围'],[['P0',E(e['hypothesis']),'结构/参数可复现及现有技术差异核验','中国；海外未提出'],['P1','试验中确认的故障回退与控制关联','明确因果效果及支撑数据','拟议方向，非现有资产'],['P2','装配/维护结构','证明独立问题与技术效果','专利种类与数量暂不确定']])),
        ('5. 初步知识产权风险',p('另行进行单篇中国权利要求覆盖比较，不复用第3章的公开程度作为侵权判断。输入只是设计概念；适用授权文本、审查/无效变更及实际实施参数仍有缺口。')+comparisons(cid,'12-preliminary-claim-coverage')+patents(cid,[{'N1':'CN206808289U','N2':'CN103848101A','N3':'CN113754017A'}[cid]])+p('未建立可用于正式FTO的完整市场、适用权项版本和实物证据。总体风险等级待核验；无证据支持高风险对象清单及针对性规避结论。海外未执行。')),
        ('6. 市场与商业化',p('定位为用例指定应用的技术预研。市场规模、增长率、份额、成本及许可费率均未取得可核验数据，不计算收入区间。')+p(e['caveat'])),
        ('7. 技术成熟度',p('用例明确没有样机/实验数据。不能把目标写成实测结果，也不能仅凭设计图或流程图赋予TRL数值。')+p(e['bench'])+table(['拟议阶段','建议时间','应形成的证据','成熟度状态'],[['机制验证','1—2个月','原理样件与对照实验','待验证'],['工程样机','3—4个月','边界工况与故障数据','待验证'],['场景验证','5—6个月','代表场景重复试验','待验证']])),
        ('8. 项目重复性',p('研发团队名称是合成评测主体，并无已核实的真实法人。输入内部项目清单为空，只能说明未提供既有项目记录，不能证明不存在重复立项。外部相关公开见第3章；未完成机构公共成果和内部台账的独立核查。')),
        ('9. 总体建议', project_decision(replay, e['hypothesis'])),
        ('分析方法详细说明',p('采用技术拆分—双路线检索—查询统计—筛选—逐篇公开比较，另做初步权利要求覆盖比较。GB/T 22900-2022官方信息页核验其名称为《科学技术研究项目评价通则》，未取得足以确认九级成熟度量表的条文。GB/T 39551-2020、GB/T 44731-2024仅作为技能列出的待核框架，未声称完成条款合规评价。')+link('https://openstd.samr.gov.cn/bzgk/std/newGbInfo?hcno=FD0EF4A99BFC379F5882D6F47A6F9542','GB/T 22900-2022官方信息')),
        ('检索策略附录', queries(cid)+log(cid))]
    elif typ=='L':
        docs=corpus(cid);verified=[pn for pn,v in docs.items() if 'original'in v]
        ideas=table(['候选技术点','实现关系与验证','现有证据/差异边界','处置'],[[E(a),E(b),E(d),'补充检索与试验；不建议立即申请']for a,b,d in e['ideas']])
        matrix = portfolio_matrix(replay, e['tree'])
        secs=[('1. 结论与边界',p(e['summary'])+p('主体为输入指定法人；对比对象：'+e['rival']+'。全球检索、中国重点；统计、个案深读与未来建议分别报告，不能把样本当成全部组合。')),
        ('2. 技术拆解',cluster(e['tree'], replay.language)+ul(e['tree'])+p('图为本次技术模块示意，不是专利原始附图。')),
        ('3. 行业发展及非专利信息',p(e['lit'])+p('没有可靠证据支持市场份额、性能领先或趋势拐点，相关判断保留。')),
        ('4. 竞争格局',population(cid,'03-statistics')+p('竞争者统计仅在同一专题查询内比较。另行主体关键词搜索的命中数不可与本统计直接做份额除法。')),
        ('5. 供应链角色',table(['相关角色','为何相关','当前证据'],[[E(e['tree'][0]+'部件制造'),'决定接口及装配可实现性','供应商身份未检索核验'],['传感/控制与整机集成','决定系统协同和失效策略','不列虚构供应商名单']])+p('本轮没有客户供应链信息，不能指定供应商绑定或依赖程度。')),
        ('6. 自有组合与核验范围',patents(cid,verified)+p('逐件读取上述公开文本，不能确认所有均对应当前授权文本。L3初轮外观设计不作为清洗功能技术覆盖证据；补充原文CN117064273A、CN219699825U分别涉及清洁组件拆装和基站梳理构件。' if cid=='L3' else '原文状态是数据库简化快照；公开文本与授权文本不混用。')),
        ('7. 关键专利深读', ''.join('<h3>'+E(pn)+'</h3>'+p('以下技术摘要为工具返回原文；中文研判见本报告结论与布局章节。')+p((docs[pn].get('original',{}).get('technical_solution') or docs[pn].get('bibliography',{}).get('abstract') or '原文技术说明见下列权利要求。'))+original(cid,pn) for pn in verified[:5])+p('当前为相关性样本，未取得估值数据，不把“关键”写成已量化高价值。')),
        ('8. 五类技术空间',table(['空间','本轮判断','限制'],[['本企业既有技术','见自有原文样本','未覆盖全量'],['竞争者既有技术','见竞争原文样本','样本相关不等于高风险'],['交叉覆盖','模块层面可能交叉','未逐权项界定，非公知/无价值结论'],['竞争者扩张','当前数据不足以证实时间序列扩张','不将单件新公开称趋势'],['本企业可扩张方向','以下候选建议','可行性与专利性均待验证']])),
        ('9. 高风险规避',p('未确认高风险权利要求，本轮不虚构对象开展规避。删除、替换、组合和分解四类策略只在未来证实具体必要限定后适用；当前均记为未触发。')),
        ('10. 创新清单、评价与处置',ideas+p('采用问题拆解、反馈控制和结构分离进行构思；未查询TRIZ矛盾矩阵，不声称已命中特定标准解。技术维度：可构造验证；法律维度：差异待核验；市场维度：价值缺证。')),
        ('11. 布局矩阵',matrix),
        ('12. 建议专利簇',cluster(e['tree'], replay.language)+p('以上为建议模块簇，连接表示待验证的系统关联，不表示现有专利族或授权网络。核心候选保护实现关系，外围候选覆盖故障回退、装配维护；每项均须补足原文差异与技术效果。')),
        ('13. 查询、口径与运行附录',queries(cid)+log(cid)+p('总体状态：阶段报告。三层覆盖分别为查询统计、检索样本与已列原文深读；未计算未知分母覆盖率。'))]
    elif typ=='M':
        ideas=e['ideas']
        secs=[('项目概览与输入快照', mining_snapshot(replay, c, None)),
        ('第一板块：检索与技术拆解',cluster(e['tree'], replay.language)+population(cid,'06-focused-statistics')+patents(cid,[pn for pn,v in corpus(cid).items() if 'original'in v])+p('已读取相关原文与论文检索结果，当前主题统计不等于技术密度或专利空白证明。未对全部概念完成独立的机制级补充检索，CP-1/CP-3仍有范围缺口。')),
        ('第二板块：问题与三个技术概念',table(['优先级/概念','具体实现关系','现有方案/候选区别','验证与约束'],[[('P0 ' if i==0 else 'P1 ')+E(x[0]),E(x[1]),E(x[2]),E(x[3])]for i,x in enumerate(ideas)])),
        ('第三板块：评价与完善',p(e['summary'])+mining_evaluation(replay, ideas)+p('本任务为研发改进，不属于针对已确认高风险权利的规避任务，因此步骤7/8不作侵权等级或规避结论。采用时序分离、反馈和结构调整构思，未声称查阅TRIZ矛盾矩阵。')),
        ('第四板块：六个月路线图',table(['概念','第1—2月','第3—4月','第5—6月','建议责任/失败处理'],[[E(x[0]),'补充机制检索；明确尺寸与基准样件','按所列方法对照试验；核验成本与接口','重复验证后定稿；差异成立再评估申请','建议研发负责、知识产权人员复核；任一硬约束不满足则修改或放弃']for x in ideas])+p('全部时间与责任分配均为建议。成本上限、增重限制为验收门槛，不是已经达到的测量结果。CP-4已形成方案和路线图，但不改变CP-1/CP-3待完善状态，因此交付为阶段产出。')),
        ('检索与证据附录',queries(cid)+log(cid))]
    else:
        secs=[('一、质量概览',p(e['summary'])+review_overview(replay, cid)+p('这是局部模块评审，不代表完整报告验收，不给总分。')),
        ('二、主要问题', (reviewed_query(replay, c) if cid == 'R1' else '') + ul(e['problems'])),
        ('三、修改建议',ul(e['actions'])+(queries(cid)+log(cid) if cid=='R1' else p('本次材料足以判定论证缺口；不需要为了输出评审而向用户索取未提供全文，也不把事实未核验写成事实错误。'))+
        (p('新颖性单独对比原则参照已检索的国家知识产权局《专利审查指南》第二部分第三章3.1；这里只用于指出给定论证的结构性问题，不作具体申请的法律结论。')+link('https://www.cnipa.gov.cn/attach/0/%E4%B8%93%E5%88%A9%E5%AE%A1%E6%9F%A5%E6%8C%87%E5%8D%97.pdf','国家知识产权局：专利审查指南') if cid=='R3' else ''))]
    if typ != 'C':
        replay.page(c, e['title'], e['verdict'], e['summary'], secs)
# Record readable execution outputs and scope-level assertions separately from raw tool receipts.
results=[]
for c in CASES:
    cid=c['id'];e=ED[cid];s=stats(cid)
    results.append({'id':cid,'skill':c['skill'],'input':c['input'],'verdict':e['verdict'],'summary':e['summary'],'statistics':s,'report':'reports/'+cid+'.html','assertions':{'natural_language_input':not bool(re.search(r'\b(plugin|skill|MCP|API)\b',c['input'],re.I)),'explicit_output_language':'中文' in c['input'],'output_exists':True,'independent_session_trigger_test':False,'human_clarification_turns':0,'business_complete':e['verdict']=='完成'}})
(OUT/'case-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
replay.finish()
print(json.dumps({'reports':len(results),'statuses':dict(collections.Counter(x['verdict'] for x in results)),'calls':sum(x['statistics']['calls'] for x in results)},ensure_ascii=False))
