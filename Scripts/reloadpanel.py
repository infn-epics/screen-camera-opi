from org.csstudio.display.builder.runtime.script import PVUtil, ScriptUtil

StopPrevAcq = True
PV_TIMEOUT_MS = 2000

logger = ScriptUtil.getLogger()


def read_string(name):
    """Read a PV as string; never raise, always release the PV."""
    pv = None
    try:
        pv = PVUtil.createPV(name, PV_TIMEOUT_MS)
        return PVUtil.getString(pv)
    except Exception as e:
        logger.warning("reloadpanel: cannot read " + name + ": " + str(e))
        return None
    finally:
        if pv is not None:
            try:
                PVUtil.releasePV(pv)
            except Exception:
                pass


def write_value(name, value):
    pv = None
    try:
        pv = PVUtil.createPV(name, PV_TIMEOUT_MS)
        pv.write(value)
        return True
    except Exception as e:
        logger.warning("reloadpanel: cannot write " + name + ": " + str(e))
        return False
    finally:
        if pv is not None:
            try:
                PVUtil.releasePV(pv)
            except Exception:
                pass


sel = PVUtil.getString(pvs[0])
print("User selection: " + sel)

vals = sel.split(" (") if sel else []
if len(vals) > 1:  # "NULL" / empty selection -> nothing to do
    cam_name = vals[0]
    mydev = widget.getEffectiveMacros().getValue("DEVICE")
    old_cam = widget.getEffectiveMacros().getValue("CAM")

    if old_cam == cam_name:
        pass  # same camera, no reload needed
    else:
        if StopPrevAcq and old_cam:
            combo = ScriptUtil.findWidgetByName(widget, "CamMenu")
            if any(old_cam in d for d in combo.getItems()):
                if write_value(mydev + ":" + old_cam + ":Acquire", 0):
                    print("Stopped acquisition of the previous camera: " + old_cam)

        # Camera model is informative only (HW macro): never block the switch on it
        manuf = read_string(mydev + ":" + cam_name + ":Manufacturer_RBV")
        model = read_string(mydev + ":" + cam_name + ":Model_RBV")
        cam_model = (manuf or "Unknown") + "-" + (model or "Unknown")
        print("Camera: " + cam_name + " Model: " + cam_model)

        # Reload the embedded panel with the new macros
        # (DEVICE is passed through the launcher button, do not override it)
        widget.setPropertyValue("file", "")
        macros = widget.getPropertyValue("macros")
        macros.add("CAM", cam_name)
        macros.add("HW", cam_model)
        widget.setPropertyValue("macros", macros)
        widget.setPropertyValue("file", "CompactCamera.bob")
