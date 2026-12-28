"""Run the RevPi program against a temporary Linux process image using RevPiModIO2."""
import json
import os
from pathlib import Path
import struct
import tempfile
from unittest.mock import patch

import revpimodio2

import program
from verify import HERE, read_trace


def channel(name, width_bits, byte_address, bit=""):
    # piCtory virtual channel: name, default, width, address, export, metadata, bit.
    return [name, "0", str(width_bits), str(byte_address), "1", "0", "", str(bit)]


def make_image(directory):
    inputs = [channel("Run", 1, 0, 0), channel("Present", 1, 0, 1),
              channel("QualityOK", 1, 0, 2), channel("MassG", 32, 1)]
    outputs = [channel("StateCode", 8, 5), channel("EventCode", 8, 6)]
    device = {"type": "VIRTUAL", "name": "Bench", "productType": 32768,
              "offset": 0, "position": 64, "inp": dict(enumerate(inputs)),
              "out": dict(enumerate(outputs)), "mem": {}}
    config = directory / "config.rsc"
    image = directory / "process.img"
    config.write_text(json.dumps({"App": {}, "Devices": [device], "Summary": {}}))
    image.write_bytes(bytes(4096))
    return config, image


def replay(config, image, rows):
    with image.open("r+b", buffering=0) as backing:
        def present_image(values):
            run, present, valid, mass = values
            bits = run | (present << 1) | (valid << 2)
            os.pwrite(backing.fileno(), struct.pack("<Bi", bits, mass), 0)

        present_image(rows[0][0])
        controller = revpimodio2.RevPiModIO(autorefresh=True, configrsc=str(config), procimg=str(image))
        run_loop = controller.cycleloop
        scanned = 0

        def observe_loop(instance, callback, cycletime):
            if instance is not controller or cycletime != 10:
                raise AssertionError("Wrong controller or scan period")

            def observe_scan(clock):
                nonlocal scanned
                if scanned:
                    published = tuple(os.pread(backing.fileno(), 2, 5))
                    if published != rows[scanned - 1][1]:
                        raise AssertionError(f"Incorrect output bytes after scan {scanned - 1}: {published}")
                if scanned == len(rows):
                    return True  # Finish after checking the final output publication.
                expected_input, expected_output = rows[scanned]
                io = controller.io
                observed = (io.Run.value, io.Present.value, io.QualityOK.value, io.MassG.value)
                if observed != expected_input:
                    raise AssertionError(f"Unexpected input on scan {scanned}: {observed}")
                callback(clock)
                output = (io.StateCode.value, io.EventCode.value)
                if output != expected_output:
                    raise AssertionError(f"Unexpected decision on scan {scanned}: {output}")
                scanned += 1
                if scanned < len(rows):
                    present_image(rows[scanned][0])
                return None

            return run_loop(observe_scan, cycletime=cycletime)

        try:
            # Redirect the production entry point to this file-backed controller. Keep
            # the real I/O accessors and scheduler; observe each completed input image.
            with patch.object(type(controller), "cycleloop", observe_loop):
                with patch.object(revpimodio2, "RevPiModIO", return_value=controller) as factory:
                    program.main()
                    factory.assert_called_once_with(autorefresh=True)
        finally:
            controller.exit()
        if scanned != len(rows):
            raise AssertionError(f"Expected {len(rows)} scans, observed {scanned}")


if __name__ == "__main__":
    trace = read_trace(HERE / "trace.csv")
    with tempfile.TemporaryDirectory() as working:
        config_path, image_path = make_image(Path(working))
        replay(config_path, image_path, trace)
    print(f"PASS: {len(trace)} RevPi input images, callbacks and published output pairs matched.")
