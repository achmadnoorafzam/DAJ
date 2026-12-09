"""Cnn14_DecisionLevelMax — senibina PANNs (Kong et al., 2020, lesen MIT), versi inferens sahaja.

Disalin daripada panns_inference 0.1.1 / github.com/qiuqiangkong/audioset_tagging_cnn supaya kita
tidak perlu mengimport pakej panns_inference (yang memuat turun fail label melalui `wget` semasa
import). Nama modul/parameter dikekalkan supaya pemberat rasmi boleh dimuat secara `strict`.
"""
import torch
import torch.nn as nn
import torch.nn.functional as F
from torchlibrosa.stft import LogmelFilterBank, Spectrogram


class ConvBlock(nn.Module):
    def __init__(self, cin, cout):
        super().__init__()
        self.conv1 = nn.Conv2d(cin, cout, 3, 1, 1, bias=False)
        self.conv2 = nn.Conv2d(cout, cout, 3, 1, 1, bias=False)
        self.bn1 = nn.BatchNorm2d(cout)
        self.bn2 = nn.BatchNorm2d(cout)

    def forward(self, x, pool_size):
        x = F.relu_(self.bn1(self.conv1(x)))
        x = F.relu_(self.bn2(self.conv2(x)))
        return F.avg_pool2d(x, kernel_size=pool_size)


class Cnn14_DecisionLevelMax(nn.Module):
    """Input: audio 32 kHz [B, N]. Output: kebarangkalian 527 kelas AudioSet setiap 10 ms [B, T, 527]."""

    def __init__(self, sample_rate=32000, window_size=1024, hop_size=320, mel_bins=64,
                 fmin=50, fmax=14000, classes_num=527):
        super().__init__()
        self.ratio = 32
        self.spectrogram_extractor = Spectrogram(n_fft=window_size, hop_length=hop_size,
                                                 win_length=window_size, window="hann", center=True,
                                                 pad_mode="reflect", freeze_parameters=True)
        self.logmel_extractor = LogmelFilterBank(sr=sample_rate, n_fft=window_size, n_mels=mel_bins,
                                                 fmin=fmin, fmax=fmax, ref=1.0, amin=1e-10,
                                                 top_db=None, freeze_parameters=True)
        self.bn0 = nn.BatchNorm2d(64)
        self.conv_block1 = ConvBlock(1, 64)
        self.conv_block2 = ConvBlock(64, 128)
        self.conv_block3 = ConvBlock(128, 256)
        self.conv_block4 = ConvBlock(256, 512)
        self.conv_block5 = ConvBlock(512, 1024)
        self.conv_block6 = ConvBlock(1024, 2048)
        self.fc1 = nn.Linear(2048, 2048, bias=True)
        self.fc_audioset = nn.Linear(2048, classes_num, bias=True)

    def forward(self, x):
        x = self.logmel_extractor(self.spectrogram_extractor(x))  # [B, 1, T, 64]
        frames = x.shape[2]
        x = self.bn0(x.transpose(1, 3)).transpose(1, 3)
        for blk in (self.conv_block1, self.conv_block2, self.conv_block3,
                    self.conv_block4, self.conv_block5):
            x = blk(x, (2, 2))
        x = self.conv_block6(x, (1, 1))
        x = torch.mean(x, dim=3)
        x = F.max_pool1d(x, 3, 1, 1) + F.avg_pool1d(x, 3, 1, 1)
        x = F.relu_(self.fc1(x.transpose(1, 2)))
        seg = torch.sigmoid(self.fc_audioset(x))                    # [B, T/32, 527]
        fw = seg[:, :, None, :].repeat(1, 1, self.ratio, 1).reshape(seg.shape[0], -1, seg.shape[2])
        if fw.shape[1] < frames:
            fw = torch.cat([fw, fw[:, -1:, :].repeat(1, frames - fw.shape[1], 1)], dim=1)
        return fw[:, :frames]
