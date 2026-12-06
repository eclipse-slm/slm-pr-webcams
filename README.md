# SLM Webcams profiler (slm-pr-webcams)

Profiler of [Eclipse SLM](https://github.com/eclipse-slm/slm): detects the USB webcams of a resource and publishes them
as AAS submodel `Webcams` in the asset administration shell of the resource.

## Description

`run.yml` runs on every host of the inventory group `ssh` with `become`:

1. searches `/dev/video*`; if there are video devices and the host runs Ubuntu, installs `v4l-utils` (`v4l2-ctl`) if
   missing,
2. keeps the devices of the driver `uvcvideo` whose device capabilities contain `Video Capture` (metadata devices of
   the same camera are skipped),
3. reads the model (`v4l2-ctl --all`), the USB vendor and product id (`usb-devices`) and the vendor name (`lsusb`),
4. returns the submodel with `set_stats`.

| Action | Playbook | Connection | Parameters | Result |
|---|---|---|---|---|
| `RUN` | `run.yml` | `ssh` | none (host variable `resource_id`) | `set_stats`: `profiler_submodels: {"<resource_id>": [<submodel>]}` |

The submodel (AAS V3 JSON) has the idShort `Webcams`, the id `Webcams-<resource_id>` (Resource Management only
accepts submodels whose id is `<idShort>-<resource_id>`) and one `SubmodelElementCollection` `webcam_<device>` (e.g.
`webcam_video0`) per webcam with the string properties `path`, `model`, `vendor_id`, `prod_id` and `vendor`. A host
without webcams returns the submodel without elements, which replaces an older result. The playbook does not access
Consul, Vault or the AAS servers.

## Usage with Eclipse SLM

The profiler is defined by `profiler.json` in this repository. The SLM registers it at startup (initializer,
`init/profiler.json` with the repository URL and a tag); it can also be imported with
`POST /resource-management/resources/profiler/import-from-git` and the body
`{"repositoryUrl": "https://github.com/eclipse-slm/slm-pr-webcams", "branch": "1.1.0"}`.
The SLM takes the git `ref` of the playbook from the imported tag.

When a profiler runs, Resource Management starts one job of the ansible_service per resource with a matching remote
access (`ssh`). The job's inventory contains the resource in the group `ssh` with the host variable `resource_id`;
Resource Management stores the returned submodel (create or replace) and references it from the AAS of the resource.

## Usage without Eclipse SLM

The playbook is a plain Ansible playbook that only uses `ansible.builtin`. Put the target hosts into the group `ssh`
and give each a `resource_id`:

```yaml
# inventory.yml
all:
  children:
    ssh:
      hosts:
        device1:
          ansible_host: 192.168.0.10
          ansible_user: admin
          resource_id: 4a8c1f8e-0000-0000-0000-000000000001
```

```bash
ANSIBLE_SHOW_CUSTOM_STATS=true ansible-playbook -i inventory.yml run.yml -K
```

`ANSIBLE_SHOW_CUSTOM_STATS=true` prints the result.

## Execution environment

The playbook only uses modules of `ansible.builtin`. Like other SLM playbooks without additional content (e.g. the
CODESYS capability), this profiler has **no own execution environment image**: `profiler.json` declares no `image`, so
the ansible_service runs it in its default image, the Eclipse SLM base image `ghcr.io/eclipse-slm/slm-ansible-service/ee-base`.
If the playbook ever needs a collection, role or Python package, add a directory `execution-environment/` and the
workflow of the reusable `build-execution-environment.yml` of `eclipse-slm/slm` (see e.g. `slm-pr-ansible-facts`) and
reference the image in `profiler.json`.

## CI

The workflow `.github/workflows/ci.yml` runs on pull requests, pushes to `master` and tags, in the default image of the
ansible_service (`ghcr.io/eclipse-slm/slm-ansible-service/ee-base:2.22-1`, ansible-core 2.22): it checks `profiler.json` (`tests/check_definition.py`),
runs a syntax check and a smoke test against the CI container itself (`tests/inventory.ini`; without webcams the profiler
must return an empty `Webcams` submodel).

## Compatibility

| SLM version | profiler version | playbook contract | notes |
|---|---|---|---|
| 1.3.0 | 1.0.0 | – | executed by AWX |
| 1.4.0 | 1.0.0 | – | executed by AWX |
| 1.5.0 | 1.1.0 | 1.0 | executed by the `ansible_service`, result via `set_stats`, default execution environment |

From SLM 1.5.0 on, compatibility follows the playbook contract (`playbookContract` in `profiler.json`): the major
version must equal the SLM's and the minor version must not be greater than the SLM's; the SLM rejects incompatible
profilers at import.
