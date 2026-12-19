import sys; sys.path.insert(0,'build/f1_conn')
from gen2 import *
D=dict(d5=diag('one','>'), dE=diag('one','<'))
decl="    int count = arena->nhot;\n    struct hotspot_struct *h = arena->hotlist;\n"
B=[body('base',**D),
   body('nz=0 init', decl=decl+"    float nz = 0;\n", **D),
   body('nz=0 stmt before loop', decl=decl+"    float nz;\n    nz = 0;\n", **D),
   body('nz=0 loop top', loop="for (; count > 0; --count, ++h) {\n nz = 0;", **D),
   body('nz=0 in for init', loop="for (nz = 0; count > 0; --count, ++h) {", **D),
]
b=body('nz=0 after type',**D).replace("if (h->type != 6) continue;","if (h->type != 6) continue;\n nz = 0;"); B.append(b)
b=body('nz=0 else arm top',**D)
i=b.rindex('} else if (((')
b=b[:i]+'} else { nz = 0; if ((('+b[i+len('} else if ((('):].replace("    }\n    return NULL;","    }}\n    return NULL;"); B.append(b)
write('build/f1_conn/v/v4.txt',B)
