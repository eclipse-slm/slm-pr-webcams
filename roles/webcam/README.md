# Role webcam

Detects the UVC video capture devices (`/dev/video*`, `v4l2-ctl`, `usb-devices`, `lsusb`) of a host and returns them
as AAS submodel with `set_stats` as `profiler_submodels.<resource_id>`. Needs gathered facts, `become` (for the
installation of `v4l-utils` on Ubuntu) and the host variable `resource_id`. See the [README](../../README.md) of the
repository.

| Variable | Default | Meaning |
|---|---|---|
| `webcam_submodel_id_short` | `Webcams` | idShort of the submodel; the id is `<idShort>-<resource_id>` |
| `webcam_semantic_id` | `https://fab-os.org/webcams` | Semantic id of the submodel |
| `webcam_install_v4l_utils` | `true` | Install `v4l-utils` on Ubuntu hosts that have video devices |
| `webcam_device_dir` | `/dev` | Directory searched for `video*` devices |
