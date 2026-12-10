# -*- coding: utf-8 -*-
"""
I2V 镜头拼接脚本：按段落把 shot 拼接为整片，shot 间 0.5s 交叉淡化，
段落首尾各 0.5s 淡入淡出。输出 1280x720 / 24fps mp4。
"""
import cv2
import numpy as np
import os
import glob

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(SRC_DIR, "assembled")
os.makedirs(OUT_DIR, exist_ok=True)

FPS = 24.0
W, H = 1280, 720
XFADE = 12  # 交叉淡化帧数（0.5s @24fps）
EDGE = 12   # 段落首尾淡入淡出帧数

# 段落 -> shot 文件（按文件名前缀自动收集，保证顺序）
SEGMENTS = {
    "d1_arrival_road": "d1_arrival_road",
    "d1_arrival_castle": "d1_arrival_castle",
    "manor_world_break": "manor_world_break",
    "d4_ossuary_approach": "d4_ossuary_approach",
}


def read_frames(path):
    cap = cv2.VideoCapture(path)
    frames = []
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frames.append(frame)
    cap.release()
    return frames


def fade_black(frames, n=EDGE):
    """首尾淡入淡出（黑场）"""
    out = []
    total = len(frames)
    for i, f in enumerate(frames):
        if i < n:
            a = i / n
            f = (f * a).astype(np.uint8)
        elif i > total - n:
            a = (total - i) / n
            f = (f * a).astype(np.uint8)
        out.append(f)
    return out


def crossfade(a, b, n=XFADE):
    """a 尾部 n 帧与 b 头部 n 帧交叉淡化，返回拼接后的帧序列"""
    a_tail = a[-n:]
    b_head = b[:n]
    mixed = []
    for i in range(n):
        t = i / n
        m = (a_tail[i].astype(np.float32) * (1 - t) +
             b_head[i].astype(np.float32) * t).astype(np.uint8)
        mixed.append(m)
    return a[:-n] + mixed + b[n:]


def collect_shots(prefix):
    pattern = os.path.join(SRC_DIR, f"*_{prefix}_shot*.mp4")
    files = sorted(glob.glob(pattern))
    return files


def main():
    for seg_name, prefix in SEGMENTS.items():
        files = collect_shots(prefix)
        if not files:
            print(f"[SKIP] {seg_name}: 无镜头")
            continue
        print(f"[BUILD] {seg_name}: {len(files)} shots")
        all_frames = []
        for idx, fp in enumerate(files):
            frames = read_frames(fp)
            if not frames:
                print(f"  !! 读取失败: {os.path.basename(fp)}")
                continue
            if not all_frames:
                all_frames = frames
            else:
                all_frames = crossfade(all_frames, frames)
            print(f"  + {os.path.basename(fp)} ({len(frames)} frames)")
        all_frames = fade_black(all_frames)
        out_path = os.path.join(OUT_DIR, f"i2v_{seg_name}.mp4")
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(out_path, fourcc, FPS, (W, H))
        for f in all_frames:
            writer.write(f)
        writer.release()
        dur = len(all_frames) / FPS
        size = os.path.getsize(out_path)
        print(f"  => {out_path}  {dur:.1f}s  {size/1024/1024:.2f}MB")


if __name__ == "__main__":
    main()
