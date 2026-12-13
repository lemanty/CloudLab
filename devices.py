"""数据层。每个来源都返回 Device 列表，界面不用理解厂商字段。"""
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Device:
    name: str
    state: str
    region: str
    key: str


def local():
    sdk = Path(os.getenv("ANDROID_HOME") or Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk")

    def read(program, option):
        return subprocess.check_output([sdk / program, option], timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW, encoding="utf-8", errors="replace").splitlines()

    profiles = read("emulator/emulator.exe", "-list-avds")
    rows = [Device(name, "已有配置", "本机 · AVD", name) for name in profiles if name]
    for line in read("platform-tools/adb.exe", "devices"):
        if line.startswith("emulator-"):
            serial, state = line.split()[:2]
            rows.append(Device(serial, {"device":"已连接","offline":"离线"}.get(state,state),
                               "本机 · ADB", serial))
    return rows


STATES = {1:"创建中",2:"运行中",3:"重置中",4:"重启中",6:"冻结",7:"关机中",
          8:"已关机",-5:"重置失败",-6:"重启失败",-7:"异常",-8:"创建失败",-9:"关机失败"}


def convert(phone, region):
    return Device(phone.phone_name or "未命名", STATES.get(phone.status, f"状态 {phone.status}"),
                  region, phone.phone_id or "—")


def demo():
    from huaweicloudsdkcph.v1 import Phone
    data = [("界面测试机",2), ("兼容性测试机",8), ("回归测试机",4)]
    return [convert(Phone(phone_name=n, status=s, phone_id=f"DEMO-{i:02}"),"模拟区域")
            for i,(n,s) in enumerate(data,1)]


def pages(client, region):
    from huaweicloudsdkcph.v1 import ListCloudPhonesRequest
    rows = []
    for offset in range(0, 5000, 100):
        reply = client.list_cloud_phones(ListCloudPhonesRequest(limit=100, offset=offset))
        batch = reply.phones or []
        rows.extend(convert(p, region) for p in batch)
        if len(batch) < 100 or (reply.count is not None and len(rows) >= reply.count):
            return rows
    raise ValueError("超过本示例的 5000 条查询上限。")


def cloud():
    from huaweicloudsdkcore.auth.credentials import BasicCredentials
    from huaweicloudsdkcore.http.http_config import HttpConfig
    from huaweicloudsdkcph.v1 import CphClient
    from huaweicloudsdkcph.v1.region.cph_region import CphRegion

    keys = ["CPH_REGION","CPH_PROJECT_ID","CPH_AK","CPH_SK"]
    missing = [k for k in keys if not os.getenv(k)]
    if missing:
        raise ValueError("未配置 " + "、".join(missing) + "。请看使用说明。")
    region, project, ak, sk = [os.environ[k] for k in keys]
    endpoint = getattr(CphRegion, region.upper().replace("-","_"), None)
    if getattr(endpoint, "id", None) != region:
        raise ValueError("区域代码无效，请填写 SDK 支持的区域，如 cn-north-4。")
    auth = BasicCredentials(ak, sk, project)
    if os.getenv("CPH_SECURITY_TOKEN"):
        auth.with_security_token(os.environ["CPH_SECURITY_TOKEN"])
    config = HttpConfig.get_default_config()
    config.timeout = 15
    client = (CphClient.new_builder().with_credentials(auth).with_region(endpoint)
              .with_http_config(config).build())
    return pages(client, region)
