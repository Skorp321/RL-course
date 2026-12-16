import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Два метода на общих задачах. Парный bootstrap и точный тест.
a = torch.tensor([1.,0,0,0,1,0,1,0])
b = torch.tensor([1.,1,1,0,0,1,1,1])
d = b-a
idx = torch.randint(len(d),(10000,len(d)))
ci = d[idx].mean(1).quantile(torch.tensor([.025,.975]))
n = int((d!=0).sum())
k = min(int((d>0).sum()),int((d<0).sum()))
p = min(1.,2*sum(math.comb(n,i) for i in range(k+1))/2**n)
assert p==.375
print('Delta, CI, p',d.mean(),ci,p)
# pass@2 при 3 успехах из 8
print(1-math.comb(5,2)/math.comb(8,2))
