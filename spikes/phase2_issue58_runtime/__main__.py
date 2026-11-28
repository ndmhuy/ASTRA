"""Run the isolated offline matrix from the repository root."""

import unittest

if __name__ == "__main__":
    print("Issue #58: synthetic pre-gate fixture only; G4 NOT RUN.", flush=True)
    unittest.main(module="spikes.phase2_issue58_runtime.test_matrix", verbosity=2)
