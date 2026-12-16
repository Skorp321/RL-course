import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Строки идут парами chosen, rejected. Вход — только позиции ответа.
def sequence(z, ids, mask):
    lp = z.log_softmax(-1).gather(-1,ids[...,None]).squeeze(-1)
    return (lp*mask).sum(-1)
def dpo(lp, ref, beta):
    winner, loser = (lp-ref.detach()).reshape(-1,2).unbind(-1)
    return -F.logsigmoid(beta*(winner-loser)).mean()

z = torch.zeros(2,2,2,requires_grad=True)
ids = torch.tensor([[1,1],[0,1]])
mask = torch.tensor([[1,1],[1,0]])
lp = sequence(z,ids,mask)
ref = lp.detach().clone()
loss = dpo(lp, ref, .2)
loss.backward()
assert abs(loss.item()-math.log(2))<1e-6
assert z.grad[1,1].abs().sum()==0
assert torch.autograd.gradcheck(lambda x:dpo(x,ref.double(),.2),(lp.detach().double().requires_grad_(),))
print(loss.item(), z.grad)
