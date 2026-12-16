import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Бинарная политика. Действие 1 получает единицу.
z = torch.tensor(0., requires_grad=True)
opt = torch.optim.SGD([z], lr=.4)
for step in range(40):
    dist = torch.distributions.Bernoulli(logits=z)
    a = dist.sample((64,))  # 64 независимых ответа
    advantage = a - dist.probs.detach()
    loss = -(dist.log_prob(a)*advantage).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
assert z.sigmoid()>.85
print('p(success)', z.sigmoid().item())
