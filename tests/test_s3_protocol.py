from pathlib import Path

import pytest

from motion_bulbulation.s3_protocol import (
    CONFIG_ROOT, RUN_ROOT, checkpoint_key, load_s3_protocol, output_directory, write_json,
)


def test_s3_protocol_isolated_and_pending(tmp_path):
    protocol = load_s3_protocol(CONFIG_ROOT / "draft.json")
    with pytest.raises(ValueError, match="requires a frozen"):
        load_s3_protocol(CONFIG_ROOT / "draft.json", evaluation=True)
    protocol["status"] = "frozen"
    path = tmp_path / "protocol.json"
    write_json(path, protocol)
    with pytest.raises(ValueError, match="incomplete"):
        load_s3_protocol(path, evaluation=True)
    before = checkpoint_key(protocol, "alignment-1", {"input": "x"})
    protocol["alignment"]["samples"] = 201
    assert before != checkpoint_key(protocol, "alignment-1", {"input": "x"})
    assert output_directory(RUN_ROOT / "trial") == RUN_ROOT / "trial"
    with pytest.raises(ValueError, match="must stay under"):
        output_directory(RUN_ROOT.parent / "s2-26")
