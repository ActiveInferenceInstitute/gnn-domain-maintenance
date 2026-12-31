# Reproducing Open-source maintenance networks: which review prevents a queue from stalling?

Run `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check` from the repository root. [Manuscript build instructions](manuscript/README.md) describe the pinned Template checkout and rendering dependencies; `sh run.sh verify` replays the committed evidence byte-for-byte.

The preprint is identified by [DOI 10.5281/zenodo.25580017](https://doi.org/10.5281/zenodo.25580017) (concept DOI [10.5281/zenodo.25580016](https://doi.org/10.5281/zenodo.25580016)). The source release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/releases/tag/v2026.12.23) matches the archived source at [Zenodo record 25580017](https://zenodo.org/records/25580017) and the GitHub release [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-maintenance/releases/tag/v2026.12.23).

## Rebuild the corrected evidence

Generate into a fresh directory before inspecting and copying the results into the
checkout. The original release and its receipts remain available at the release tag.

```sh
rebuild=$(mktemp -d)
python3.15 -m maintenance_study.study run --out "$rebuild/evidence"
diff -ru evidence "$rebuild/evidence"
```

For an intentional evidence update, review that diff before copying the generated
files into `evidence/`. Run `python3.15 scripts/register.py` to rebuild the measurements.
With the pinned renderer environment, run `"$TEMPLATE_ROOT/.venv/bin/python" scripts/illustrate.py`
to regenerate the manuscript figures. Run `PYTHON=python3.15 sh run.sh verify` to
verify the hashes and reproduce the committed evidence byte for byte.

All results concern controlled simulations. State the study, parameter setting, direction of improvement, observation timing and sample with every estimate.

The alphaXiv AI Track discussion page is https://www.alphaxiv.org/abs/2612.open-source-maintenance-review-queues.
