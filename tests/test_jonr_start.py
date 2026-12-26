from unittest.mock import Mock, patch


def test_modes_and_selection():
    from custom_components.xiaomi_cloud_map_extractor.jonr.device import XtlVacuumDevice
    dev = XtlVacuumDevice("192.0.2.1", "0"*32, "xtl.vacuum.xm2216")
    core = dev.core
    dev._action = Mock()
    dev._stop_and_settle = Mock()
    with patch("time.sleep"):
        for mode, value in (("sweep",1), ("mop",2), ("both",0), ("sweep_then_mop",3)):
            dev._batch_get = Mock(side_effect=[
                {core.status:13, core.fault:0, core.mode:n} for n in (4, value)
            ])
            dev.start_rooms([7,3], mode)
            assert dev._action.call_args_list[-2].args[1] == [value]
            assert dev._action.call_args.args[1] == [3, "[7, 3]"]
        for status in (7, 13):
            dev._batch_get = Mock(return_value={core.status:status, core.fault:0, core.mode:1})
            dev.clean_segments = Mock()
            try:
                dev.start_rooms([3], "mop")
            except ValueError:
                pass
            else:
                raise AssertionError("Unexpected start")
            dev.clean_segments.assert_not_called()
