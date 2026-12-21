from unittest.mock import Mock,patch
import launcher as m
from contextlib import ExitStack
for key,handle,fail,allowed in [('win:1',91,False,True),('win:2',91,False,False),(None,91,False,False),('win:1',0,False,False),('win:1',91,True,False)]:
 api=Mock()
 api.OpenProcess.return_value=handle
 if fail:api.OpenProcess.side_effect=OSError('denied')
 with patch.object(m,'_api_job',return_value=api), patch.object(m,'_khoa_danh_tinh',return_value=key) as query,patch.object(m,'_giet_khong_job') as send,patch.object(m.os,'kill',side_effect=AssertionError),patch.object(m.subprocess,'run',side_effect=AssertionError):
  def check(*a):
   assert not api.CloseHandle.called
   query.assert_called_once_with(99,handle=91)
   return m.KetGiet(True,True,'test')
  send.side_effect=check
  k=m._giet_windows(99,'win:1',{99:'win:1'})
  assert send.called==k.tron_ven==allowed
  assert api.CloseHandle.call_count==int(bool(handle) and not fail)
  print(key,handle,fail,allowed,'OK')
