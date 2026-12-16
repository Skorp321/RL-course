import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Два запроса, G=4, два токена. Классическая редукция по ответам.
def grpo(lp, old, ref, rewards, mask, beta=.04):
    # [B,G] → [B,G,1], population std
    a = (rewards-rewards.mean(1,keepdim=True))/(rewards.std(1,correction=0,keepdim=True)+1e-8)
    a = a.detach().unsqueeze(-1)
    w = (lp-old.detach()).exp()
    gain = torch.minimum(w*a,w.clamp(.8,1.2)*a)
    d = ref.detach()-lp
    kl = d.expm1()-d
    lengths = mask.sum(-1)
    if (lengths==0).any():
        raise ValueError('empty response')
    return -(((gain-beta*kl)*mask).sum(-1)/lengths).mean()

r = torch.tensor([[1.,0,0,1],[1.,1,1,1]])
z = torch.zeros(2,4,2,2,requires_grad=True)
ids = torch.randint(0,2,(2,4,2,1))
lp = z.log_softmax(-1).gather(-1,ids).squeeze(-1)
m = torch.ones_like(lp)
m[0,0,1]=0
loss = grpo(lp,lp.detach(),lp.detach(),r,m)
loss.backward()
assert z.grad[1].abs().sum()==0 and z.grad[0].abs().sum()>0
assert z.grad[0,0,1].abs().sum()==0
print(loss.item(),z.grad.norm())
