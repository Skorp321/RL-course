import math, torch
import torch.nn.functional as F
torch.manual_seed(7)
torch.set_num_threads(1)

# Четыре сравнения, три голоса за первый текст.
scores = torch.zeros(2,requires_grad=True)
pairs = torch.tensor([[0,1],[0,1],[0,1],[1,0]])
opt = torch.optim.SGD([scores],lr=.5)
for _ in range(60):
    chosen, rejected = scores[pairs].unbind(1)
    loss = -F.logsigmoid(chosen-rejected).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
p = (scores[0]-scores[1]).sigmoid()
assert abs(p.item()-.75)<1e-4
print(scores,p)
