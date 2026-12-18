import sys,json
sys.path.insert(0,'tools')
import pe,libscan
for key in ['mdk3dfx','mdkd3d']:
    hits=libscan.scan(pe.load(key),libscan.pinned_libraries())
    json.dump([h for h in hits if h['class']=='exact+sites'],open('build/fx1/'+key+'.json','w'))
