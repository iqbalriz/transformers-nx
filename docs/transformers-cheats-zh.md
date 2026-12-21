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
| Demi God Mode / 半神模式 | `0x8213196C`，`lfs f1,0x70(r1)` | `0x82131984` | 开启且目标标志为 `1` 时，把传入伤害改成 `0.0`（常量 `0x910234E0`）。 |
| Instant Kill / 一击必杀 | 同上一个伤害钩子 | `0x82131984` | 开启且目标标志不为 `1` 时把伤害改成 `900000.0`（常量 `0x910234E4`）。 |
| No Reload + Inf Ammo / 无需装弹 + 无限弹药 | `0x820DC440`，`lwz r11,0x1b8(r11)` | `0x820DC458` | 在弹药扣减结果为正、开火单发（`r4 == 1`）且开关开启时，把本次剩余弹药数改为 `5`。 |
| Inf Nitro / 无限氮气 | `0x82102624`，`fadds f0,f13,f0` | `0x8210263C` | 开启时直接把新的氮气累计值设为 `0.0`；`[r31+212]` 是已使用的加速时间，保持它为零就能让氮气槽一直满。 |

TU0 和 TU1 的这三个函数在各自官方版本中均为相同形状的代码，TU1 的对应指令地址统一比 TU0
晚 `0x18` 字节；编码签名、邻近指令和所用数据字段已在 TU1 image 中逐项核对（提取脚本为
`tools/transformers_cheats.py`）。但寄存器状态不能照搬：

- 伤害标志在 TU0 中由 `[目标对象+1580]` 的 bit17 算入 `r10`。TU1 从算出该位到钩子之间还有多次
  guest 调用，`r10` 是 caller-saved，钩子处已不能读取它。本移植在钩子处直接重新读取
  `[r31+1580] >> 17 & 1`，因此 Instant Kill 不会再因陈旧/被覆盖的 `r10` 误判玩家。
- TU0 的弹药 stub 只有在原始扣弹结果为正时才继续特殊处理，还检查 `r22 == 0x821f3c28`。
  TU1 的这个函数从不写入 `r22`，该哨兵是 TU0 调用者的寄存器分配产物，不能直接搬到 TU1。
  本移植保留编译后的原始正结果分支，只在该分支、`r4 == 1` 且开关开启时恢复为 `5`。
- TU1 的氮气值 `[r31+212]` 是**已使用的加速时间**，不是剩余量。正常路径从 `0x8275403C`
  读取游戏每帧写入的 frame time，并累加到该字段；代码将累计值与 `5.0`（`0x82024D64`）比较，
  到 `5.0` 秒就结束加速并清空槽。`0x8275403C` 不是固定常量，给累计值再加 `10.0` 会立刻清空，
  这就是前一版“无限氮气”耗尽槽的原因。TU0 原 Trainer 借用的 `f17` 在 TU1 函数中也未初始化，
  不能作为增量。本移植在开启时令新的累计值为 `0.0`，把已用时间保持为零，槽因此一直满；
  该方案已由上游作者在 Switch 实机确认。

原 Trainer 的指令改写只适用于 TU0 映像，不能把 TU0 地址或它的 stub 直接放进 TU1 移植。本项目
不往 Switch 写可执行机器码，而是把效果写成主机端运行时 C++。`tools/post_codegen.py` 在最后一步
运行 `tools/transformers_cheats.py`；开关交给 `app/src/transformers_cheats.cpp` 里的四个 CVar。
脚本按 `DEFINE_REX_FUNC` 函数名在全部 `app/generated/renut_recomp*.cpp` 中查找，因为不同机器
codegen 的分片文件名（例如 `.26/.67/.73` 与本机的 `.15/.19/.31`）并不固定。重新生成代码时
修改会自动重新应用，也可用 `python tools/transformers_cheats.py --restore` 撤销。

## 中文字体

字体的原始仓库是 [kiler398/GameHanFont](https://github.com/kiler398/GameHanFont)，作者 kx（© 2026），
采用 SIL Open Font License 1.1；许可证全文随字体保存在
`app/resources/GameHanFont-16px-hei.LICENSE.txt`，README 也注明了来源和授权。上游可选字库中
选用 `app/resources/GameHanFont-16px-hei.ttf`（字形共 4533 个，cmap 4532 个码点；覆盖简体中文
和拉丁字符，但不覆盖完整繁体字集）：
它的 16 px 黑体笔画均匀、字面饱满，在菜单 18/22 px 字号下比 12/14 px 小字面版本和 24×15 装饰字形
更清楚，同时比普通 16 px 版本保持更紧凑的横向占宽。字体以静态字节数组编入 NRO，不依赖
SD 卡外置文件或主机共享字库即可显示简体中文。

`menu_font` 的默认值仍是 **System**，可选字体也不变。仅当界面语言为简体/繁体中文时：
`System` 使用内置 GameHan 作为主字体；显式选择 Roboto、Karla、Cousine 或 Pixel 时保留所选主字体，
只把 GameHan 合入作中文回退。其它语言不加载 GameHan，继续使用原项目的主字体和共享字库回退；
旧测试版配置里的 `menu_font = "GameHan"` 在中文界面下仍可识别。繁体中文缺字、个别标点（例如
en dash）由主机共享字库或内置 Roboto 回退补齐。中文翻译表新增「金手指」标签、四项名称、帮助
说明以及简体/繁体两种文本；英文保留原文，其余语言暂回退英文。

菜单的 `language` 在下次启动时生效。本作标题 XDBF 没有中文条目，原 `UiLanguage()` 会通过
`GetExistingLanguage()` 把中文设置回退为英文。本改动对明确请求的简体中文和繁体中文保留中文菜单
行（包括把 `language` 留为 `System` 且主机语言为中文的情况）；其它语言仍跟随游戏实际能显示的
语言。选择简体中文并重启后，设置页、操作页和「金手指」页均使用简体中文；游戏内语音、字幕和
成就文本不在此菜单翻译范围内。

## 构建与验证

- `app/resources/GameHanFont-16px-hei.ttf` 是构建时嵌入到 NRO 的中文界面字体；`app/CMakeLists.txt`
  将它转换为 `kMenuFontGameHan` 字节数组，不依赖 SD 卡上的外置字体。
- 三个修改点由 `tools/transformers_cheats.py` 按函数名注入 `app/generated` 中对应的 TU1 重编译函数。
  `tools/post_codegen.py` 在分析前调用 `--restore` 撤销旧标记，在所有分析/修补完成后重新注入，
  所以重新 codegen 不会丢失或污染钩子。也可以手动运行
  `python tools/transformers_cheats.py --gen app/generated`，`--restore` 可撤销修改。
- 构建仍需玩家自己的游戏数据（不随源码分发）；`app/generated` 是 codegen 生成物，不在仓库中。
  本补丁没有随仓库提交生成的 C++、NRO、着色器缓存或任何游戏文件。
- 首个完整构建曾在 Switch 上确认能启动并显示游戏画面，但实机反馈开启金手指会崩溃，且 Instant
  Kill 偶尔杀死玩家。该版已标记为预发布；修正后的构建仍须逐项做实机游玩验证再视为完成。
