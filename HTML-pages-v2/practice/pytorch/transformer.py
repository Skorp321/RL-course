import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Небольшая авторегрессионная модель. На CUDA выбирается GPU.
# Для каждого запроса верный ответ копирует его последний бит.
# Отложенные контексты имеют другие первые два токена.
import copy
device = 'cuda' if torch.cuda.is_available() else 'cpu'
class TinyLM(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.token = torch.nn.Embedding(6,32)
        self.pos = torch.nn.Embedding(3,32)
        self.block = torch.nn.TransformerEncoderLayer(
            32,4,64,dropout=0.,batch_first=True)
        self.out = torch.nn.Linear(32,6)
    def forward(self,x):
        t = torch.arange(x.size(1),device=x.device)
        h = self.token(x)+self.pos(t)
        causal = t[None,:]>t[:,None]
        return self.out(self.block(h,src_mask=causal))[:,-1].log_softmax(-1)

model = TinyLM().to(device)
p = torch.cartesian_prod(torch.arange(2,6),torch.arange(2,6),torch.arange(2)).to(device)
train = p[p[:,0]!=p[:,1]]
test = p[p[:,0]==p[:,1]]
y = train[:,-1]
opt = torch.optim.AdamW(model.parameters(),lr=.002)
# Демонстрации с систематическим шумом части меток.
for step in range(12):
    labels = torch.where(train[:,0]==2,1-y,y)
    loss = F.nll_loss(model(train),labels)
    opt.zero_grad()
    loss.backward()
    opt.step()
ref = copy.deepcopy(model).eval().requires_grad_(False)
def margin(m):
    lp = m(train)
    rows = torch.arange(len(y),device=device)
    return lp[rows,y]-lp[rows,1-y]
baseline = margin(ref)
opt = torch.optim.AdamW(model.parameters(),lr=.0005)
for step in range(12):
    loss = -F.logsigmoid(.2*(margin(model)-baseline)).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
assert torch.isfinite(loss) and all(t.grad is None for t in ref.parameters())
with torch.no_grad():
    for name,m in [('SFT',ref),('DPO',model.eval())]:
        lp = m(test)
        print(device,name,'accuracy',float((lp.argmax(-1)==test[:,-1]).float().mean()),
              'NLL',float(F.nll_loss(lp,test[:,-1])))
