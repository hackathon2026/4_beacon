#!/usr/bin/env python
"""Test checkpoint loading with jubin's original FMamba code."""

import sys
import torch

# Add local fmamba path (Aurora imports removed)
sys.path.insert(0, '/scratch/connectome/kimbo/beacon-benchmark/scripts/fmamba_local')

print("=" * 60)
print("Environment Info")
print("=" * 60)
print(f"Python: {sys.version}")
print(f"PyTorch: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")

try:
    import mamba_ssm
    print(f"mamba-ssm: {mamba_ssm.__version__}")
except:
    print("mamba-ssm: not found")

try:
    import causal_conv1d
    print(f"causal-conv1d: {causal_conv1d.__version__}")
except:
    print("causal-conv1d: not found")

print("\n" + "=" * 60)
print("Loading FMamba from local (Aurora imports removed)")
print("=" * 60)

try:
    from fmamba import FMamba, fmamba_mlp
    print("✅ FMamba imported successfully")
except Exception as e:
    print(f"❌ Failed to import FMamba: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("Creating FMamba model (5M config: embed_dim=256, depth=12)")
print("=" * 60)

try:
    model = FMamba(
        embed_dim=256,
        num_layers=12,  # 핵심: 12 layers!
        d_state=64,
        d_conv=4,
        expand=2,
        img_size=(96, 96, 96, 20),
        patch_size=(6, 6, 6, 2),
        pe_method='nerf',
        calc_loss_without_background=True,
        input_scaling_method='znorm_zeroback',
        remove_last_layer=True,  # downstream용
        init_weights=False,  # checkpoint에서 로드할 것이므로
    )
    print("✅ FMamba model created successfully")

    # Print model info
    total_params = sum(p.numel() for p in model.parameters())
    print(f"   Total parameters: {total_params:,}")

except Exception as e:
    print(f"❌ Failed to create FMamba: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("Loading checkpoint: 5M_E256.pt")
print("=" * 60)

checkpoint_path = '/storage/connectome/jubin/neuromamba/5M_E256.pt'

try:
    checkpoint = torch.load(checkpoint_path, map_location='cpu')
    print(f"✅ Checkpoint loaded: {checkpoint_path}")
    print(f"   Type: {type(checkpoint)}")

    if isinstance(checkpoint, dict):
        print(f"   Keys: {list(checkpoint.keys())[:10]}...")
        if 'state_dict' in checkpoint:
            state_dict = checkpoint['state_dict']
            print(f"   state_dict keys: {len(state_dict)}")
        else:
            state_dict = checkpoint
            print(f"   Direct state_dict, keys: {len(state_dict)}")
    else:
        state_dict = checkpoint
        print(f"   Direct state_dict, keys: {len(state_dict)}")

except Exception as e:
    print(f"❌ Failed to load checkpoint: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("Analyzing checkpoint keys")
print("=" * 60)

# Print first 20 keys
print("First 20 checkpoint keys:")
for i, k in enumerate(list(state_dict.keys())[:20]):
    v = state_dict[k]
    print(f"  {i}: {k} -> {v.shape}")

print("\n" + "=" * 60)
print("Analyzing model keys")
print("=" * 60)

model_keys = list(model.state_dict().keys())
print(f"Model has {len(model_keys)} keys")
print("First 20 model keys:")
for i, k in enumerate(model_keys[:20]):
    v = model.state_dict()[k]
    print(f"  {i}: {k} -> {v.shape}")

print("\n" + "=" * 60)
print("Attempting to load state_dict")
print("=" * 60)

# Handle prefix and key name mapping
encoder_state = {}
for k, v in state_dict.items():
    # Remove DDP prefix
    if k.startswith("_forward_module.model."):
        new_k = k[22:]  # len("_forward_module.model.") = 22
    elif k.startswith("model."):
        new_k = k[6:]
    else:
        new_k = k

    # Map Aurora Mamba2 key names to standard mamba-ssm 2.2.5
    # conv_xBC -> conv1d (different naming in Aurora custom mamba2)
    new_k = new_k.replace("conv_xBC", "conv1d")

    encoder_state[new_k] = v

print(f"Processed {len(encoder_state)} keys")
print("First 10 processed keys:")
for i, k in enumerate(list(encoder_state.keys())[:10]):
    print(f"  {i}: {k} -> {encoder_state[k].shape}")

try:
    missing_keys, unexpected_keys = model.load_state_dict(encoder_state, strict=False)

    print(f"\n✅ State dict loaded!")
    print(f"   Missing keys: {len(missing_keys)}")
    print(f"   Unexpected keys: {len(unexpected_keys)}")

    if missing_keys:
        print(f"\n   Missing keys (first 10):")
        for k in missing_keys[:10]:
            print(f"      - {k}")

    if unexpected_keys:
        print(f"\n   Unexpected keys (first 10):")
        for k in unexpected_keys[:10]:
            print(f"      - {k}")

    if not missing_keys and not unexpected_keys:
        print("\n🎉 PERFECT MATCH! All keys loaded successfully!")

except Exception as e:
    print(f"❌ Failed to load state_dict: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Testing forward pass")
print("=" * 60)

try:
    model.eval()
    if torch.cuda.is_available():
        model = model.cuda()
        dummy_input = torch.randn(1, 1, 96, 96, 96, 20).cuda()
    else:
        dummy_input = torch.randn(1, 1, 96, 96, 96, 20)

    with torch.no_grad():
        output = model(dummy_input)

    if isinstance(output, (list, tuple)):
        print(f"✅ Forward pass successful!")
        print(f"   Output type: {type(output)}")
        print(f"   Output[0] shape: {output[0].shape}")
    else:
        print(f"✅ Forward pass successful!")
        print(f"   Output shape: {output.shape}")

except Exception as e:
    print(f"❌ Forward pass failed: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("Test completed!")
print("=" * 60)
