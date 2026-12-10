# -*- coding: utf-8 -*-
## 立绘（既有 380 张人物美术）声明 —— 由 tools/spr_import.py 生成，勿手改
## 共 376 张，1057x1400 JPEG（无 alpha，伪立绘，见 art-bible §1.4）
## 命名 spr_{char}_{NN}.jpg，{char} 取 §5 角色码。
## init offset 0 > images.rpy 的 -4，故同名 image 会覆盖其 Solid 占位
init offset = 0

## ---- spr_fit：竖幅人物图适配立绘位（§1.4 伪立绘）----
## 1057x1400(3:4) → 缩放到高 1040、宽约 785，贴角色位下对齐；
## 无 alpha 故为矩形卡片，建议剧本里再镶边框遮边（见 §1.4 镶框示例）。
init python:
    def spr_fit(img, h=1040):
        from renpy.display.transform import Transform
        return Transform(img, size=(int(round(h * 1057.0 / 1400.0)), h))

## ---- 立绘图像声明 ----
# spr_hiasa_01.jpg  走廊恭立
image spr_hiasa_01 = "images/spr/spr_hiasa_01.jpg"
# spr_hiasa_02.jpg  走廊月光剪影
image spr_hiasa_02 = "images/spr/spr_hiasa_02.jpg"
# spr_hiasa_03.jpg  掀额露真容
image spr_hiasa_03 = "images/spr/spr_hiasa_03.jpg"
# spr_hiasa_04.jpg  走廊端茶盘
image spr_hiasa_04 = "images/spr/spr_hiasa_04.jpg"
# spr_hiasa_05.jpg  厨房备餐侧影
image spr_hiasa_05 = "images/spr/spr_hiasa_05.jpg"
# spr_hiasa_06.jpg  楼梯平台俯视
image spr_hiasa_06 = "images/spr/spr_hiasa_06.jpg"
# spr_hiasa_07.jpg  地牢铁门前掌灯
image spr_hiasa_07 = "images/spr/spr_hiasa_07.jpg"
# spr_hiasa_08.jpg  肖像画前对视
image spr_hiasa_08 = "images/spr/spr_hiasa_08.jpg"
# spr_hiasa_09.jpg  雪夜窗前独坐
image spr_hiasa_09 = "images/spr/spr_hiasa_09.jpg"
# spr_hiasa_10.jpg  真容安娜斯塔西亚
image spr_hiasa_10 = "images/spr/spr_hiasa_10.jpg"
# spr_hiasa_11.jpg  早餐送至伊都房门前
image spr_hiasa_11 = "images/spr/spr_hiasa_11.jpg"
# spr_hiasa_12.jpg  揪住扭打中的双胞胎
image spr_hiasa_12 = "images/spr/spr_hiasa_12.jpg"
# spr_hiasa_13.jpg  保险柜前取备用钥匙
image spr_hiasa_13 = "images/spr/spr_hiasa_13.jpg"
# spr_hiasa_14.jpg  弄坏楼梯扶手
image spr_hiasa_14 = "images/spr/spr_hiasa_14.jpg"
# spr_hiasa_15.jpg  厨房准备午餐
image spr_hiasa_15 = "images/spr/spr_hiasa_15.jpg"
# spr_hiasa_16.jpg  掀额露真容侧面
image spr_hiasa_16 = "images/spr/spr_hiasa_16.jpg"
# spr_hiasa_17.jpg  年轻时的绢代
image spr_hiasa_17 = "images/spr/spr_hiasa_17.jpg"
# spr_hiasa_18.jpg  安娜斯塔西亚公主时期
image spr_hiasa_18 = "images/spr/spr_hiasa_18.jpg"
# spr_hiasa_19.jpg  置棺室内心崩溃
image spr_hiasa_19 = "images/spr/spr_hiasa_19.jpg"
# spr_hiasa_20.jpg  皇族盛装回望
image spr_hiasa_20 = "images/spr/spr_hiasa_20.jpg"
# spr_marie_01.jpg  单人基准_居中低发髻抱福尔摩斯
image spr_marie_01 = "images/spr/spr_marie_01.jpg"
# spr_marie_02.jpg  单人半身标准像
image spr_marie_02 = "images/spr/spr_marie_02.jpg"
# spr_marie_03.jpg  手持青少年版福尔摩斯
image spr_marie_03 = "images/spr/spr_marie_03.jpg"
# spr_marie_04.jpg  率先向访客发问
image spr_marie_04 = "images/spr/spr_marie_04.jpg"
# spr_twins_05.jpg　双人同框（万里绘/加奈绘共用）
image spr_twins_05 = "images/spr/spr_twins_05.jpg"
# spr_twins_06.jpg　双人同框（万里绘/加奈绘共用）
image spr_twins_06 = "images/spr/spr_twins_06.jpg"
# spr_marie_07.jpg  好奇围着访客打转
image spr_marie_07 = "images/spr/spr_marie_07.jpg"
# spr_marie_08.jpg  楼梯口仰望断裂扶手
image spr_marie_08 = "images/spr/spr_marie_08.jpg"
# spr_marie_09.jpg  昏暗房间地板枯坐
image spr_marie_09 = "images/spr/spr_marie_09.jpg"
# spr_marie_10.jpg  桌前排数字游戏
image spr_marie_10 = "images/spr/spr_marie_10.jpg"
# spr_marie_11.jpg  抢先开口提问
image spr_marie_11 = "images/spr/spr_marie_11.jpg"
# spr_marie_12.jpg  蹲地翻书
image spr_marie_12 = "images/spr/spr_marie_12.jpg"
# spr_twins_13.jpg　双人同框（万里绘/加奈绘共用）
image spr_twins_13 = "images/spr/spr_twins_13.jpg"
# spr_marie_14.jpg  读那封约信
image spr_marie_14 = "images/spr/spr_marie_14.jpg"
# spr_marie_15.jpg  雪地中张望
image spr_marie_15 = "images/spr/spr_marie_15.jpg"
# spr_marie_16.jpg  抱膝坐在昏暗房间
image spr_marie_16 = "images/spr/spr_marie_16.jpg"
# spr_twins_17.jpg　双人同框（万里绘/加奈绘共用）
image spr_twins_17 = "images/spr/spr_twins_17.jpg"
# spr_marie_18.jpg  吃茶点
image spr_marie_18 = "images/spr/spr_marie_18.jpg"
# spr_marie_19.jpg  镜前整理围裙
image spr_marie_19 = "images/spr/spr_marie_19.jpg"
# spr_marie_20.jpg  歪头微笑
image spr_marie_20 = "images/spr/spr_marie_20.jpg"
# spr_ito_01.jpg  古董房枯坐
image spr_ito_01 = "images/spr/spr_ito_01.jpg"
# spr_ito_02.jpg  古董房抚甲胄
image spr_ito_02 = "images/spr/spr_ito_02.jpg"
# spr_ito_03.jpg  地狱之门内祈祷
image spr_ito_03 = "images/spr/spr_ito_03.jpg"
# spr_ito_04.jpg  唱片机前聆听
image spr_ito_04 = "images/spr/spr_ito_04.jpg"
# spr_ito_05.jpg  烛下写信
image spr_ito_05 = "images/spr/spr_ito_05.jpg"
# spr_ito_06.jpg  走廊夜行
image spr_ito_06 = "images/spr/spr_ito_06.jpg"
# spr_ito_07.jpg  书架前取唱片
image spr_ito_07 = "images/spr/spr_ito_07.jpg"
# spr_ito_08.jpg  窗边远望
image spr_ito_08 = "images/spr/spr_ito_08.jpg"
# spr_ito_09.jpg  镜前整理指环
image spr_ito_09 = "images/spr/spr_ito_09.jpg"
# spr_ito_10.jpg  礼拜堂独坐
image spr_ito_10 = "images/spr/spr_ito_10.jpg"
# spr_ito_11.jpg  捏糨糊封信封
image spr_ito_11 = "images/spr/spr_ito_11.jpg"
# spr_ito_12.jpg  睡袍独坐读乐谱
image spr_ito_12 = "images/spr/spr_ito_12.jpg"
# spr_ito_13.jpg  地狱之门前开锁
image spr_ito_13 = "images/spr/spr_ito_13.jpg"
# spr_ito_14.jpg  与畝傍争执
image spr_ito_14 = "images/spr/spr_ito_14.jpg"
# spr_ito_15.jpg  手持指挥棒打节拍
image spr_ito_15 = "images/spr/spr_ito_15.jpg"
# spr_ito_16.jpg  窗边看雪
image spr_ito_16 = "images/spr/spr_ito_16.jpg"
# spr_ito_17.jpg  手捧命运交响曲唱片
image spr_ito_17 = "images/spr/spr_ito_17.jpg"
# spr_ito_18.jpg  楼梯上缓行
image spr_ito_18 = "images/spr/spr_ito_18.jpg"
# spr_ito_19.jpg  肖像画前凝望
image spr_ito_19 = "images/spr/spr_ito_19.jpg"
# spr_ito_20.jpg  深夜提灯走向地狱之门
image spr_ito_20 = "images/spr/spr_ito_20.jpg"
# spr_kanae_01.jpg  单人基准_侧发髻持扑克牌
image spr_kanae_01 = "images/spr/spr_kanae_01.jpg"
# spr_kanae_02.jpg  单人半身标准像
image spr_kanae_02 = "images/spr/spr_kanae_02.jpg"
# spr_kanae_03.jpg  手持扑克牌
image spr_kanae_03 = "images/spr/spr_kanae_03.jpg"
# spr_kanae_04.jpg  歪头天真发问
image spr_kanae_04 = "images/spr/spr_kanae_04.jpg"
# spr_kanae_07.jpg  窗边饶有兴味望向访客
image spr_kanae_07 = "images/spr/spr_kanae_07.jpg"
# spr_kanae_08.jpg  闹别扭噘嘴侧头
image spr_kanae_08 = "images/spr/spr_kanae_08.jpg"
# spr_kanae_09.jpg  伸手堵住对方的话
image spr_kanae_09 = "images/spr/spr_kanae_09.jpg"
# spr_kanae_10.jpg  对镜整理发髻
image spr_kanae_10 = "images/spr/spr_kanae_10.jpg"
# spr_kanae_11.jpg  天真冒失发问
image spr_kanae_11 = "images/spr/spr_kanae_11.jpg"
# spr_kanae_12.jpg  蹲地玩牌
image spr_kanae_12 = "images/spr/spr_kanae_12.jpg"
# spr_kanae_14.jpg  读那封写着秘密2点的信
image spr_kanae_14 = "images/spr/spr_kanae_14.jpg"
# spr_kanae_15.jpg  雪地中回望
image spr_kanae_15 = "images/spr/spr_kanae_15.jpg"
# spr_kanae_16.jpg  抱膝坐在昏暗房间
image spr_kanae_16 = "images/spr/spr_kanae_16.jpg"
# spr_kanae_18.jpg  吃茶点
image spr_kanae_18 = "images/spr/spr_kanae_18.jpg"
# spr_kanae_19.jpg  镜前整理围裙
image spr_kanae_19 = "images/spr/spr_kanae_19.jpg"
# spr_kanae_20.jpg  微笑着招手
image spr_kanae_20 = "images/spr/spr_kanae_20.jpg"
# spr_yugao_01.jpg  肖像画前
image spr_yugao_01 = "images/spr/spr_yugao_01.jpg"
# spr_yugao_02.jpg  阳台望蝶
image spr_yugao_02 = "images/spr/spr_yugao_02.jpg"
# spr_yugao_03.jpg  长桌冷眼旁观
image spr_yugao_03 = "images/spr/spr_yugao_03.jpg"
# spr_yugao_04.jpg  礼拜堂管风琴
image spr_yugao_04 = "images/spr/spr_yugao_04.jpg"
# spr_yugao_05.jpg  图书室读外文书
image spr_yugao_05 = "images/spr/spr_yugao_05.jpg"
# spr_yugao_06.jpg  夜色中庭持黑玫瑰
image spr_yugao_06 = "images/spr/spr_yugao_06.jpg"
# spr_yugao_07.jpg  镜前摘花边帽
image spr_yugao_07 = "images/spr/spr_yugao_07.jpg"
# spr_yugao_08.jpg  雨夜走廊提灯
image spr_yugao_08 = "images/spr/spr_yugao_08.jpg"
# spr_yugao_09.jpg  书房与人对谈
image spr_yugao_09 = "images/spr/spr_yugao_09.jpg"
# spr_yugao_10.jpg  雪地黑伞回眸
image spr_yugao_10 = "images/spr/spr_yugao_10.jpg"
# spr_yugao_11.jpg  从楼梯走下初次登场
image spr_yugao_11 = "images/spr/spr_yugao_11.jpg"
# spr_yugao_12.jpg  执起香月的手
image spr_yugao_12 = "images/spr/spr_yugao_12.jpg"
# spr_yugao_13.jpg  谈论黑玫瑰会褪成紫色
image spr_yugao_13 = "images/spr/spr_yugao_13.jpg"
# spr_yugao_14.jpg  静马死后卧床憔悴
image spr_yugao_14 = "images/spr/spr_yugao_14.jpg"
# spr_yugao_15.jpg  惊见静马尸体尖叫昏厥
image spr_yugao_15 = "images/spr/spr_yugao_15.jpg"
# spr_yugao_16.jpg  湖边之约
image spr_yugao_16 = "images/spr/spr_yugao_16.jpg"
# spr_yugao_17.jpg  窗边望夜色
image spr_yugao_17 = "images/spr/spr_yugao_17.jpg"
# spr_yugao_18.jpg  手持寓言书
image spr_yugao_18 = "images/spr/spr_yugao_18.jpg"
# spr_yugao_19.jpg  咖啡馆接受求婚
image spr_yugao_19 = "images/spr/spr_yugao_19.jpg"
# spr_yugao_20.jpg  褪下花边帽回望
image spr_yugao_20 = "images/spr/spr_yugao_20.jpg"
# spr_tashima_01.jpg  书斋端坐
image spr_tashima_01 = "images/spr/spr_tashima_01.jpg"
# spr_tashima_02.jpg  肖像画前站立
image spr_tashima_02 = "images/spr/spr_tashima_02.jpg"
# spr_tashima_03.jpg  军装旧照
image spr_tashima_03 = "images/spr/spr_tashima_03.jpg"
# spr_tashima_04.jpg  书房挥毫
image spr_tashima_04 = "images/spr/spr_tashima_04.jpg"
# spr_tashima_05.jpg  主持家族会议
image spr_tashima_05 = "images/spr/spr_tashima_05.jpg"
# spr_tashima_06.jpg  窗前抽雪茄
image spr_tashima_06 = "images/spr/spr_tashima_06.jpg"
# spr_tashima_07.jpg  与妻子绢代对坐
image spr_tashima_07 = "images/spr/spr_tashima_07.jpg"
# spr_tashima_08.jpg  翻阅账本
image spr_tashima_08 = "images/spr/spr_tashima_08.jpg"
# spr_tashima_09.jpg  卧榻病容
image spr_tashima_09 = "images/spr/spr_tashima_09.jpg"
# spr_tashima_10.jpg  礼拜堂威严
image spr_tashima_10 = "images/spr/spr_tashima_10.jpg"
# spr_tashima_11.jpg  庭院训示子孙
image spr_tashima_11 = "images/spr/spr_tashima_11.jpg"
# spr_tashima_12.jpg  手持拐杖巡视宅邸
image spr_tashima_12 = "images/spr/spr_tashima_12.jpg"
# spr_tashima_13.jpg  哈尔滨青年时期1918
image spr_tashima_13 = "images/spr/spr_tashima_13.jpg"
# spr_tashima_14.jpg  与绢代初遇
image spr_tashima_14 = "images/spr/spr_tashima_14.jpg"
# spr_tashima_15.jpg  检阅今镜重工
image spr_tashima_15 = "images/spr/spr_tashima_15.jpg"
# spr_tashima_16.jpg  雪地披军大衣
image spr_tashima_16 = "images/spr/spr_tashima_16.jpg"
# spr_tashima_17.jpg  翻阅家族谱系
image spr_tashima_17 = "images/spr/spr_tashima_17.jpg"
# spr_tashima_18.jpg  肖像画揭幕仪式
image spr_tashima_18 = "images/spr/spr_tashima_18.jpg"
# spr_tashima_19.jpg  病榻上握拳
image spr_tashima_19 = "images/spr/spr_tashima_19.jpg"
# spr_tashima_20.jpg  棺中安眠
image spr_tashima_20 = "images/spr/spr_tashima_20.jpg"
# spr_arima_01.jpg  马厩持鞭
image spr_arima_01 = "images/spr/spr_arima_01.jpg"
# spr_arima_02.jpg  查看赛马照片
image spr_arima_02 = "images/spr/spr_arima_02.jpg"
# spr_arima_03.jpg  牧场围栏远望
image spr_arima_03 = "images/spr/spr_arima_03.jpg"
# spr_arima_04.jpg  马厩抚摸马鼻
image spr_arima_04 = "images/spr/spr_arima_04.jpg"
# spr_arima_05.jpg  房间听唱片
image spr_arima_05 = "images/spr/spr_arima_05.jpg"
# spr_arima_06.jpg  握马鞭站立
image spr_arima_06 = "images/spr/spr_arima_06.jpg"
# spr_arima_07.jpg  窗边远眺
image spr_arima_07 = "images/spr/spr_arima_07.jpg"
# spr_arima_08.jpg  翻阅马匹名册
image spr_arima_08 = "images/spr/spr_arima_08.jpg"
# spr_arima_09.jpg  雪地牵马
image spr_arima_09 = "images/spr/spr_arima_09.jpg"
# spr_arima_10.jpg  肖像画前侧身
image spr_arima_10 = "images/spr/spr_arima_10.jpg"
# spr_arima_11.jpg  抚摸赛马里德伯
image spr_arima_11 = "images/spr/spr_arima_11.jpg"
# spr_arima_12.jpg  唱机前放 LP 唱片
image spr_arima_12 = "images/spr/spr_arima_12.jpg"
# spr_arima_13.jpg  电话亭通话
image spr_arima_13 = "images/spr/spr_arima_13.jpg"
# spr_arima_14.jpg  擦拭马具
image spr_arima_14 = "images/spr/spr_arima_14.jpg"
# spr_arima_15.jpg  马场骑马奔驰
image spr_arima_15 = "images/spr/spr_arima_15.jpg"
# spr_arima_16.jpg  房间照片墙前
image spr_arima_16 = "images/spr/spr_arima_16.jpg"
# spr_arima_17.jpg  与双胞胎女儿
image spr_arima_17 = "images/spr/spr_arima_17.jpg"
# spr_arima_18.jpg  雪夜归宅
image spr_arima_18 = "images/spr/spr_arima_18.jpg"
# spr_arima_19.jpg  手持缰绳沉思
image spr_arima_19 = "images/spr/spr_arima_19.jpg"
# spr_arima_20.jpg  书房翻看赛马报
image spr_arima_20 = "images/spr/spr_arima_20.jpg"
# spr_shiizuki_01.jpg  地牢抱膝
image spr_shiizuki_01 = "images/spr/spr_shiizuki_01.jpg"
# spr_shiizuki_02.jpg  地牢铁链束缚
image spr_shiizuki_02 = "images/spr/spr_shiizuki_02.jpg"
# spr_shiizuki_03.jpg  牢房微光下端坐
image spr_shiizuki_03 = "images/spr/spr_shiizuki_03.jpg"
# spr_shiizuki_04.jpg  怀抱婴儿
image spr_shiizuki_04 = "images/spr/spr_shiizuki_04.jpg"
# spr_shiizuki_05.jpg  护身符前祈祷
image spr_shiizuki_05 = "images/spr/spr_shiizuki_05.jpg"
# spr_shiizuki_06.jpg  窗缝透光
image spr_shiizuki_06 = "images/spr/spr_shiizuki_06.jpg"
# spr_shiizuki_07.jpg  蜷缩角落
image spr_shiizuki_07 = "images/spr/spr_shiizuki_07.jpg"
# spr_shiizuki_08.jpg  写下绝笔
image spr_shiizuki_08 = "images/spr/spr_shiizuki_08.jpg"
# spr_shiizuki_09.jpg  肖像画前
image spr_shiizuki_09 = "images/spr/spr_shiizuki_09.jpg"
# spr_shiizuki_10.jpg  雪地回望
image spr_shiizuki_10 = "images/spr/spr_shiizuki_10.jpg"
# spr_shiizuki_11.jpg  铁门后伸手
image spr_shiizuki_11 = "images/spr/spr_shiizuki_11.jpg"
# spr_shiizuki_12.jpg  抚摸刻名戒指特写
image spr_shiizuki_12 = "images/spr/spr_shiizuki_12.jpg"
# spr_shiizuki_13.jpg  昏暗地牢进食
image spr_shiizuki_13 = "images/spr/spr_shiizuki_13.jpg"
# spr_shiizuki_14.jpg  望向高处小窗
image spr_shiizuki_14 = "images/spr/spr_shiizuki_14.jpg"
# spr_shiizuki_15.jpg  与绢代对峙
image spr_shiizuki_15 = "images/spr/spr_shiizuki_15.jpg"
# spr_shiizuki_16.jpg  缝制护身符
image spr_shiizuki_16 = "images/spr/spr_shiizuki_16.jpg"
# spr_shiizuki_17.jpg  私奔青年时期
image spr_shiizuki_17 = "images/spr/spr_shiizuki_17.jpg"
# spr_shiizuki_18.jpg  抱着双胞胎婴儿
image spr_shiizuki_18 = "images/spr/spr_shiizuki_18.jpg"
# spr_shiizuki_19.jpg  地牢墙上刻字
image spr_shiizuki_19 = "images/spr/spr_shiizuki_19.jpg"
# spr_shiizuki_20.jpg  镶珍珠金十字架遗物
image spr_shiizuki_20 = "images/spr/spr_shiizuki_20.jpg"
# spr_unebi_01.jpg  走廊背手
image spr_unebi_01 = "images/spr/spr_unebi_01.jpg"
# spr_unebi_02.jpg  会客室端坐审问
image spr_unebi_02 = "images/spr/spr_unebi_02.jpg"
# spr_unebi_03.jpg  楼梯口回身
image spr_unebi_03 = "images/spr/spr_unebi_03.jpg"
# spr_unebi_04.jpg  肖像画下驻足
image spr_unebi_04 = "images/spr/spr_unebi_04.jpg"
# spr_unebi_05.jpg  雨窗前独酌
image spr_unebi_05 = "images/spr/spr_unebi_05.jpg"
# spr_unebi_06.jpg  书房拍案
image spr_unebi_06 = "images/spr/spr_unebi_06.jpg"
# spr_unebi_07.jpg  客厅训诫儿子
image spr_unebi_07 = "images/spr/spr_unebi_07.jpg"
# spr_unebi_08.jpg  雪地披大衣
image spr_unebi_08 = "images/spr/spr_unebi_08.jpg"
# spr_unebi_09.jpg  镜前审视自我
image spr_unebi_09 = "images/spr/spr_unebi_09.jpg"
# spr_unebi_10.jpg  礼拜堂仰视十字架
image spr_unebi_10 = "images/spr/spr_unebi_10.jpg"
# spr_unebi_11.jpg  灰眼珠凝视对方
image spr_unebi_11 = "images/spr/spr_unebi_11.jpg"
# spr_unebi_12.jpg  点燃线香
image spr_unebi_12 = "images/spr/spr_unebi_12.jpg"
# spr_unebi_13.jpg  晚餐席举杯
image spr_unebi_13 = "images/spr/spr_unebi_13.jpg"
# spr_unebi_14.jpg  储藏室翻找
image spr_unebi_14 = "images/spr/spr_unebi_14.jpg"
# spr_unebi_15.jpg  与木更津无言对峙
image spr_unebi_15 = "images/spr/spr_unebi_15.jpg"
# spr_unebi_16.jpg  端坐第二把交椅上座空着
image spr_unebi_16 = "images/spr/spr_unebi_16.jpg"
# spr_unebi_17.jpg  走廊叱责静马
image spr_unebi_17 = "images/spr/spr_unebi_17.jpg"
# spr_unebi_18.jpg  翻阅遗嘱
image spr_unebi_18 = "images/spr/spr_unebi_18.jpg"
# spr_unebi_19.jpg  窗边远眺庭院
image spr_unebi_19 = "images/spr/spr_unebi_19.jpg"
# spr_unebi_20.jpg  肖像画前独白
image spr_unebi_20 = "images/spr/spr_unebi_20.jpg"
# spr_sugihiko_01.jpg  客厅拘谨
image spr_sugihiko_01 = "images/spr/spr_sugihiko_01.jpg"
# spr_sugihiko_02.jpg  沙发听钢琴曲
image spr_sugihiko_02 = "images/spr/spr_sugihiko_02.jpg"
# spr_sugihiko_03.jpg  向侦探鞠躬委托
image spr_sugihiko_03 = "images/spr/spr_sugihiko_03.jpg"
# spr_sugihiko_04.jpg  楼梯上回首
image spr_sugihiko_04 = "images/spr/spr_sugihiko_04.jpg"
# spr_sugihiko_05.jpg  书房握拳焦虑
image spr_sugihiko_05 = "images/spr/spr_sugihiko_05.jpg"
# spr_sugihiko_06.jpg  客厅护住女儿
image spr_sugihiko_06 = "images/spr/spr_sugihiko_06.jpg"
# spr_sugihiko_07.jpg  雨窗前沉思
image spr_sugihiko_07 = "images/spr/spr_sugihiko_07.jpg"
# spr_sugihiko_08.jpg  翻看旧照片
image spr_sugihiko_08 = "images/spr/spr_sugihiko_08.jpg"
# spr_sugihiko_09.jpg  礼拜堂惊骇
image spr_sugihiko_09 = "images/spr/spr_sugihiko_09.jpg"
# spr_sugihiko_10.jpg  肖像画前仰望
image spr_sugihiko_10 = "images/spr/spr_sugihiko_10.jpg"
# spr_sugihiko_11.jpg  双手拇指互搅
image spr_sugihiko_11 = "images/spr/spr_sugihiko_11.jpg"
# spr_sugihiko_12.jpg  与雾绘隔着门
image spr_sugihiko_12 = "images/spr/spr_sugihiko_12.jpg"
# spr_sugihiko_13.jpg  深施一礼后弓背离去
image spr_sugihiko_13 = "images/spr/spr_sugihiko_13.jpg"
# spr_sugihiko_14.jpg  回忆玛利亚库彻拉
image spr_sugihiko_14 = "images/spr/spr_sugihiko_14.jpg"
# spr_sugihiko_15.jpg  独自饮酒
image spr_sugihiko_15 = "images/spr/spr_sugihiko_15.jpg"
# spr_sugihiko_16.jpg  签署委托文件
image spr_sugihiko_16 = "images/spr/spr_sugihiko_16.jpg"
# spr_sugihiko_17.jpg  走廊疾步
image spr_sugihiko_17 = "images/spr/spr_sugihiko_17.jpg"
# spr_sugihiko_18.jpg  面对畝傍低头
image spr_sugihiko_18 = "images/spr/spr_sugihiko_18.jpg"
# spr_sugihiko_19.jpg  窗边落泪
image spr_sugihiko_19 = "images/spr/spr_sugihiko_19.jpg"
# spr_sugihiko_20.jpg  礼拜堂十字架前跪地
image spr_sugihiko_20 = "images/spr/spr_sugihiko_20.jpg"
# spr_mitsue_01.jpg  白裙捧书
image spr_mitsue_01 = "images/spr/spr_mitsue_01.jpg"
# spr_mitsue_02.jpg  礼拜堂管风琴弹奏
image spr_mitsue_02 = "images/spr/spr_mitsue_02.jpg"
# spr_mitsue_03.jpg  中庭长椅咳嗽
image spr_mitsue_03 = "images/spr/spr_mitsue_03.jpg"
# spr_mitsue_04.jpg  楼梯平台抱肩
image spr_mitsue_04 = "images/spr/spr_mitsue_04.jpg"
# spr_mitsue_05.jpg  窗边苍白侧脸
image spr_mitsue_05 = "images/spr/spr_mitsue_05.jpg"
# spr_mitsue_06.jpg  地牢断头台前
image spr_mitsue_06 = "images/spr/spr_mitsue_06.jpg"
# spr_mitsue_07.jpg  雪中白裙独行
image spr_mitsue_07 = "images/spr/spr_mitsue_07.jpg"
# spr_mitsue_08.jpg  镜前凝视
image spr_mitsue_08 = "images/spr/spr_mitsue_08.jpg"
# spr_mitsue_09.jpg  餐桌旁低头
image spr_mitsue_09 = "images/spr/spr_mitsue_09.jpg"
# spr_mitsue_10.jpg  肖像画前回望
image spr_mitsue_10 = "images/spr/spr_mitsue_10.jpg"
# spr_mitsue_11.jpg  小阳春天气中庭读书
image spr_mitsue_11 = "images/spr/spr_mitsue_11.jpg"
# spr_mitsue_12.jpg  被香月招呼惊讶抬头又低下
image spr_mitsue_12 = "images/spr/spr_mitsue_12.jpg"
# spr_mitsue_13.jpg  咳嗽弓身
image spr_mitsue_13 = "images/spr/spr_mitsue_13.jpg"
# spr_mitsue_14.jpg  捧读外文书
image spr_mitsue_14 = "images/spr/spr_mitsue_14.jpg"
# spr_mitsue_15.jpg  与父亲菅彦隔着门
image spr_mitsue_15 = "images/spr/spr_mitsue_15.jpg"
# spr_mitsue_16.jpg  礼拜堂祈祷
image spr_mitsue_16 = "images/spr/spr_mitsue_16.jpg"
# spr_mitsue_17.jpg  断头台旁垂手而立
image spr_mitsue_17 = "images/spr/spr_mitsue_17.jpg"
# spr_mitsue_18.jpg  雪地白裙回望
image spr_mitsue_18 = "images/spr/spr_mitsue_18.jpg"
# spr_mitsue_19.jpg  与麦卡托会面
image spr_mitsue_19 = "images/spr/spr_mitsue_19.jpg"
# spr_mitsue_20.jpg  窗边望月
image spr_mitsue_20 = "images/spr/spr_mitsue_20.jpg"
# spr_shizuma_01.jpg  浴室扶墙
image spr_shizuma_01 = "images/spr/spr_shizuma_01.jpg"
# spr_shizuma_02.jpg  门口瞪视侦探
image spr_shizuma_02 = "images/spr/spr_shizuma_02.jpg"
# spr_shizuma_03.jpg  楼梯扶手旁冷笑
image spr_shizuma_03 = "images/spr/spr_shizuma_03.jpg"
# spr_shizuma_04.jpg  房间内踱步
image spr_shizuma_04 = "images/spr/spr_shizuma_04.jpg"
# spr_shizuma_05.jpg  窗边吸烟
image spr_shizuma_05 = "images/spr/spr_shizuma_05.jpg"
# spr_shizuma_06.jpg  与夕颜争执
image spr_shizuma_06 = "images/spr/spr_shizuma_06.jpg"
# spr_shizuma_07.jpg  雨中撑伞
image spr_shizuma_07 = "images/spr/spr_shizuma_07.jpg"
# spr_shizuma_08.jpg  镜前系外套
image spr_shizuma_08 = "images/spr/spr_shizuma_08.jpg"
# spr_shizuma_09.jpg  餐桌嘲讽
image spr_shizuma_09 = "images/spr/spr_shizuma_09.jpg"
# spr_shizuma_10.jpg  暗处窥视
image spr_shizuma_10 = "images/spr/spr_shizuma_10.jpg"
# spr_shizuma_11.jpg  卸下旅行包
image spr_shizuma_11 = "images/spr/spr_shizuma_11.jpg"
# spr_shizuma_12.jpg  裹紧厚外套
image spr_shizuma_12 = "images/spr/spr_shizuma_12.jpg"
# spr_shizuma_13.jpg  被畝傍责备后闷闷耸肩
image spr_shizuma_13 = "images/spr/spr_shizuma_13.jpg"
# spr_shizuma_14.jpg  质问香月
image spr_shizuma_14 = "images/spr/spr_shizuma_14.jpg"
# spr_shizuma_15.jpg  走廊撞见山部
image spr_shizuma_15 = "images/spr/spr_shizuma_15.jpg"
# spr_shizuma_16.jpg  被夕颜一句话噎住
image spr_shizuma_16 = "images/spr/spr_shizuma_16.jpg"
# spr_shizuma_17.jpg  雪地独行
image spr_shizuma_17 = "images/spr/spr_shizuma_17.jpg"
# spr_shizuma_18.jpg  房间内摔门
image spr_shizuma_18 = "images/spr/spr_shizuma_18.jpg"
# spr_shizuma_19.jpg  楼梯上回头瞪视
image spr_shizuma_19 = "images/spr/spr_shizuma_19.jpg"
# spr_shizuma_20.jpg  浴室水汽中回身
image spr_shizuma_20 = "images/spr/spr_shizuma_20.jpg"
# spr_horii_01.jpg  走廊抱臂
image spr_horii_01 = "images/spr/spr_horii_01.jpg"
# spr_horii_02.jpg  翻开笔记本汇报
image spr_horii_02 = "images/spr/spr_horii_02.jpg"
# spr_horii_03.jpg  与木更津对峙
image spr_horii_03 = "images/spr/spr_horii_03.jpg"
# spr_horii_04.jpg  现场拍照取证
image spr_horii_04 = "images/spr/spr_horii_04.jpg"
# spr_horii_05.jpg  楼梯间询问
image spr_horii_05 = "images/spr/spr_horii_05.jpg"
# spr_horii_06.jpg  雨中撑伞执勤
image spr_horii_06 = "images/spr/spr_horii_06.jpg"
# spr_horii_07.jpg  扶额懊恼
image spr_horii_07 = "images/spr/spr_horii_07.jpg"
# spr_horii_08.jpg  紧握双拳听闻椎月遭遇
image spr_horii_08 = "images/spr/spr_horii_08.jpg"
# spr_horii_09.jpg  向辻村直谏
image spr_horii_09 = "images/spr/spr_horii_09.jpg"
# spr_horii_10.jpg  走廊疾步
image spr_horii_10 = "images/spr/spr_horii_10.jpg"
# spr_horii_11.jpg  检查嵌墙保险柜
image spr_horii_11 = "images/spr/spr_horii_11.jpg"
# spr_horii_12.jpg  记录证词
image spr_horii_12 = "images/spr/spr_horii_12.jpg"
# spr_horii_13.jpg  雪地搜查
image spr_horii_13 = "images/spr/spr_horii_13.jpg"
# spr_horii_14.jpg  与香月交谈
image spr_horii_14 = "images/spr/spr_horii_14.jpg"
# spr_horii_15.jpg  会议室整理资料
image spr_horii_15 = "images/spr/spr_horii_15.jpg"
# spr_horii_16.jpg  地牢铁门前
image spr_horii_16 = "images/spr/spr_horii_16.jpg"
# spr_horii_17.jpg  望向湖面小船
image spr_horii_17 = "images/spr/spr_horii_17.jpg"
# spr_horii_18.jpg  整理灰色西装领带
image spr_horii_18 = "images/spr/spr_horii_18.jpg"
# spr_horii_19.jpg  深夜值班
image spr_horii_19 = "images/spr/spr_horii_19.jpg"
# spr_horii_20.jpg  肖像画前沉思
image spr_horii_20 = "images/spr/spr_horii_20.jpg"
# spr_yamabe_01.jpg  后门搓帽
image spr_yamabe_01 = "images/spr/spr_yamabe_01.jpg"
# spr_yamabe_02.jpg  抡木槌修理扶手
image spr_yamabe_02 = "images/spr/spr_yamabe_02.jpg"
# spr_yamabe_03.jpg  查看楼梯裂缝
image spr_yamabe_03 = "images/spr/spr_yamabe_03.jpg"
# spr_yamabe_04.jpg  被撞见时局促
image spr_yamabe_04 = "images/spr/spr_yamabe_04.jpg"
# spr_yamabe_05.jpg  走廊擦汗
image spr_yamabe_05 = "images/spr/spr_yamabe_05.jpg"
# spr_yamabe_06.jpg  与静马相遇
image spr_yamabe_06 = "images/spr/spr_yamabe_06.jpg"
# spr_yamabe_07.jpg  庭院劳作
image spr_yamabe_07 = "images/spr/spr_yamabe_07.jpg"
# spr_yamabe_08.jpg  手持工具箱
image spr_yamabe_08 = "images/spr/spr_yamabe_08.jpg"
# spr_yamabe_09.jpg  面对询问支吾其词
image spr_yamabe_09 = "images/spr/spr_yamabe_09.jpg"
# spr_yamabe_10.jpg  雪地走向后门
image spr_yamabe_10 = "images/spr/spr_yamabe_10.jpg"
# spr_yamabe_11.jpg  眺望苍鸦城
image spr_yamabe_11 = "images/spr/spr_yamabe_11.jpg"
# spr_yamabe_12.jpg  与双胞胎擦肩
image spr_yamabe_12 = "images/spr/spr_yamabe_12.jpg"
# spr_yamabe_13.jpg  修理门窗
image spr_yamabe_13 = "images/spr/spr_yamabe_13.jpg"
# spr_yamabe_14.jpg  喝茶歇息
image spr_yamabe_14 = "images/spr/spr_yamabe_14.jpg"
# spr_yamabe_15.jpg  向侦探点头致意
image spr_yamabe_15 = "images/spr/spr_yamabe_15.jpg"
# spr_yamabe_16.jpg  雨中戴斗笠
image spr_yamabe_16 = "images/spr/spr_yamabe_16.jpg"
# spr_yamabe_17.jpg  搬动木材
image spr_yamabe_17 = "images/spr/spr_yamabe_17.jpg"
# spr_yamabe_18.jpg  肖像画前路过
image spr_yamabe_18 = "images/spr/spr_yamabe_18.jpg"
# spr_yamabe_19.jpg  与日纱交谈
image spr_yamabe_19 = "images/spr/spr_yamabe_19.jpg"
# spr_yamabe_20.jpg  收工回望
image spr_yamabe_20 = "images/spr/spr_yamabe_20.jpg"
# spr_kisarazu_01.jpg  扶手椅基准
image spr_kisarazu_01 = "images/spr/spr_kisarazu_01.jpg"
# spr_kisarazu_02.jpg  玄关挑帽檐
image spr_kisarazu_02 = "images/spr/spr_kisarazu_02.jpg"
# spr_kisarazu_03.jpg  地狱之门举灯
image spr_kisarazu_03 = "images/spr/spr_kisarazu_03.jpg"
# spr_kisarazu_04.jpg  中庭枯树回眸
image spr_kisarazu_04 = "images/spr/spr_kisarazu_04.jpg"
# spr_kisarazu_05.jpg  会客室挑绷子
image spr_kisarazu_05 = "images/spr/spr_kisarazu_05.jpg"
# spr_kisarazu_06.jpg  礼拜堂十字架
image spr_kisarazu_06 = "images/spr/spr_kisarazu_06.jpg"
# spr_kisarazu_07.jpg  甲胄前蹲身查验
image spr_kisarazu_07 = "images/spr/spr_kisarazu_07.jpg"
# spr_kisarazu_08.jpg  书架前抽书
image spr_kisarazu_08 = "images/spr/spr_kisarazu_08.jpg"
# spr_kisarazu_09.jpg  雨夜窗边沉思
image spr_kisarazu_09 = "images/spr/spr_kisarazu_09.jpg"
# spr_kisarazu_10.jpg  摘镜揭穿真相
image spr_kisarazu_10 = "images/spr/spr_kisarazu_10.jpg"
# spr_kisarazu_11.jpg  雪原回望
image spr_kisarazu_11 = "images/spr/spr_kisarazu_11.jpg"
# spr_kisarazu_12.jpg  阅读委托信
image spr_kisarazu_12 = "images/spr/spr_kisarazu_12.jpg"
# spr_kisarazu_13.jpg  车厢抵达苍鸦城
image spr_kisarazu_13 = "images/spr/spr_kisarazu_13.jpg"
# spr_kisarazu_14.jpg  沙龙壁炉前对谈
image spr_kisarazu_14 = "images/spr/spr_kisarazu_14.jpg"
# spr_kisarazu_15.jpg  地下石廊探路
image spr_kisarazu_15 = "images/spr/spr_kisarazu_15.jpg"
# spr_kisarazu_16.jpg  湖畔夜雾独行
image spr_kisarazu_16 = "images/spr/spr_kisarazu_16.jpg"
# spr_kisarazu_17.jpg  礼拜堂宣讲推理
image spr_kisarazu_17 = "images/spr/spr_kisarazu_17.jpg"
# spr_kisarazu_18.jpg  中庭喷水池沉吟
image spr_kisarazu_18 = "images/spr/spr_kisarazu_18.jpg"
# spr_kisarazu_19.jpg  雪地查看痕迹
image spr_kisarazu_19 = "images/spr/spr_kisarazu_19.jpg"
# spr_kisarazu_20.jpg  闭目养神低落
image spr_kisarazu_20 = "images/spr/spr_kisarazu_20.jpg"
# spr_kawaramachi_01.jpg  书房写信
image spr_kawaramachi_01 = "images/spr/spr_kawaramachi_01.jpg"
# spr_kawaramachi_02.jpg  车站月台宣传海报前
image spr_kawaramachi_02 = "images/spr/spr_kawaramachi_02.jpg"
# spr_kawaramachi_03.jpg  手持宣传单
image spr_kawaramachi_03 = "images/spr/spr_kawaramachi_03.jpg"
# spr_kawaramachi_04.jpg  电视广告拍摄现场
image spr_kawaramachi_04 = "images/spr/spr_kawaramachi_04.jpg"
# spr_kawaramachi_05.jpg  报纸广告栏
image spr_kawaramachi_05 = "images/spr/spr_kawaramachi_05.jpg"
# spr_kawaramachi_06.jpg  事务所接待委托人
image spr_kawaramachi_06 = "images/spr/spr_kawaramachi_06.jpg"
# spr_kawaramachi_07.jpg  街头派发名片
image spr_kawaramachi_07 = "images/spr/spr_kawaramachi_07.jpg"
# spr_kawaramachi_08.jpg  年轻时的美男子照
image spr_kawaramachi_08 = "images/spr/spr_kawaramachi_08.jpg"
# spr_kawaramachi_09.jpg  与委托人握手
image spr_kawaramachi_09 = "images/spr/spr_kawaramachi_09.jpg"
# spr_kawaramachi_10.jpg  窗边读报
image spr_kawaramachi_10 = "images/spr/spr_kawaramachi_10.jpg"
# spr_kawaramachi_11.jpg  雪中撑伞行路
image spr_kawaramachi_11 = "images/spr/spr_kawaramachi_11.jpg"
# spr_kawaramachi_12.jpg  翻阅案件剪报
image spr_kawaramachi_12 = "images/spr/spr_kawaramachi_12.jpg"
# spr_kawaramachi_13.jpg  电话接听委托
image spr_kawaramachi_13 = "images/spr/spr_kawaramachi_13.jpg"
# spr_kawaramachi_14.jpg  与同行寒暄
image spr_kawaramachi_14 = "images/spr/spr_kawaramachi_14.jpg"
# spr_kawaramachi_15.jpg  咖啡馆独坐
image spr_kawaramachi_15 = "images/spr/spr_kawaramachi_15.jpg"
# spr_kawaramachi_16.jpg  镜前整理领带
image spr_kawaramachi_16 = "images/spr/spr_kawaramachi_16.jpg"
# spr_kawaramachi_17.jpg  望向京都街景
image spr_kawaramachi_17 = "images/spr/spr_kawaramachi_17.jpg"
# spr_kawaramachi_18.jpg  手持放大镜
image spr_kawaramachi_18 = "images/spr/spr_kawaramachi_18.jpg"
# spr_kawaramachi_19.jpg  站台等车
image spr_kawaramachi_19 = "images/spr/spr_kawaramachi_19.jpg"
# spr_kawaramachi_20.jpg  海报特写前回望
image spr_kawaramachi_20 = "images/spr/spr_kawaramachi_20.jpg"
# spr_tsujimura_01.jpg  门厅记事本
image spr_tsujimura_01 = "images/spr/spr_tsujimura_01.jpg"
# spr_tsujimura_02.jpg  现场指挥搜查
image spr_tsujimura_02 = "images/spr/spr_tsujimura_02.jpg"
# spr_tsujimura_03.jpg  与木更津寒暄
image spr_tsujimura_03 = "images/spr/spr_tsujimura_03.jpg"
# spr_tsujimura_04.jpg  举杯饮酒
image spr_tsujimura_04 = "images/spr/spr_tsujimura_04.jpg"
# spr_tsujimura_05.jpg  斥责堀井
image spr_tsujimura_05 = "images/spr/spr_tsujimura_05.jpg"
# spr_tsujimura_06.jpg  雨中穿风衣
image spr_tsujimura_06 = "images/spr/spr_tsujimura_06.jpg"
# spr_tsujimura_07.jpg  翻阅笔录皱眉
image spr_tsujimura_07 = "images/spr/spr_tsujimura_07.jpg"
# spr_tsujimura_08.jpg  地狱之门前勘查
image spr_tsujimura_08 = "images/spr/spr_tsujimura_08.jpg"
# spr_tsujimura_09.jpg  焦躁拍桌
image spr_tsujimura_09 = "images/spr/spr_tsujimura_09.jpg"
# spr_tsujimura_10.jpg  电话联络本部
image spr_tsujimura_10 = "images/spr/spr_tsujimura_10.jpg"
# spr_tsujimura_11.jpg  楼梯上喘息
image spr_tsujimura_11 = "images/spr/spr_tsujimura_11.jpg"
# spr_tsujimura_12.jpg  会议室听取汇报
image spr_tsujimura_12 = "images/spr/spr_tsujimura_12.jpg"
# spr_tsujimura_13.jpg  与香月交谈
image spr_tsujimura_13 = "images/spr/spr_tsujimura_13.jpg"
# spr_tsujimura_14.jpg  雪地踏勘脚印
image spr_tsujimura_14 = "images/spr/spr_tsujimura_14.jpg"
# spr_tsujimura_15.jpg  点燃香烟沉思
image spr_tsujimura_15 = "images/spr/spr_tsujimura_15.jpg"
# spr_tsujimura_16.jpg  面对无头尸震惊
image spr_tsujimura_16 = "images/spr/spr_tsujimura_16.jpg"
# spr_tsujimura_17.jpg  安抚部下
image spr_tsujimura_17 = "images/spr/spr_tsujimura_17.jpg"
# spr_tsujimura_18.jpg  深夜独自留守
image spr_tsujimura_18 = "images/spr/spr_tsujimura_18.jpg"
# spr_tsujimura_19.jpg  离开苍鸦城回望
image spr_tsujimura_19 = "images/spr/spr_tsujimura_19.jpg"
# spr_tsujimura_20.jpg  肖像画前驻足
image spr_tsujimura_20 = "images/spr/spr_tsujimura_20.jpg"
# spr_kozuki_01.jpg  枯林吸烟
image spr_kozuki_01 = "images/spr/spr_kozuki_01.jpg"
# spr_kozuki_02.jpg  雪地仰望苍鸦城
image spr_kozuki_02 = "images/spr/spr_kozuki_02.jpg"
# spr_kozuki_03.jpg  深夜书房伏案
image spr_kozuki_03 = "images/spr/spr_kozuki_03.jpg"
# spr_kozuki_04.jpg  门口惊骇
image spr_kozuki_04 = "images/spr/spr_kozuki_04.jpg"
# spr_kozuki_05.jpg  凉亭读书
image spr_kozuki_05 = "images/spr/spr_kozuki_05.jpg"
# spr_kozuki_06.jpg  持信震惊
image spr_kozuki_06 = "images/spr/spr_kozuki_06.jpg"
# spr_kozuki_07.jpg  清晨疲惫
image spr_kozuki_07 = "images/spr/spr_kozuki_07.jpg"
# spr_kozuki_08.jpg  镜前自我怀疑
image spr_kozuki_08 = "images/spr/spr_kozuki_08.jpg"
# spr_kozuki_09.jpg  图书室梯子取书
image spr_kozuki_09 = "images/spr/spr_kozuki_09.jpg"
# spr_kozuki_10.jpg  湖畔夜雾独行
image spr_kozuki_10 = "images/spr/spr_kozuki_10.jpg"
# spr_kozuki_11.jpg  车厢中与木更津同行
image spr_kozuki_11 = "images/spr/spr_kozuki_11.jpg"
# spr_kozuki_12.jpg  会客室旁听询问
image spr_kozuki_12 = "images/spr/spr_kozuki_12.jpg"
# spr_kozuki_13.jpg  楼梯平台与夕颜牵手
image spr_kozuki_13 = "images/spr/spr_kozuki_13.jpg"
# spr_kozuki_14.jpg  为雾绘披上长袍
image spr_kozuki_14 = "images/spr/spr_kozuki_14.jpg"
# spr_kozuki_15.jpg  礼拜堂听管风琴
image spr_kozuki_15 = "images/spr/spr_kozuki_15.jpg"
# spr_kozuki_16.jpg  地下监狱深入探查
image spr_kozuki_16 = "images/spr/spr_kozuki_16.jpg"
# spr_kozuki_17.jpg  置棺室最终对质
image spr_kozuki_17 = "images/spr/spr_kozuki_17.jpg"
# spr_kozuki_18.jpg  咖啡馆向夕颜求婚
image spr_kozuki_18 = "images/spr/spr_kozuki_18.jpg"
# spr_kozuki_19.jpg  阅读母亲遗留护身符
image spr_kozuki_19 = "images/spr/spr_kozuki_19.jpg"
# spr_kozuki_20.jpg  独自记录手记
image spr_kozuki_20 = "images/spr/spr_kozuki_20.jpg"
# spr_makkato_01.jpg  玄关扶帽檐
image spr_makkato_01 = "images/spr/spr_makkato_01.jpg"
# spr_makkato_02.jpg  门厅台阶俯视
image spr_makkato_02 = "images/spr/spr_makkato_02.jpg"
# spr_makkato_03.jpg  沙龙壁炉讥诮
image spr_makkato_03 = "images/spr/spr_makkato_03.jpg"
# spr_makkato_04.jpg  中庭喷水池
image spr_makkato_04 = "images/spr/spr_makkato_04.jpg"
# spr_makkato_05.jpg  书室执书讥诮
image spr_makkato_05 = "images/spr/spr_makkato_05.jpg"
# spr_makkato_06.jpg  雪地查脚印
image spr_makkato_06 = "images/spr/spr_makkato_06.jpg"
# spr_makkato_07.jpg  地下石廊举火把
image spr_makkato_07 = "images/spr/spr_makkato_07.jpg"
# spr_makkato_08.jpg  礼拜堂长椅
image spr_makkato_08 = "images/spr/spr_makkato_08.jpg"
# spr_makkato_09.jpg  镜厅触碰镜面
image spr_makkato_09 = "images/spr/spr_makkato_09.jpg"
# spr_makkato_10.jpg  塔顶血月俯瞰
image spr_makkato_10 = "images/spr/spr_makkato_10.jpg"
# spr_makkato_11.jpg  中指顶旋转礼帽
image spr_makkato_11 = "images/spr/spr_makkato_11.jpg"
# spr_makkato_12.jpg  华丽甩黑斗篷侧身回首
image spr_makkato_12 = "images/spr/spr_makkato_12.jpg"
# spr_makkato_13.jpg  拇指自指宣称日本第一
image spr_makkato_13 = "images/spr/spr_makkato_13.jpg"
# spr_makkato_14.jpg  与香月冷场对峙
image spr_makkato_14 = "images/spr/spr_makkato_14.jpg"
# spr_makkato_15.jpg  初次接触雾绘
image spr_makkato_15 = "images/spr/spr_makkato_15.jpg"
# spr_makkato_16.jpg  与辻村警部交锋
image spr_makkato_16 = "images/spr/spr_makkato_16.jpg"
# spr_makkato_17.jpg  湖畔望向小船
image spr_makkato_17 = "images/spr/spr_makkato_17.jpg"
# spr_makkato_18.jpg  失态拐杖掉地脸色苍白
image spr_makkato_18 = "images/spr/spr_makkato_18.jpg"
# spr_makkato_19.jpg  房间内独坐沉思
image spr_makkato_19 = "images/spr/spr_makkato_19.jpg"
# spr_makkato_20.jpg  礼拜堂十字架前惊愕
image spr_makkato_20 = "images/spr/spr_makkato_20.jpg"

## 🔁 2026-10-29：`images/spr/outline/spr_marie_01_outline.png` 盘上在位、全库零引用。
##   补指名声明认领（同 `cg_yugao_03_hall_cold_stare`：挂起资产，非废弃）。
image spr_marie_01_outline = "images/spr/outline/spr_marie_01_outline.png"  # 挂起（未接线）
