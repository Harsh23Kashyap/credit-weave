# Credit Weave

An independent engineering casebook inspired by Siobhan Meï and Jonathan Michael Square’s 2026 conversation about Rendering Revolution in *Digital Humanities Quarterly*, 20(2).

A reference manifest retains every declared contributor role in all 192 fictional contexts. Complete nested JSON does too. The manifest saves an average 732.75 raw bytes, but gzip makes it larger by an average 1.34375 bytes. It is smaller in 97 contexts, tied in 12 and larger in 83. The deliberately lossy flat project list adds version-specific credit links that were never declared.

The application lets readers inspect a fictional collection, compare formats and language versions, examine exact credit discrepancies and packet sizes, and download a real packet JSON or audit CSV. No source artwork, social-media content, real contributor metadata or translated text is used. This is not a reproduction of an algorithm from the article or a measurement of its authors’ project.

The intended release addresses are [the casebook](https://harsh23kashyap.github.io/credit-weave/) and [collection 152](https://harsh23kashyap.github.io/credit-weave/?case=152&format=flat&version=object-01-ht#workbench). Publication is established separately by the deployment workflow and hosted verification evidence.

Python 3.11+ with the standard library:

```sh
python3 study/run.py --output results/reproduced
python3 study/check.py results/reproduced
python3 study/controls.py
python3 build.py
python3 -m http.server 8000 --directory site
```

The original runtime used Python 3.14.7 and zlib 1.2.12. Record compression versions when reproducing; different gzip bytes or sizes must be reported rather than hidden. Timing and environment reports are separate from deterministic scientific files. The compressed packets stay in the study evidence. The browser workflow offers JSON and CSV; a direct gzip download was not verified and its link was removed.

Read [the frozen protocol](PROTOCOL.md), [source coverage](READING.md), [findings and limits](FINDINGS.md), [deviations](DEVIATIONS.md), and [scoped QA](QA.md). The final pre-evaluation seal commit is `71475d85790ea3925057c5be506a6524e55b65e1`; its parent retains the initial prose before cleanup. Input hashes identify the frozen cohort and documents. The publication manifest hashes reviewed release files except itself; it is neither a signature nor external scientific approval.
