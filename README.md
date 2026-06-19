# rime-numpad-stroke-shuangpin

九键双拼 + 五笔画辅助码 RIME 输入方案

手机九键和电脑小键盘按**物理位置映射**，同一套键位布局无缝切换。

## 键位布局

```
手机键盘          电脑小键盘
  1 2 3            7 8 9
  4 5 6    ===     4 5 6
  7 8 9            1 2 3
```

### 双拼键位

| 键 | 声母 | 韵母 |
|---|------|------|
| 1 | ch | eng uai |
| 2 | b c | a |
| 3 | d f | e en er uang iang |
| 4 | g h | ang i ia |
| 5 | j k l zh | ai ao un |
| 6 | m n | ian an in o uo |
| 7 | p q r s | iong ong uan iu |
| 8 | sh t | u ue ui |
| 9 | w x y z | ua ie ei |

### 笔画辅助码（前两笔）

取自 [rime-stroke](https://github.com/rime/rime-stroke) 五笔画（hspnz）数据。

| 笔画 | 手机键 | 小键盘键 |
|------|-------|---------|
| 横 一 | 1 | 7 |
| 竖 丨 | 2 | 8 |
| 撇 丿 | 3 | 9 |
| 捺/点 丶 | 4 | 4 |
| 折 乛 | 5 | 5 |

## 使用方法

输入流程：`双拼码` + `*`（小键盘乘号） + `笔画码`

| 字 | 双拼码 | 笔画 | 手机输入 | 小键盘输入 |
|----|-------|------|---------|-----------|
| 的 | 33 | 撇横(32) | `33*32` | `99*98` |
| 是 | 84 | 竖折(25) | `84*25` | `24*85` |
| 我 | 96 | 撇横(31) | `96*31` | `36*91` |
| 一 | 94 | 横横(11) | `94*11` | `34*77` |

不输入笔画码也可直接出字（纯双拼模式）。

## 文件说明

| 文件 | 说明 |
|------|------|
| `rime-numpad-stroke-shuangpin.schema.yaml` | RIME 方案配置 |
| `rime-numpad-stroke-shuangpin.dict.yaml` | 词典文件（~3.4 万字，含笔画码） |
| `custom-9key-shuangpin-layout.txt` | 九键双拼布局参考 |
| `convert_to_custom.py` | 第六版 → 本方案双拼码转换脚本 |
| `apply_stroke_aux.py` | 笔画辅助码应用脚本 |
| `stroke_aux_db.json` | 11 万字的笔画码查找表（rime-stroke 数据） |

## 安装

1. 将 `rime-numpad-stroke-shuangpin.schema.yaml` 和 `rime-numpad-stroke-shuangpin.dict.yaml` 放入 RIME 用户目录（`%APPDATA%\Rime` 或 `~/.config/ibus/rime`）
2. 重新部署 RIME

## 数据来源

- 双拼编码：第六版九键双拼 + 自定义布局
- 笔画数据：[rime-stroke](https://github.com/rime/rime-stroke)（五笔画 hspnz 系统，横竖撇捺折）
