from pathlib import Path
from collections import Counter
from urllib.parse import urlsplit
import re
import numpy as np
import torch
from torch import nn
from torch.utils.data import Dataset,DataLoader
ROOT=Path(__file__).resolve().parents[2]

def norm(value):
    p = urlsplit(str(value) if '://' in str(value) else '//' + str(value))
    return (p.netloc + (p.path or '/') + ('?' + p.query if p.query else '')).lower()

def lexical(value):
    try:
        text = norm(value)
        p = urlsplit('//' + text)
        host = p.hostname or ''
        path = p.path or '/'
        counts = Counter(text)
        entropy = -sum((n / len(text) * np.log2(n / len(text)) for n in counts.values())) if text else 0
        return [len(text), len(host), len(path), len(p.query), host.count('.'), sum((c.isdigit() for c in text)), sum((not c.isalnum() for c in text)), entropy, int(bool(re.fullmatch('[\\d.]+', host))), path.count('/'), text.count('-'), text.count('@'), int(p.path in ('', '/') and (not p.query))]
    except ValueError:
        return [0.0] * 13

class MaskedSequenceCNN(nn.Module):

    def __init__(self, vocabulary_size):
        super().__init__()
        self.embedding = nn.Embedding(vocabulary_size, 24, padding_idx=0)
        self.convs = nn.ModuleList([nn.Conv1d(24, 16, k, padding=k // 2) for k in (3, 5, 7)])
        self.projection = nn.Sequential(nn.Linear(96, 32), nn.ReLU(), nn.Dropout(0.3))
        self.head = nn.Linear(32, 1)

    def encode(self, x):
        mask = x.ne(0).unsqueeze(1)
        embedded = self.embedding(x).transpose(1, 2)
        features = torch.cat([torch.relu(conv(embedded)) for conv in self.convs], dim=1)
        maximum = features.masked_fill(~mask, -10000.0).amax(dim=2)
        maximum = torch.where(mask.any(dim=2), maximum, torch.zeros_like(maximum))
        average = (features * mask).sum(dim=2) / mask.sum(dim=2).clamp_min(1)
        return self.projection(torch.cat([maximum, average], dim=1))

    def forward(self, x):
        return self.head(self.encode(x)).squeeze(1)

class CompactImageCNN(nn.Module):

    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(nn.Conv2d(3, 12, 5, stride=2, padding=2), nn.ReLU(), nn.Conv2d(12, 24, 3, stride=2, padding=1), nn.ReLU(), nn.Conv2d(24, 32, 3, stride=2, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d(1))
        self.projection = nn.Sequential(nn.Flatten(), nn.Linear(32, 32), nn.ReLU(), nn.Dropout(0.3))
        self.head = nn.Linear(32, 1)

    def encode(self, x):
        return self.projection(self.features(x))

    def forward(self, x):
        return self.head(self.encode(x)).squeeze(1)

class DenseEncoder(nn.Module):

    def __init__(self, width):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(width, 64), nn.ReLU(), nn.Dropout(0.3), nn.Linear(64, 32), nn.ReLU())
        self.head = nn.Linear(32, 1)

    def encode(self, x):
        return self.layers(x)

    def forward(self, x):
        return self.head(self.encode(x)).squeeze(1)

class ArrayDataset(Dataset):

    def __init__(self, x, y, indices=None, sequence=False, image=False):
        self.x = x
        self.y = np.asarray(y, np.float32)
        self.indices = np.arange(len(y)) if indices is None else np.asarray(indices)
        self.sequence = sequence
        self.image = image

    def __len__(self):
        return len(self.indices)

    def __getitem__(self, i):
        j = self.indices[i]
        x = np.load(ROOT / self.x[j]).astype(np.float32) / 255 if self.image else np.array(self.x[j], copy=True)
        return (torch.as_tensor(x, dtype=torch.long if self.sequence else torch.float32), torch.tensor(self.y[j]))

def url_array(urls):
    result = np.zeros((len(urls), 256), np.uint16)
    for i, url in enumerate(urls):
        b = np.frombuffer(norm(url).encode('utf8')[:256], np.uint8).astype(np.uint16) + 1
        result[i, :len(b)] = b
    return result

def predict(model, dataset, embedding=False):
    model.eval()
    output = []
    with torch.inference_mode():
        for x, _ in DataLoader(dataset, batch_size=128, shuffle=False, num_workers=0):
            z = model.encode(x) if embedding else torch.sigmoid(model(x))
            output.append(z.numpy())
    return np.concatenate(output)
