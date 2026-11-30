import torch

from imgclf.model import build_model


def test_output_shape():
    m = build_model(num_classes=2, freeze_backbone=True, pretrained=False)
    assert m(torch.randn(2, 3, 224, 224)).shape == (2, 2)


def test_backbone_frozen_head_trainable():
    m = build_model(num_classes=2, freeze_backbone=True, pretrained=False)
    assert all(not p.requires_grad for n, p in m.named_parameters() if not n.startswith("fc"))
    assert all(p.requires_grad for p in m.fc.parameters())
