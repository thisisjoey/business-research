from final import *
from hand import HAND
TAG=pickle.load(open('tags_final.pkl','rb')); R2=[TAG[int(i)] for i in EI]; q=[n for n,k in enumerate(kt) if int(EI[k]) not in HAND]
print('hand-tagged in test',len(kt)-len(q)); report('FINAL on test, hand-tagged left out',[kt[n] for n in q],[GT[n] for n in q],R2)
