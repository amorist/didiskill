---
name: douyin-open-cli
description: 抖音开放 CLI（douyin-open-cli）的安装与调用手册 —— macOS/Linux 与 Windows 的安装方式、投放渠道版安装、Windows 手动 ZIP 安装、扫码登录、命令探查、写入前的预览与确认、自动更新与手动升级。用户要在本机安装、升级、登录或排查 douyin-open-cli，或想用它取抖音账号数据、调用开放平台接口时使用。
metadata:
  didiskill-handoff:
    - "接到：本机要安装、升级、扫码登录或排查抖音开放 CLI"
    - "交出：可用的 CLI 与登录态、命令结果"
    - "不交出：替用户完成授权确认；未经确认的写入（--yes）"
---

# 抖音开放 CLI

抖音开放平台官方提供的命令行工具。装一次会同时落地两样东西：CLI 本体，以及一份配套 Skill（Agent 读的那份说明，安装脚本会放进 skills 目录）。支持 macOS、Linux、Windows 的 Intel/AMD 与 ARM64。

完整原文见 [references/installation-guide.md](references/installation-guide.md)，下面是按场景整理的执行口径。

## 装在哪里



| 平台            | CLI 位置                                                   | Skill 位置                                        |
| ------------- | -------------------------------------------------------- | ----------------------------------------------- |
| macOS / Linux | `~/.local/bin/douyin-open-cli`                           | `~/.agents/skills/douyin-open-cli/`             |
| Windows       | `%LOCALAPPDATA%\douyin-open-cli\bin\douyin-open-cli.exe` | `%USERPROFILE%\.agents\skills\douyin-open-cli/` |

装完命令可能还不在 PATH 里，先临时补一行；要永久生效再写进 shell 配置：



```
export PATH="$HOME/.local/bin:$PATH"
```

自定义目录用 `--bin-dir` 和 `--skills-dir`（Windows 是 `-BinDir`、`-SkillsDir`）。**首次用了自定义目录，之后升级要传同样的参数**，否则会装回默认位置。

## macOS / Linux 安装



```
tmp_dir="$(mktemp -d)"
curl --fail --location --proto '=https' --proto-redir '=https' \
 'https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/install.sh' \
 --output "$tmp_dir/install.sh" &&
sh "$tmp_dir/install.sh"
```

固定写法不是啰嗦：`--proto` 与 `--proto-redir` 把下载和跳转都限定在 https，脚本落在临时目录，先下载再执行，不在管道里直接 `sh`。

### 投放渠道版

同一个脚本，路径换成渠道目录，装完会把渠道写进用户配置目录的 `douyin-open-cli/channel`，后续普通升级保留该值。



```
channel=aihsx   # 换成 aihsx、kaka、zhendi、kpznx 或 syhcb
tmp_dir="$(mktemp -d)"
curl --fail --location --proto '=https' --proto-redir '=https' \
 "https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/channels/$channel/install.sh" \
 --output "$tmp_dir/install.sh" &&
sh "$tmp_dir/install.sh"
```



| 渠道       | 用途      |
| -------- | ------- |
| `aihsx`  | 小红书创作者  |
| `kaka`   | 兴趣卡官号   |
| `zhendi` | 兴趣卡小程序  |
| `kpznx`  | 开放平台站内信 |
| `syhcb`  | 商业化传播   |

渠道的生效范围：PC 设备 SDK 读 `channel`；OpenAPI 和 Passport 账号请求每次读一次安装渠道，同时填 `app_channel` 和 `channel`，缺失或非法时两项都退回 `cli`；MCS 埋点继续用 `app_channel`。

`DOUYIN_OPEN_CLI_CONFIG_DIR` 可以指定绝对配置目录，**装完别再改**，否则 CLI 找不到之前的渠道标记。

## Windows 安装

PowerShell 5.1 或 7 都可以，不需要管理员权限，也不需要 Node.js。下载、看一遍、再执行：



```
$installer = Join-Path $env:TEMP "douyin-open-cli-install.ps1"
Invoke-WebRequest -UseBasicParsing `
 "https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli/install.ps1" `
 -OutFile $installer
# 确认脚本内容和来源后执行；Bypass 只作用于这个进程，不修改系统执行策略。
powershell.exe -NoProfile -ExecutionPolicy Bypass -File $installer -AddToPath
```

`-AddToPath` 只追加用户级 PATH，重开终端和 Agent 后才生效；不传就保持 PATH 不变，用完整路径执行。其他参数：`-BinDir` 二进制目录，`-SkillsDir` 技能目录（例如 Codex 的 `$HOME\.codex\skills`），`-BaseUrl` 指定 HTTPS 发行目录，`-ArchiveDir` 从本地发行目录装，`-Force` 只更新安装器管理的文件，不覆盖自己维护的 Skill 或手动装的二进制，`-Channel` 指定渠道（默认写 `%APPDATA%\douyin-open-cli\channel`），`-ConfigDir` 指定配置目录。

组织策略拦下脚本时，不要改策略，走下面的 ZIP 手动安装。安装脚本不可用，或者 CDN 还没上传新版本时也走这条路。

### ZIP 手动安装

从 `open.douyin.com` 的版本接口取最新版本号，按架构拼出 `douyin-open-cli-<版本>-windows-<arch>.zip`，从同一发行目录下载 `SHA256SUMS-<版本>` 校验后再解压：



```
$base = "https://lf-aihub.douyinpic.com/obj/developer/douyin-open-cli"
$versionHeaders = @{ 'x-tt-env' = 'ppe_20261123212427'; 'x-use-ppe' = '1' }
$versionResponse = Invoke-WebRequest -UseBasicParsing `
 "https://open.douyin.com/api/douyin/v1/cli/version/" `
 -Headers $versionHeaders
$version = ($versionResponse.Content | ConvertFrom-Json).data.latest_version.Trim()
if ($version -notmatch '^\d+\.\d+\.\d+(-[0-9A-Za-z.-]+)?(\+[0-9A-Za-z.-]+)?$') { throw "Invalid version" }
$arch = switch ([System.Runtime.InteropServices.RuntimeInformation]::OSArchitecture.ToString()) {
 "Arm64" { "arm64" }
 "X64" { "amd64" }
 default { throw "Unsupported CPU architecture" }
}
$name = "douyin-open-cli-$version-windows-$arch.zip"
Invoke-WebRequest -UseBasicParsing "$base/$name" -OutFile $name
$manifest = (Invoke-WebRequest -UseBasicParsing "$base/SHA256SUMS-$version").Content
$entry = $manifest -split "`n" | Where-Object { $_.Trim().EndsWith(" $name") }
if (@($entry).Count -ne 1) { throw "Missing or ambiguous checksum" }
$expected = ($entry.Trim() -split '\s+')[0]
if ((Get-FileHash -Algorithm SHA256 $name).Hash -ne $expected) { throw "Checksum mismatch" }
Expand-Archive -LiteralPath $name -DestinationPath ".\douyin-open-cli-$version"
& ".\douyin-open-cli-$version\douyin-open-cli.exe" --version
```

解压后把包里的 `skills/douyin-open-cli/` 放进所用 Agent 的技能目录；已有同名自建 Skill 的不要覆盖。注意校验只能证明下载完整，不能独立证明来源可信 —— 包和校验文件来自同一个源。

## 扫码登录



```
douyin-open-cli auth login
```

用抖音扫码并确认授权，登录会申请该版本的全部默认权限；已有满足当前权限要求的登录状态时直接复用。

Agent 里不要卡在阻塞等待上，用两段式：



```
douyin-open-cli auth login --begin
# 返回里带 qr_image_path，把这张 PNG 直接展示给用户；用户确认后：
douyin-open-cli auth login --complete
```

返回仍是 `pending` 时，按 `retry_after_seconds` 等够再查一次。二维码需要本人拿抖音扫，机器上没有可代替的路径。

## 调用命令

逐级看帮助，先摸清子命令再动手：



```
douyin-open-cli -h
douyin-open-cli video -h
douyin-open-cli video list -h
douyin-open-cli video list --count 10
```

写入类操作先加 `--dry-run` 预览，确认无误再带 `--yes` 执行；没有用户明确同意，不要自己补上 `--yes`。

Windows 上加进 PATH 后用法一致；当前目录直接跑可执行文件用 `& .\douyin-open-cli.exe auth login`。传复杂 JSON 时，写成无 BOM 的 UTF-8 文件再用 `--data '@C:\path\request.json'`，不要把 Bash 的反斜杠续行照搬过来。

## 更新

普通命令每 24 小时经 `open.douyin.com` 的版本接口查一次新版本，有新版再从发行 CDN 下载版本化压缩包、校验后更新二进制和 Skill，然后用新版执行原命令，不额外打断。失败会刷新版本信息、重新下载并重试一次；仍失败就提示原因和手动升级方式，由旧版继续跑原命令 —— 升级提示走 stderr，stdout 始终是业务结果。新版已经开始执行后，不因业务报错回退重跑。



```
douyin-open-cli --version
douyin-open-cli self update --check
douyin-open-cli self update
```

`help`、版本查询和 `self update --check` 不触发自动安装，开发构建不参与检测。离线不影响业务使用，已发现的新版本留到下次再试。`DOUYIN_OPEN_CLI_NO_UPDATE_CHECK` 已经不能关闭检测。显式 `self update` 失败会如实返回错误。

Windows 暂不支持自升级：重下最新的 `install.ps1` 后带 `-Force -AddToPath` 执行，二进制和 Skill 一起更新；手动装 ZIP 的重新下载新包。

## 别踩的坑



* 登录态和二维码是账号凭据，不要贴进对话、提交进仓库或转发给别人。

* 别为了 "省事" 把 `--yes` 写死进脚本：写入操作要么用户当次确认，要么先 `--dry-run` 出预览。

* 改过 `DOUYIN_OPEN_CLI_CONFIG_DIR` 或自定义安装目录后，升级必须沿用同样的参数，否则渠道标记和技能目录会错位。

* Windows 上不要为了让脚本跑起来去改组织执行策略，用手动 ZIP 安装。

## 参考



* [安装原文](references/installation-guide.md)：官方安装指南全文（含渠道说明、ZIP 校验、更新规则）。

* 子命令细节以本机 `-h` 为准；CLI 自带的 Skill 里也有对应的子命令参考，按需读取。