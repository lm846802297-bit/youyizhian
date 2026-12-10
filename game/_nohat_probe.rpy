# -*- coding: utf-8 -*-
## 【已退役 · 2026-10-25】麦卡托「摘帽态」立绘真机渲染验收探针
##
## 退役原因（主人裁定）：摘帽形态「不好看」，正常的麦卡托应**戴着礼帽**。
##   ⇒ 摘帽差分 spr_makkato_cl_barehead / _su 全线下线：
##     · 剧本 3 处 show 已回滚（d5_makkato.rpy 恢复 md5 744a667b…）
##     · _SPR_SIZE / _SPR_FIG / _SPR_BBOX / _SPR_SERIES_DISP_H 登记已全部撤除（count 0）
##     · 立绘图与探针入口均已下线
##
## 保留本文件仅作可追溯（避免"曾经接过又静默消失"无法查证）。
## 🔴 当前状态：门控恒 False，且**不再引用任何图名** ⇒ 零副作用、零 lint 风险。
## 若将来主人改主意要用摘帽态，请重新出图并走完整三表登记（DISP_H 反解见历史记录：956）。

init python:
    # 恒 False：本探针不再具备任何执行路径
    _nohat_probe_armed = False
