# 东篱南山居（Flavor Immersed Daily Argo）· Fabric 1.21.11 移植

原作者为 HaoZDAHA。本仓库发布面向 Minecraft 1.21.11、Fabric Loader 0.20.1 和 Java 21 的移植差异及构建工具。原作固定提交为 90e2cf8d5223a79271e89b13831459ec048d4bd2。上游工程的模组元数据标明 All Rights Reserved；脚本从作者处获取原件并在本机组装。[原作源码](https://github.com/HaoZDAHA/Flavor-Immersed-Daily-Argo/tree/90e2cf8d5223a79271e89b13831459ec048d4bd2) · [原作发行页](https://www.curseforge.com/minecraft/mc-mods/flavor-immersed-daily-argo)

## 在本机生成 JAR

下载本仓库全部文件。在 Windows 环境准备 Python 3.11 或更新版、JDK 21 和 curl，在仓库根目录运行：

```powershell
python -X utf8 ".\构建Fabric版.py" --jdk "C:\工具\jdk-21"
```

脚本按「构建工具/依赖锁.json」获取固定版本并验证 SHA-256，重建 3,816 个源码和资源文件，编译并运行三组上游测试，随后将生产类名转换为 Fabric 的运行时映射。成品位于「build/产物」。已缓存全部锁定依赖时可附加 `--offline`。可以通过 `--work` 指定单独的构建目录。

## 已验证范围

514 份生产 Java 与 3 份上游测试已编译，成品包含 636 个生产 class。隔离环境通过公共及客户端注册检查，登记 70 个方块、527 个物品和 11 个菜单。在未安装烟火凡人心的环境中，423 份配方通过原生编解码，其余 108 份依赖配方按条件跳过。加入烟火烹饪模块后，531 份均通过。108 份联动配方逐份验证原料匹配、产物数量与网络往返。[烟火凡人心烹饪模块](https://github.com/hwsyxp/Flavor-Immersed-Daily-Fabric-1.21.11-Port)游戏内画面、存档和联机尚待实机验收。

本项目是第三方移植。原作者保留原作权利。Fabric、Mojang 类库、Patchouli、TaCZ、PF-EMI 等编译依赖按各自项目的条款，从依赖锁记录的来源获取。

东篱南山居随包声明生物目标选择器的字段访问权限，猫和畜禽的 AI 注册可独立于机械动力与农夫乐事的访问声明。

公开依赖与移植差异已在独立目录离线复建，生成 JAR 的 SHA-256 为 `050205dabf48de918673a3d4952db92dbc472f41a6a1f7d1cf737af471810724`。
