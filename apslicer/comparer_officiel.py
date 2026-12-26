"""Compare nos imprimantes Creality (buse 0,4) aux profils officiels Creality Print.
Préparer : git clone --depth 1 https://github.com/CrealityOfficial/CrealityPrint /tmp/src/cp ; lancer depuis la racine du dépôt."""
import json,glob,os,re,collections
A='resources/profiles/Creality'; B='/tmp/src/cp/resources/profiles/Creality'
def lib(R):
    D={}
    for k in('machine','process','filament'):
        for f in glob.glob(f'{R}/{k}/**/*.json',recursive=True):
            try: j=json.load(open(f)); D[(k,j.get('name') or os.path.basename(f)[:-5])]=j; D.setdefault((k,os.path.basename(f)[:-5]),j)
            except Exception as e: pass
    def r(k,n,d=0):
        j=D.get((k,n))
        if not j or d>12: return {}
        x=dict(r(k,j['inherits'],d+1)) if j.get('inherits') else {}; x.update(j); return x
    return D,r
DA,ra=lib(A); DB,rb=lib(B)
norm=lambda s: re.sub(r'[^a-z0-9.+]','',s.lower().replace('creality',''))
def machines(D,r):
    o={}
    for (k,n),j in D.items():
        if k!='machine': continue
        m=r(k,n); noz=m.get('nozzle_diameter'); noz=noz[0] if isinstance(noz,list) else noz
        if m.get('printer_model') and str(noz)=='0.4' and j.get('instantiation')=='true': o.setdefault(norm(m['printer_model']),(n,m))
    return o
a=machines(DA,ra); b=machines(DB,rb)
print('ici',len(a),'officiel',len(b),'communs',len(set(a)&set(b)))
print('officiels absents ici:',sorted(set(b)-set(a)))
PK=['layer_height','initial_layer_print_height','outer_wall_speed','inner_wall_speed','sparse_infill_speed','internal_solid_infill_speed','top_surface_speed','initial_layer_speed','initial_layer_infill_speed','travel_speed','default_acceleration','outer_wall_acceleration','inner_wall_acceleration','initial_layer_acceleration','travel_acceleration','elefant_foot_compensation','wall_loops']
MK=['printable_height','retraction_length','retraction_speed','z_hop','machine_max_acceleration_extruding','machine_max_speed_x','machine_max_acceleration_x','machine_max_jerk_x','gcode_flavor','extruder_clearance_radius']
def v(x):
    x=x[0] if isinstance(x,list) and x else x
    try: return float(x)
    except Exception: return x
cnt=collections.Counter()
for n in sorted(set(a)&set(b)):
    ma,mb=a[n][1],b[n][1]
    pa,pb=ra('process',ma.get('default_print_profile')),rb('process',mb.get('default_print_profile'))
    d=[]
    for K,x,y in((PK,pa,pb),(MK,ma,mb)):
        for k in K:
            if k in y and v(x.get(k))!=v(y.get(k)): d.append(f'{k}:{v(x.get(k))}→{v(y[k])}'); cnt[k]+=1
    pa_=[re.sub(' ','',str(q.get('printable_area'))) for q in(ma,mb)]
    if pa_[0]!=pa_[1]: d.append('plateau '+pa_[0][-14:]+'→'+pa_[1][-14:])
    print(n,len(d),'; '.join(d)[:420])
print(cnt.most_common())
print('----')
for (k,n),j in sorted(DA.items()):
    if k=='process' and j.get('instantiation')=='true' and re.search(r'Ender-?3 ?V2|CR-6 ?SE|Ender-?3 ?V3 ?SE|Ender3V2|CR6',n):
        print(n,'|',ra(k,n).get('elefant_foot_compensation'),'| dans le fichier' if 'elefant_foot_compensation' in j else '| hérité de '+j.get('inherits',''))
for (k,n),j in sorted(DB.items()):
    if k=='process' and j.get('instantiation')=='true' and re.search(r'Ender-3 V2 |CR-6 SE|Ender-3 V3 SE',n): print('OFF',n,rb(k,n).get('elefant_foot_compensation'))
AP=[json.load(open(f)).get('name','') for f in glob.glob('resources/profiles/APslicer/machine/*.json')]
for t in('CR-30','Ender-3 V3 Mega','Ender-3 V3 Neo','K3','mBox','SPARKX i8','Sermoon D3','Z2','GS-0','K1C 2025','K1 Max 2025'):
    print(t,[x for x in AP if t.lower() in x.lower() and 'reality' in x][:3])
