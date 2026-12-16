import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Вероятность ответа. B — строки, T — позиции, V — словарь.
def logp(z, ids, mask):
    # [B,T-1,V] → [B,T-1,1] → [B,T-1]
    lp = z[:, :-1].log_softmax(-1)
    target = ids[:, 1:, None]
    return lp.gather(-1, target).squeeze(-1) * mask[:, 1:]

z = torch.zeros(1,3,2, requires_grad=True)
lp = logp(z, torch.tensor([[0,1,1]]), torch.tensor([[0,1,1]]))
assert torch.allclose(lp.sum().exp(), torch.tensor(.25))
(-lp.sum()).backward()
assert z.grad[:, -1].abs().sum()==0
print(lp, z.grad)
