import json
import shutil
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from api.main import batch
from api.schemas import Job


ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for browser inference parity")
def test_browser_model_matches_api_predictions():
    rows = pd.read_csv(ROOT / "future.csv").iloc[[0, 5]]
    jobs = [Job(**row.to_dict()) for _, row in rows.iterrows()]
    payloads = [job.model_dump() for job in jobs]
    script = """
const fs = require('fs');
require('./docs/model_runtime.js');
const model = JSON.parse(fs.readFileSync('./docs/browser_model.json', 'utf8'));
let input = '';
process.stdin.on('data', chunk => input += chunk);
process.stdin.on('end', () => {
  const predictions = JSON.parse(input).map(job => globalThis.IMDXModel.predict(model, job));
  process.stdout.write(JSON.stringify(predictions));
});
"""
    completed = subprocess.run(
        ["node", "-e", script],
        cwd=ROOT,
        input=json.dumps(payloads),
        text=True,
        capture_output=True,
        check=True,
    )
    browser_predictions = json.loads(completed.stdout)
    api_predictions = batch(jobs)["predictions"]

    assert len(browser_predictions) == len(api_predictions)
    for browser, api in zip(browser_predictions, api_predictions):
        assert browser["p_fail"] == pytest.approx(api["p_fail"], abs=1e-6)
        assert browser["decision"] == api["decision"]
        assert len(browser["reasons"]) == 3
