# 金手指与中文菜单说明

本改动把 `Trainer(RETROBYTE).xex`（title `415607F1`，XYZEngine trainer）的四个开关做成了
`transformers-nx` 自带菜单里的「金手指」子菜单，并把修改移植到本项目的 TU1 重编译代码。
没有随项目分发游戏本体、TU1、DLC，也没有单独分发原始 Trainer。

## 使用

1. 进入游戏后同时按住 **A + B + X + Y + L + R** 打开菜单（PC 为 **F8**）。
2. 按 **L / R** 切到 **「金手指」** 标签。
3. 上下选择功能，左 / 右切换「开 / 关」。修改立即生效；`+` 关闭菜单。
4. 开关保存在玩家配置里（Switch 为 `transformers.toml`）。也可以在配置里直接写：

   ```toml
   transformers_cheat_demi_god = false
   transformers_cheat_instant_kill = false
   transformers_cheat_infinite_ammo = false
   transformers_cheat_infinite_nitro = false
   ```

四项默认值均与 Trainer 的 `/infomod/Transformers The Game/Trainer(RETROBYTE)/Config.json`
一样为 `false`。需要仍然安装游戏本体、必需的 TU1 和（如要使用）自己的 DLC；NRO 不包含它们。

## Trainer 提取结果

用 XEX2 解包后，Trainer 的 `/infomod` JSON 有四项：
`Demi God Mode`、`Instant Kill`、`No Reload + Inf Ammo`、`Inf Nitro`，其 `tuver` 只有 `0`。
PowerPC 的 `DllMain` 初始化函数注册这四项；真正的修改在游戏地址上的指令钩子/改写：

| 金手指 | TU0 修改点（原指令） | TU1 对应点（本移植） | 适配后的行为 |
| --- | --- | --- | --- |
| Demi God Mode / 半神模式 | `0x8213196C`，`lfs f1,0x70(r1)` | `0x82131984` | 当目标标志 `r10 == 1`、伤害将载入 `f1` 时，把传入伤害改成 `0.0`（TU0 stub 使用的浮点常量 `0x910234E0`）。 |
| Instant Kill / 一击必杀 | 同上一个伤害钩子 | `0x82131984` | 当 `r10 != 1` 时把伤害改成 `900000.0`（TU0 stub 使用的 `0x910234E4`）。只放大对非玩家目标的伤害。 |
| No Reload + Inf Ammo / 无需装弹 + 无限弹药 | `0x820DC440`，`lwz r11,0x1b8(r11)` | `0x820DC458` | 在弹药扣减运算中，开火单发（`r4 == 1`）且开关开启时把本次扣减后的弹药数改为 `5`，与原 stub 的写入相同。 |
| Inf Nitro / 无限氮气 | `0x82102624`，`fadds f0,f13,f0` | `0x8210263C` | 开启时把氮气积累中的加数替换为 `f17`，即原 Trainer 改写后的指令 `fadds f0,f13,f17`。 |

TU0 和 TU1 的这三个函数在各自官方版本中均为相同形状的代码，TU1 的对应地址统一比 TU0
晚 `0x18` 字节；编码签名、邻近指令和所用数据字段已在 TU1 image 中逐项核对（提取脚本为
`tools/transformers_cheats.py`）。Demi God 和 Instant Kill 的 `r10` 是同一函数从
`[this+1580]` 的 bit17 算出的标志，TU1 中仍保留在 `r10`，所以两项可以共用一次加载。

原 Trainer 的指令改写只适用于 TU0 映像，不能把 TU0 地址或它的 x86/PPC stub 直接放进 TU1 移植。
本项目也不在 Switch 上执行 x86/PowerPC 机器码，而是把相同效果写成主机端的运行时 C++ 钩子，
放到重编译代码已经解析出的对应函数位置，因而没有硬编码可执行内存写入。TU1 的编译器改变了
弹药函数的寄存器分配：TU0 的 `r22` 额外哨兵已不再适合作为稳定条件，本实现将作用范围限定为
原逻辑明确的单发扣弹 `r4 == 1`；氮气的 `f17` 加数保持原改写的语义。

`tools/post_codegen.py` 在最后一步运行 `tools/transformers_cheats.py`。该脚本只修改三处
重编译函数，并把开关交给 `app/src/transformers_cheats.cpp` 里的四个 CVar；重新生成代码时修改
会自动重新应用，也可用 `python tools/transformers_cheats.py --restore` 撤销（或者正常重新
codegen，生成器会覆盖 `app/generated`）。

## 中文字体

候选字体为 `LightTouch_nx` 的五个 GameHan 字库。它们都有相同的 4533 个字形（cmap 4532 个码点），
覆盖简体中文和拉丁字符，但不覆盖完整繁体字集。`resources/GameHanFont-16px-hei.ttf` 被选中：
它的 16 px 黑体笔画均匀、字面饱满，在菜单 18/22 px 字号下比 12/14 px 小字面版本和 24×15 装饰字形
更清楚，同时比普通 16 px 版本保持更紧凑的横向占宽。字体以静态字节数组编入 NRO，不依赖
SD 卡外置文件或主机共享字库即可显示简体中文。

菜单的字体选项新增 **GameHan Hei**，并设为默认。选择其它字体时 GameHan 仍作为 CJK 回退合入；
繁体中文和个别标点（例如 en dash）由主机共享字库或内置 Roboto 回退补齐。中文翻译表新增
「金手指」标签、四项名称、帮助说明以及简体/繁体两种文本；英文保留原文，其余语言暂回退英文。

## 构建与验证

- `app/resources/GameHanFont-16px-hei.ttf` 是构建时嵌入到 NRO 的中文界面字体；`app/CMakeLists.txt`
  将它转换为 `kMenuFontGameHan` 字节数组，不依赖 SD 卡上的外置字体。
- 三个修改点由 `tools/transformers_cheats.py` 注入 `app/generated` 中对应的 TU1 重编译函数。
  `tools/post_codegen.py` 在分析前调用 `--restore` 撤销旧标记，在所有分析/修补完成后重新注入，
  所以重新 codegen 不会丢失或污染钩子。也可以手动运行
  `python tools/transformers_cheats.py --gen app/generated`，`--restore` 可撤销修改。
- 构建仍需玩家自己的游戏数据（不随源码分发）；`app/generated` 是 codegen 生成物，不在仓库中。
  本补丁没有随仓库提交生成的 C++、NRO、着色器缓存或任何游戏文件。
- 已在本地完整构建并在 Switch 实机确认能够启动、进入游戏显示画面。菜单字体、四项金手指在实际
  游玩中的效果仍需覆盖更多场景验证；未验证的平台不应视为已测试。
