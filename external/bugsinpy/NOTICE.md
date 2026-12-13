# Notice: third-party aggregate

`units/` contains verbatim function-level excerpts of code from 12 open-source Python projects (see `README.md` and `manifest.json`). These files are third-party aggregates. They are not part of the MIT-licensed SBG code and are not covered by the repository `LICENSE`. Each unit stays under the licence of its upstream project.

## GPL-3.0 units (ansible)

The following six directories are licensed under the GNU General Public License v3.0 (text: `../licenses/ansible/COPYING`, fetched from the ansible repository):

- `units/ansible__11__lib_ansible_modules_network_ios_ios_banner_py__map_obj_to_commands/`
- `units/ansible__11__lib_ansible_modules_network_ios_ios_banner_py__map_params_to_obj/`
- `units/ansible__15__lib_ansible_modules_network_eos_eos_eapi_py__map_obj_to_commands/`
- `units/ansible__2__lib_ansible_utils_version_py__Alpha/`
- `units/ansible__2__lib_ansible_utils_version_py__Numeric/`
- `units/ansible__7__lib_ansible_module_utils_network_eos_config_vlans_vlans_py__generate_commands/`

The SBG code only reads these files as data. Anyone redistributing them must comply with GPL-3.0 for those directories. Source for them is the upstream ansible repository at the commits recorded in each file header and in `manifest.json`.

## Other projects

Licence texts for the other projects are in `../licenses/<project>/`. Checksums: `../licenses/CHECKSUMS.json`; re-verify with `python3 scripts/fetch_upstream_licenses.py verify --out <empty dir>`. See `../../THIRD_PARTY_NOTICES.md` for the full list.
