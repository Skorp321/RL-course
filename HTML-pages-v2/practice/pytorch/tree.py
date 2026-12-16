import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Общее дерево. Индексы префиксов 0=корень, 1=A, 2=B.
# Две позиции ответа, словарь A=0, B=1. Награда за совпадение.
paths = torch.tensor([[0,0],[0,1],[1,0],[1,1]])
reward = (paths[:,0]==paths[:,1]).double()
base = torch.tensor([[.5,.5],[.8,.2],[.8,.2]],dtype=torch.double).log()
def log_tokens(z):
    p = z.log_softmax(-1)
    a,b = paths.T
    return torch.stack([p[0,a],p[1+a,b]],dim=1)  # [4,2]

old = log_tokens(base)
prob = old.sum(1).exp()
assert torch.allclose(prob,torch.tensor([.4,.1,.4,.1],dtype=torch.double))
v = (prob*reward).sum()
assert abs(v.item()-.5)<1e-8
# Одинаковая стартовая политика. В DPO заданы пары AA>AB и BB>BA.
# GRPO использует фиксированную группу из четырёх разных продолжений.
def objectives(z):
    lp = log_tokens(z)
    ratio = (lp-old).exp()
    adv = (reward-v)[:,None]
    def gain(a):
        return torch.minimum(ratio*a,ratio.clamp(.8,1.2)*a)
    gap = (lp-old).sum(1)
    return {
        'exact': -(lp.sum(1).exp()*reward).sum(),
        'reinforce': -(prob*adv[:,0]*lp.sum(1)).sum(),
        'ppo': -(prob*gain(adv).sum(1)).sum(),
        'dpo': -F.logsigmoid(.2*(gap[[0,3]]-gap[[1,2]])).mean(),
        'grpo': -gain((reward[:,None]-.5)/.5).mean()
    }
grads = {}
for name in objectives(base):
    z = base.clone().requires_grad_()
    loss = objectives(z)[name]
    grad, = torch.autograd.grad(loss,z)
    grads[name] = grad
    # Центральная разность независимо проверяет autograd для всех логитов.
    for j in range(z.numel()):
        dz = torch.zeros_like(base)
        dz.view(-1)[j] = 1e-5
        fd = (objectives(base+dz)[name]-objectives(base-dz)[name])/2e-5
        assert torch.allclose(fd,grad.reshape(-1)[j],atol=1e-7)
    new = base-.3*grad
    print(name, 'J after step',-objectives(new)['exact'].item())
assert torch.allclose(grads['exact'],grads['reinforce'])
assert torch.allclose(grads['exact'],grads['ppo'])
