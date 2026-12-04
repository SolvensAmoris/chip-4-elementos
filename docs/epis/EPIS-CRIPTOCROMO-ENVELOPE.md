# EPIS external evidence envelope receiver

**Contract:** `starkcore-epis-evidence-envelope-v1`  
**Producer:** `SolvensAmoris/criptocromo`, AT-004 adapter  
**Receiver:** `chip-4-elementos`, `starkcore_epis.external`

## Purpose

Receive an AT-004 evidence envelope and preserve it as externally supplied evidence in the local EPIS event ledger. The receiver checks the envelope schema, source identity, digest syntax, run parameters, and declared epistemic boundary.

## What the receiver verifies

- Exact envelope schema and required top-level fields.
- Expected repository and experiment identifiers.
- Full Git revision and SHA-256 syntax for run, manifest, results and four source inputs.
- Non-negative seed, finite K, and configuration object.
- The producer's declared `INTEGRITY_VERIFIED` status.
- The mandatory boundary: `NOT_EVALUATED`, `NOT_AUTHORIZED`, and `NOT_INDEPENDENTLY_ATTESTED`.

It computes a canonical SHA-256 receipt for the envelope and can append the full envelope plus receipt to the local hash-chained ledger.

## What this does not verify

The receiver does not have the original run bundle or source files, so it cannot independently re-hash those files. It does not authenticate the producer, prove execution, validate scientific claims, or authorize a run. Its receipt proves only the identity of the exact envelope bytes received relative to the local calculation. The imported record remains external evidence, not a VALID EPIS claim.

## Usage

```python
import json
from chip4_elements.starkcore_epis import (
    import_external_envelope,
    verify_external_envelope,
)
from chip4_elements.starkcore_epis.ledger import EventLedger

with open("epis-evidence.json", encoding="utf-8") as handle:
    envelope = json.load(handle)

receipt = verify_external_envelope(envelope)
ledger = EventLedger()
event = import_external_envelope(envelope, ledger)
```

Run receiver tests:

```bash
python -m unittest tests.test_epis_external -v
```
