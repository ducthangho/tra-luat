from probe import *
from pathlib import PureWindowsPath,PurePosixPath
from unittest.mock import patch
from types import SimpleNamespace
for typ in [PurePosixPath,PureWindowsPath]:
    with patch.object(t,'Path',typ):
        try:t._k2b_moi_truong(SimpleNamespace(tmp=D,script=dev/'packet_loop.py'))
        except AssertionError as ex:
            print(typ.__name__,repr(str(typ('/r'))),str(ex).split('], {')[0])
            raise
        else:
            print(typ.__name__,repr(str(typ('/r'))),'passed')
            assert typ in (PurePosixPath,PureWindowsPath)
