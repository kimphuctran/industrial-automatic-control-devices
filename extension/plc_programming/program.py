"""RevPiPyLoad entry point for the isolated process-image bench in README.md."""
from inspection import Inspector


def main():
    import revpimodio2

    station = Inspector()
    controller = revpimodio2.RevPiModIO(autorefresh=True)
    io = controller.io
    io.MassG.signed = True

    def cycle(_clock):
        state, event = station.scan(
            io.Run.value, io.Present.value, io.QualityOK.value, io.MassG.value
        )
        io.StateCode.value = state
        io.EventCode.value = event

    controller.handlesignalend()
    controller.cycleloop(cycle, cycletime=10)


if __name__ == "__main__":
    main()
