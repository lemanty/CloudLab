# CloudLab · 云手机设备观察台

使用 Python 3.13 和 Tkinter 开发的 Windows 桌面应用。首次使用请先按下方「环境和验证」安装依赖，然后双击 run.cmd。先看演示，再选择「本机安卓」并点「读取列表」。本机安卓模式和本机检测测试需要 Android SDK（含 Emulator 和 Platform-Tools）。程序优先读取 ANDROID_HOME，默认路径为 %LOCALAPPDATA%\Android\Sdk。选择华为云不会自动发请求。所有模式都只读取信息，不会购买实例、修改设备、安装应用或操作第三方账号。

## 怎么读代码

```text
app.py   选择来源 → Panel.load 启动读取线程
                       │
devices.py       ┌─────┼─────────┐
               demo   local     cloud → pages → 华为云 ListCloudPhones
                 │      │          │
              convert   │       convert
                 └─────┼──────────┘
                   Device 列表
                       ↓
app.py         Queue → Panel.poll → 表格
```

1. 从 devices.py 的 Device 开始。任何来源都只需要给界面四个字段，名称、状态、区域、标识。
2. 修改 demo() 第一台的状态，把 2 改成 8，保存后重新启动。观察「运行中」变成「已关机」。这只改变样例。
3. 对照 cloud() 和 pages()。前者建立官方 SDK 客户端，后者每页取 100 条，最多 5000 条。convert() 让示例和真实响应采用相同的字段映射。
4. 回到 app.py 的 SOURCES。增加厂商时实现一个无参数的查询函数，返回 Device 列表，再在此注册。耗时查询在后台运行，只有主线程更新表格。

本机的 AVD 是已保存的设备配置，ADB 列出运行中的模拟器连接。记录条数不能当成在线设备数。云端显示的运行中也不代表已经连接到安卓系统。

## 接入已有的华为云 CPH 账号（可选）

使用自己有权限的项目，只授予查询云手机列表所需权限。区域和项目 ID 必须对应。不要把密钥写进代码、发到聊天或提交到版本库。下面的 PowerShell 片段在本目录运行，敏感输入不会出现在命令历史中，退出面板时移除本次设置的变量。请使用新开的 PowerShell 窗口。

```powershell
try {
    $env:CPH_REGION = Read-Host '区域代码，例如 cn-north-4'
    $env:CPH_PROJECT_ID = Read-Host '项目 ID'
    $env:CPH_AK = Read-Host 'Access Key ID'
    $env:CPH_SK = [Net.NetworkCredential]::new('', (Read-Host 'Secret Access Key' -AsSecureString)).Password
    $env:CPH_SECURITY_TOKEN = [Net.NetworkCredential]::new('', (Read-Host '临时凭据的 security token，长期密钥直接回车' -AsSecureString)).Password
    .\run.cmd
} finally {
    Remove-Item Env:CPH_REGION,Env:CPH_PROJECT_ID,Env:CPH_AK,Env:CPH_SK,Env:CPH_SECURITY_TOKEN -ErrorAction SilentlyContinue
}
```

切换「华为云 CPH」并点「读取列表」，与同区域控制台的名称、状态和 ID 对照。若显示 0 条，请检查区域和项目。若提示 403，请核对只读权限。 [华为云官方文档](https://support.huaweicloud.com/intl/zh-cn/api-cph/cph_api_0503.html)

## 环境和验证

克隆后，在项目目录打开 PowerShell，使用 Python 3.13 创建独立环境。没有 Android SDK 时可跳过测试，直接运行演示。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_lab.py
.\run.cmd
```

测试在隐藏窗口验证显示逻辑、本机 SDK 读取及缺少凭据的提示。云端使用真实 SDK 对象和模拟响应测试两页共 101 条数据。未用真实云账号测试网络、鉴权或实例返回。此版没有接入 AI、远程控制或任务执行。
