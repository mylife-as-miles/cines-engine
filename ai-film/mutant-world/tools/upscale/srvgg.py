"""Real-ESRGAN realesr-animevideov3 (SRVGGNetCompact) on CPU, streaming raw RGB frames.

stdin: raw rgb24 frames of W x H; stdout: raw rgb24 frames of (W*s) x (H*s).
Usage: python -I srvgg.py WEIGHTS W H [--bf16] [--frames N] [--log FILE]
"""
import sys, time, argparse
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


class SRVGGNetCompact(nn.Module):
    def __init__(self, num_in_ch=3, num_out_ch=3, num_feat=64, num_conv=16, upscale=4):
        super().__init__()
        self.upscale = upscale
        self.body = nn.ModuleList()
        self.body.append(nn.Conv2d(num_in_ch, num_feat, 3, 1, 1))
        self.body.append(nn.PReLU(num_parameters=num_feat))
        for _ in range(num_conv):
            self.body.append(nn.Conv2d(num_feat, num_feat, 3, 1, 1))
            self.body.append(nn.PReLU(num_parameters=num_feat))
        self.body.append(nn.Conv2d(num_feat, num_out_ch * upscale * upscale, 3, 1, 1))
        self.upsampler = nn.PixelShuffle(upscale)

    def forward(self, x, bf16=False):
        out = x
        with torch.autocast("cpu", dtype=torch.bfloat16, enabled=bf16):
            for layer in self.body:
                out = layer(out)
        # residual add in fp32 so the 8-bit output has no bf16 banding
        out = self.upsampler(out.float())
        return out + F.interpolate(x, scale_factor=self.upscale, mode="nearest")


def load(weights):
    sd = torch.load(weights, map_location="cpu", weights_only=True)
    sd = sd.get("params_ema", sd.get("params", sd))
    last = max(int(k.split(".")[1]) for k in sd if k.startswith("body."))
    out_ch = sd[f"body.{last}.weight"].shape[0]
    scale = int(round((out_ch / 3) ** 0.5))
    num_conv = (last - 2) // 2
    net = SRVGGNetCompact(num_conv=num_conv, upscale=scale)
    net.load_state_dict(sd, strict=True)
    net.eval()
    return net, scale


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("weights")
    ap.add_argument("w", type=int)
    ap.add_argument("h", type=int)
    ap.add_argument("--bf16", action="store_true")
    ap.add_argument("--frames", type=int, default=0)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--log", default="")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    net, s = load(a.weights)
    net = net.to(memory_format=torch.channels_last)
    fsz = a.w * a.h * 3
    inp, outp = sys.stdin.buffer, sys.stdout.buffer
    log = open(a.log, "a") if a.log else sys.stderr
    n, t0 = 0, time.time()
    with torch.inference_mode():
        while True:
            buf = inp.read(fsz)
            if len(buf) < fsz:
                break
            fr = np.frombuffer(buf, np.uint8).reshape(a.h, a.w, 3)
            x = torch.from_numpy(fr.copy()).permute(2, 0, 1).unsqueeze(0).float().div_(255.0)
            x = x.contiguous(memory_format=torch.channels_last)
            y = net(x, bf16=a.bf16)
            y = y.clamp_(0, 1).mul_(255.0).round_().to(torch.uint8)
            outp.write(y[0].permute(1, 2, 0).contiguous().numpy().tobytes())
            n += 1
            if n % 10 == 0 or n <= 3:
                el = time.time() - t0
                print(f"frame {n} {el:.1f}s {el / n:.2f}s/frame", file=log, flush=True)
            if a.frames and n >= a.frames:
                break
    outp.flush()
    el = time.time() - t0
    print(f"done {n} frames {el:.1f}s {el / max(n, 1):.2f}s/frame scale x{s}", file=log, flush=True)


if __name__ == "__main__":
    main()
