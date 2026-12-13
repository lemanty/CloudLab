import unittest, os, time
from unittest.mock import patch
from huaweicloudsdkcph.v1 import CphClient, ListCloudPhonesResponse, Phone
import devices, app

class Checks(unittest.TestCase):
    @patch.dict(os.environ, dict(CPH_REGION="cn-north-4",CPH_PROJECT_ID="test",CPH_AK="test",CPH_SK="test"))
    @patch.object(CphClient,"list_cloud_phones")
    def test_cloud(self, api):
        phone=Phone(phone_name="A",phone_id="test",status=2)
        api.side_effect=[ListCloudPhonesResponse(phones=[phone]*100,count=101),
                         ListCloudPhonesResponse(phones=[phone],count=101)]
        rows=devices.cloud()
        self.assertEqual(len(rows),101)
        self.assertEqual(rows[-1].state,"运行中")
        self.assertEqual(api.call_args.args[0].offset,100)

    @patch.dict(os.environ,dict(CPH_AK=""))
    def test_panel(self):
        root=app.tk.Tk()
        root.withdraw()
        self.addCleanup(root.destroy)
        panel=app.Panel(root)
        def wait():
            end=time.monotonic()+15
            while str(panel.button["state"])=="disabled" and time.monotonic()<end:
                root.update()
                time.sleep(.03)
            self.assertEqual(str(panel.button["state"]),"normal")
        wait()
        self.assertEqual(len(panel.grid.get_children()),3)
        panel.source.current(1)
        panel.load()
        wait()
        self.assertNotIn("失败",panel.status["text"])
        panel.source.current(2)
        panel.load()
        wait()
        self.assertIn("未配置",panel.status["text"])
        self.assertFalse(panel.grid.get_children())

if __name__=="__main__":
    unittest.main()
