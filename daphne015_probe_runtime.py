#!/usr/bin/env python3
"""Read-only Envelope V2 checks against DAPHNE-015's current firmware mode."""
import argparse
import json
from pathlib import Path
import sys
import time

import zmq
from google.protobuf.json_format import MessageToDict

sys.path.insert(0, str(Path(__file__).resolve().parent / "client-proto"))
import daphneV3_high_level_confs_pb2 as pb

parser = argparse.ArgumentParser()
parser.add_argument("mode", choices=("self-trigger", "full-stream"))
parser.add_argument("--port", type=int, default=49915)
args = parser.parse_args()

context = zmq.Context()
socket = context.socket(zmq.DEALER)
socket.setsockopt(zmq.IDENTITY, f"daphne015-check-{time.time_ns()}".encode())
socket.setsockopt(zmq.RCVTIMEO, 8000)
socket.setsockopt(zmq.SNDTIMEO, 8000)
socket.setsockopt(zmq.LINGER, 0)
socket.connect(f"tcp://127.0.0.1:{args.port}")

def request(kind, response_kind, payload, response_class, msg_id):
    envelope = pb.ControlEnvelopeV2(
        version=2, dir=pb.DIR_REQUEST, type=kind,
        payload=payload.SerializeToString(), route="mezz/0",
        task_id=20260909, msg_id=msg_id)
    socket.send(envelope.SerializeToString())
    response = pb.ControlEnvelopeV2.FromString(socket.recv_multipart()[-1])
    assert response.version == 2, response
    assert response.dir == pb.DIR_RESPONSE, response
    assert response.type == response_kind, response
    return response_class.FromString(response.payload)

try:
    transport = request(pb.MT2_READ_TEST_REG_REQ, pb.MT2_READ_TEST_REG_RESP,
                        pb.TestRegRequest(), pb.TestRegResponse, 1)
    assert transport.value == 0xDEADBEEF, transport
    info = request(pb.MT2_READ_GENERAL_INFO_REQ, pb.MT2_READ_GENERAL_INFO_RESP,
                   pb.InfoRequest(), pb.GeneralInfo, 2)
    counters = request(pb.MT2_READ_TRIGGER_COUNTERS_REQ, pb.MT2_READ_TRIGGER_COUNTERS_RESP,
                       pb.ReadTriggerCountersRequest(channels=[0, 39]),
                       pb.ReadTriggerCountersResponse, 3)
    if args.mode == "self-trigger":
        assert counters.success and len(counters.snapshots) == 2, counters
    else:
        assert not counters.success and "unsupported" in counters.message, counters
        assert not counters.snapshots, counters
    print(json.dumps({
        "mode": args.mode,
        "result": "PASS: transport and trigger-counter mode gate only",
        "scope": "Envelope V2 transport, monitoring response decoding, and trigger-counter mode gate",
        "monitoring_qualification": "NOT VALIDATED: baseline returns suspect near-zero/subnormal sensor values; do not treat these as measurements.",
        "test_response": MessageToDict(transport, preserving_proto_field_name=True),
        "general_info": MessageToDict(info, preserving_proto_field_name=True),
        "temperature_scalar": info.temperature,
        "temperature_note": "The audited server never populates this field; default zero is not a temperature measurement.",
        "trigger_counters": MessageToDict(counters, preserving_proto_field_name=True),
    }, indent=2))
finally:
    socket.close()
    context.term()
