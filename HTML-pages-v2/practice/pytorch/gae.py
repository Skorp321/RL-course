import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Последняя ось — время. V содержит дополнительный bootstrap.
@torch.no_grad()
def gae(r, v, done, gamma=1., lam=.9):
    carry = 0.
    out = torch.zeros_like(r)
    for t in reversed(range(r.size(-1))):
        g = gamma*(1.-done[...,t])
        delta = r[...,t]+g*v[...,t+1]-v[...,t]
        carry = delta+g*lam*carry
        out[...,t] = carry
    return out

v = torch.full((4,),.5,requires_grad=True)
a = gae(torch.tensor([0.,0.,1.]), v, torch.tensor([0.,0.,1.]))
assert torch.allclose(a,torch.tensor([.405,.45,.5]))
target = (v[:-1]+a).detach()
logits = torch.zeros(3,2,requires_grad=True)
loss = -(logits.log_softmax(-1)[:,1]*a).mean()+.5*(v[:-1]-target).square().mean()
loss.backward()
print(a, v.grad, logits.grad)
