import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Один rollout, четыре эпохи. Среда завершает эпизод после действия.
def surrogate(logp, old, a, eps=.2):
    w = (logp-old).exp()
    return torch.minimum(w*a, w.clamp(1-eps,1+eps)*a)

z = torch.tensor(0., requires_grad=True)
v = torch.tensor(.5, requires_grad=True)
opt = torch.optim.SGD([z,v],lr=.8)
with torch.no_grad():
    behavior = torch.distributions.Bernoulli(logits=z.clone())
    action = behavior.sample((128,))
    old = behavior.log_prob(action)
    returns = action - .05*(old-math.log(.5))
    a = returns-v
for epoch in range(4):
    pi = torch.distributions.Bernoulli(logits=z)
    lp = pi.log_prob(action)
    value_loss = (v-returns).square().mean()
    loss = -surrogate(lp,old,a).mean()+.5*value_loss-.01*pi.entropy()
    opt.zero_grad()
    loss.backward()
    with torch.no_grad():
        # Все метрики относятся к одной политике до шага.
        assert pi.entropy().item() <= math.log(2)+1e-6
        kl = torch.distributions.kl_divergence(behavior,pi)
        clip = ((lp-old).exp().sub(1).abs()>.2).float().mean()
        ev = 1-(returns-v).var()/returns.var()
        print(epoch, float(kl), float(clip), float(pi.entropy()), float(value_loss),float(ev))
    opt.step()
assert z.item()>0
assert torch.allclose(surrogate(torch.tensor([1.5]).log(),torch.zeros(1),torch.ones(1)),torch.tensor([1.2]))
