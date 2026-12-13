# Third-party notices

Not legal advice. This file lists which paths in this repository are third-party material and under which licence. The repository's own code is MIT (`LICENSE`, "Copyright (c) 2025 Manas Sakthivel"). The MIT licence of `LICENSE` does not apply to the third-party paths below; each stays under its upstream licence. Upstream licence texts that were fetched are stored under `external/licenses/<key>/` with SHA-256 values in `external/licenses/CHECKSUMS.json`; `scripts/fetch_upstream_licenses.py verify --out <empty dir>` re-fetches them and compares.

## 1. GPL-3.0 aggregate (NOT part of the MIT-licensed SBG code)

Exactly these six directories (ansible, GPL-3.0; licence text `external/licenses/ansible/COPYING`):

- `external/bugsinpy/units/ansible__11__lib_ansible_modules_network_ios_ios_banner_py__map_obj_to_commands/`
- `external/bugsinpy/units/ansible__11__lib_ansible_modules_network_ios_ios_banner_py__map_params_to_obj/`
- `external/bugsinpy/units/ansible__15__lib_ansible_modules_network_eos_eos_eapi_py__map_obj_to_commands/`
- `external/bugsinpy/units/ansible__2__lib_ansible_utils_version_py__Alpha/`
- `external/bugsinpy/units/ansible__2__lib_ansible_utils_version_py__Numeric/`
- `external/bugsinpy/units/ansible__7__lib_ansible_module_utils_network_eos_config_vlans_vlans_py__generate_commands/`

Every file in these directories (`buggy.py`, `fixed.py`, `neg_sp-*.py`) is GPL-3.0 (verbatim upstream excerpts, or mechanical transformations of them). They are test data only, are not imported by SBG code and are an aggregate with it. See `external/bugsinpy/NOTICE.md`. Open item: the directories could not be moved out of the MIT tree because frozen hash records and tests reference them (see `reports/readiness/LICENSING_DECISIONS.md`).

## 2. Other third-party material under `external/`

| Path | Upstream | Licence text kept |
|---|---|---|
| `external/quixbugs/`, `external/quixbugs_java/` (excluding `external/quixbugs_java/tracer/`) | https://github.com/jkoppel/QuixBugs @ 4257f44b0ff1181dedaedee6a447e133219fcebf | MIT, `external/quixbugs/LICENSE`, `external/quixbugs_java/LICENSE` |
| `external/quixbugs/variants/` | Mechanical transformations of QuixBugs fixed programs | as QuixBugs (derivative) |
| `external/bugsinpy/units/<project>__*` for black, thefuck, spacy | psf/black, nvbn/thefuck, explosion/spaCy | MIT, `external/licenses/{black,thefuck,spacy}/` |
| same, for httpie, pandas, scrapy | jakubroztocil/httpie, pandas-dev/pandas, scrapy/scrapy | BSD-style text, `external/licenses/{httpie,pandas,scrapy}/` |
| same, for keras, luigi | keras-team/keras, spotify/luigi | Apache-2.0 text, `external/licenses/{keras,luigi}/` |
| same, for youtube-dl | ytdl-org/youtube-dl | Unlicense text, `external/licenses/youtube-dl/` |
| same, for matplotlib | matplotlib/matplotlib | Matplotlib licence text (not classified by GitHub), `external/licenses/matplotlib/` |
| same, for tqdm | tqdm/tqdm | MIT text found at the fetched commit, `external/licenses/tqdm/` |

Per-unit headers state the upstream project, file and commit. The licence files above were fetched at the buggy commit of the first eligible bug of each project; other units of the same project come from other commits whose licence files were not separately fetched.

## 3. Third-party code outside `external/`

`benchmark/independent/base/` (60 files) and their generated variants in `benchmark/independent/variants/` are verbatim copies or mechanical transformations of MIT-licensed files from:

- TheAlgorithms/Python @ 9059f70e80e3be3c987b9e7c20d63f5053b0d440, "Copyright (c) 2016-2022 TheAlgorithms and contributors" (34 files), licence text `external/licenses/independent_TheAlgorithms__Python/LICENSE.md`
- keon/algorithms @ bd1d152f9ec7331c69be662831610b003b10fc7a, "Copyright (c) 2017 Keon" (26 files), licence text `external/licenses/independent_keon__algorithms/LICENSE`

Per-file repo path, commit, git authors and SHA-256 are in `benchmark/independent/PROVENANCE.csv`. No file inside `benchmark/independent/` was changed or added, because `benchmark/independent/FREEZE_MANIFEST.json` covers every file in that tree; the notices are kept here instead.

## 4. Paths of unconfirmed provenance (no third-party claim, no confirmation either)

`benchmark/corpus/base_programs/`, `benchmark/v5/corpus/base_programs/`, `benchmark/cross_language/`, `benchmark/v5/java_programs/`, `phase5/cross_language/corpus/`, and `external/quixbugs_java/tracer/SbgJdiTracer.java` have no per-file provenance record. They are treated as repository-authored (MIT) pending author confirmation; see `reports/readiness/LICENSING_DECISIONS.md`.
