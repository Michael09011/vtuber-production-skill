# VTuber Production Skill

[한국어](README.ko.md) · [Changelog](CHANGELOG.md) · [Security](SECURITY.md)

A reusable Codex Agent Skill for planning and reviewing 2D VTuber production.
It includes Python helpers for mesh area regression, normalized eye/viseme and
motion controls, PNG alpha comparison, file hashes and evidence triage, and an
optional local Chromium probe. The repository includes synthetic previews only.

## 1.1.0 preview

Use a source checkout for this unreleased version. See the [Cubism workflow](references/cubism.md) for PSD2Live CLI and stdio MCP, shader layer transfer, model inspection, paired repair, visual comparison and dynamic pose coverage. Run `python -B scripts/production.py --help` to start. The experimental binary adapter targets one Linux export toolchain. Official Editor, Viewer and VTube Studio remain unverified.

## Synthetic rig demo

[Seven ellipse layers](tests/export_probe.py) drive this 512 × 512 offline preview. The 72 frames sample the repaired MOC3 through PSD2Live with software texture mapping. The loop shows angle, gaze, blink and mouth controls. It is a diagnostic fixture.

![Synthetic face turning and blinking](docs/demo/motion.gif)

![Mouth pose and wireframes before and after repair](docs/demo/comparison.png)

At mouth form −1, the highlighted mouth triangles fall from 38 to zero against an open-pose winding reference. The repaired mouth stays more open and its contour changes. Inspect expression fidelity separately. The synthetic rig passed 165 base and 1,353 additional pose checks with a 25% repair margin.

**Experimental binary repair. Official Cubism Editor, Cubism Viewer and VTube Studio compatibility remains unverified.** The exporter reported mouth bounds and atlas warnings. No official runtime was used for these previews.

## Install and run the stable 1.0.0 release

Download the versioned ZIP and its SHA-256 sidecar from Releases. Check the
digest before unpacking it. The archive expands to one `vtuber-production/`
folder. Choose either your project's `.agents/skills/` (one repository) or
`~/.agents/skills/` (user scope). Back up an existing copy before replacing it.

```sh
sha256sum -c vtuber-production-v1.0.0.zip.sha256
# On macOS use: shasum -a 256 -c vtuber-production-v1.0.0.zip.sha256
mkdir -p .agents/skills
unzip -n vtuber-production-v1.0.0.zip -d .agents/skills
cd .agents/skills/vtuber-production
python3 -B -m unittest discover -s tests -v
python3 -B scripts/mesh.py
```

From a source checkout, use the same test commands at its root; to install
manually, copy the checkout contents into a folder named `vtuber-production`.
On Windows use `Get-FileHash -Algorithm SHA256`, compare its output with
the sidecar, then use `Expand-Archive` and `py -3` instead of `unzip` and `python3`.

Start a new Codex session in the target project. Confirm the skill appears in
`/skills` and explicitly invoke it:

> $vtuber-production Run the synthetic mesh check and report triangle count,
> failures, and what still requires a real avatar.

Python 3.10+ is supported by the standard-library tools. Optional PNG tests
require a compatible Pillow version. The optional Chromium integration test
requires Playwright Python 1.48+ and its Chromium runtime:
`python3 -m playwright install chromium` followed by
`python3 -B tests/browser_probe.py`. See [Security](SECURITY.md) before using the
network probe on an app. It is not an isolation boundary.

## Scope

- **Included:** [skill instructions](SKILL.md), [workflow checklist](CHECKLIST.md),
  synthetic examples and deterministic test helpers.
- **Guidance only:** MediaPipe, WebGL and OBS integration. No
  PSD editor, full renderer, face tracking model, or Live2D Cubism SDK is shipped.
- **Planned only:** [Blender, VRM 1.0 and an ARKit adapter](references/future-vrm.md).
  No VRM generation, export, or iPhone face-tracking implementation is included.

Original project material: [Apache-2.0](LICENSE). External tools, standards,
and their model weights retain their own terms; see [Third-party notices](THIRD_PARTY_NOTICES.md).
