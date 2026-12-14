# PSD to Cubism

Use a private workspace outside the checkout. Keep source, export, repair and QA folders separate. Read [security](../SECURITY.md) and [licenses](../THIRD_PARTY_NOTICES.md) first. Supply only trusted local inputs. Never accept a license or upload a model on a user's behalf.

## Tool boundaries

- Python 3.10+ standard library handles snapshots, manifest checks, pose plans and the CLI wrapper. Pillow enables contact sheets. The layer adapter needs psd-tools and Pillow. NumPy enables geometry tests.
- Tested locally with Python 3.12, Pillow 13.0.0, psd-tools 1.28.0, NumPy 2.3.5, JPype1 1.8.1 and optional Python MCP SDK 1.30.0. Install approved dependencies in a dedicated environment.
- Use the independently obtained PSD2Live 3.13.2 Linux x64 app bundle. APP points to the root containing bin/PSD2Live and lib/runtime. Verify the distribution against the upstream release digest. AUTO points to the reviewed Autorig checkout documented in the notices. Only its src/moc3 package is needed. Use an absolute, trusted PYTHONPATH. The JVM adapter is experimental and version-specific. Other platforms and arbitrary Editor files are untested.
- No official Core or SDK is needed by these scripts. Official Editor, Viewer and VTube Studio interoperability remains **unverified**. Run final tests with authorized installations on supported systems before release.

## 1. Protect and separate

From the skill root, define SRC as an input tree and WORK as an existing private sibling. Start with a clean output name on each attempt.

```sh
python scripts/production.py snapshot "$SRC" "$WORK/input.json"
python scripts/production.py verify "$SRC" "$WORK/input.json"
```

For a ready layered PSD, use a working copy directly. For flat art or a custom shader, identify duplicate crops, actual mask boundaries and draw order. Capture authorized neutral, closed-eye, gaze and open-mouth renders before editing. A neutral image alone cannot recover hidden art. Obtain missing layers from the owner or bake existing shader states locally. Never invent identity-specific hidden surfaces.

- Separate each sclera, complete iris, upper lash, optional lower lash, lid skin, brow and closed-lid stroke. Allow mask overscan at both gaze limits. An iris cropped by the neutral lid leaves gaps on vertical gaze. Clip it to the moving white. Keep a small positive lid thickness when closed.
- Separate a maximum-open cavity, upper and lower outlines, a skin rim and optional teeth and tongue. Use local mouth coordinates to sample the original shader at maximum gape. Anchor the upper lip and let the jaw descend. Transfer RGB only when the source mask already covers the intended cavity. For larger shapes, supply a wider neutral layer and mask. Do not stretch a painted closed seam to synthesize teeth.
- Separate left and right free hair tips from the attached roots. Preserve overlap at the cut. Choose independently recognized layer names and inspect generated chains. Paired names can silently suppress the second output. Check spring settling in a time-based player.
- Follow the [PSD layer specification](https://github.com/tsunehimatoi/psd2live/blob/v3.13.2/docs/en/spec/PSD_LAYER_SPEC.md). Check actual left/right assignment in the exported metadata.

Optional PNG assembly uses a local JSON recipe. Paths are relative to its directory. Layers go from back to front. A grayscale mask multiplies alpha. The unbaked composite must exactly reproduce the reference RGBA. Export-only bake images must share the crop size. The adapter preserves alpha, crops empty margins, writes a new PSD and reopens all layers to compare pixels and offsets.

```json
{"neutral":"neutral.png","layers":[
  {"name":"Face","file":"base.png"},
  {"name":"Mouth","file":"rest.png","offset":[40,60],"mask":"coverage.png","bake":"open.png"}
]}
```

```sh
python scripts/layers.py "$SRC/layers.json" "$WORK/working.psd"
```

## 2. Export and inspect

```sh
python scripts/production.py rig "$APP/bin/PSD2Live" "$WORK/working.psd" "$WORK/raw" --spacing 24 --atlas 2048
python scripts/production.py inspect "$WORK/raw/avatar.model3.json" --project "$WORK/raw/avatar.cmo3"
```

The wrapper checks its source hash, sends a copy to the CLI with a temporary Java home and disables see-through layers. Start with default head and body strength. Reduce --head or --body if rotation exposes seams. Inspect stderr for hidden omissions, duplicate roles, atlas or neutral bounds warnings. Keep the output folder private. A failed job can leave partial output. Header checks, relative resource validation and CDI cross-checks are preflight only. Missing optional CDI disables parameter cross-checking.

### Local MCP

A stdio client can start **the same wrapper** with executable python and arguments below, replacing placeholders with absolute paths. No shell expansion occurs. Use one fresh destination per run.

```json
["/skill/scripts/production.py","mcp","/app/bin/PSD2Live","/work/working.psd","/work/export"]
```

Call rig_local_psd with an empty object. The client cannot change paths or add CLI flags. Redirect diagnostics to private stderr. tests/mcp_probe.py accepts the same final three paths. The wrapper was exercised using a synthetic PSD. PSD2Live's separate native HTTP MCP service is experimental here. Its source supports headless mcp --profile core --store DIR. Review its tool permissions, isolate the store, keep credentials off logs and avoid exposing it to other hosts. Native MCP automation was not exercised.

## 3. Inspect the pair and repair

```sh
export PYTHONPATH="$AUTO/src"
M="$WORK/raw/avatar.model3.json"
C="$WORK/raw/avatar.cmo3"
python scripts/cubism.py "$APP" "$M" pair "$C"
python scripts/cubism.py "$APP" "$M" check
python scripts/cubism.py "$APP" "$M" repair "$C" "$WORK/keys.json" "$WORK/fixed" --margin 0.06
```

The adapter supports matching PSD2Live CAFF and little-endian MOC v5 pairs. It derives IDs, topology and reversed binding dimensions from the runtime. It requires matching ordinary key coordinates by drawable ID and key order. A mismatch, an omitted hidden drawable or an unfamiliar format requires re-export or manual review. Never rename a native format.

Create keys.json as a map from affected drawable IDs to **zero-based reference key indices**, for example `{"ArtMeshExample":4}`. Inspect the pair report and choose a visually correct open key with uniform winding. The uniform_keys list screens orientation only. It cannot select the correct expression for you. If no suitable key exists, rebuild the mask and mesh in the authoring tool.

The projection preserves the target centroid and fits width and residual height from an unfolded template. It moves toward each desired key while reserving a fraction of reference area. The default is 6%. A larger margin trades motion amplitude for clearance. Recheck thin lips, eye closure and silhouette after changing it. The code minimizes the signed area quadratic on every neighboring grid segment. Curved parent warps and simultaneous axes still need evaluated tests. No remeshing or changes to unrelated physics are implied.

Repair writes only two binaries after both readbacks. Copy the other reviewed runtime resources from raw to a **fresh** candidate tree, using the fixed pair in place of the original pair. Preserve subdirectories. Leave the source tree unchanged. Check the candidate's manifest, pair and poses again. A successful write alone does not qualify a candidate.

## 4. Test, compare and report

```sh
python scripts/cubism.py "$APP" "$WORK/candidate/avatar.model3.json" check
python scripts/production.py compare "$WORK/before.png" "$WORK/after.png" "$WORK/sheet.png"
python scripts/production.py verify "$SRC" "$WORK/input.json"
```

The comparison sheet shows before, after, absolute RGB differences and alpha differences. Compare aligned frames at matched zoom, pose, timestamp and background. The numeric report flags alpha holes. Review gaze, both winks, vowels, mouth corners, hair cuts and extreme turns visually.

- Supply --roles with a JSON map such as `{"yaw":"TurnHorizontal","left":"LeftLid"}`. See scripts/poses.py for role names. Ranges come from the model. The eye-open default is treated as relaxed open and the minimum as closed. Review asymmetric ranges and reversed axes. Missing core roles omit compound paths. Report actual coverage.
- Base tests use both ends of each parameter, 27 angle combinations times three lid positions when roles exist, and one direct parameter pose per expression. Blend modes, motion timing and interpolation in the player need separate tests.
- Additional tests use seven interior points per neutral-to-target path plus up to 12 simultaneous wink, gaze, angle and mouth trajectories with 33 samples each. With 65 axes, seven expressions and all roles, this yields 218 and 1,922 samples. Do not hard-code these totals for other rigs.
- Reject missing meshes, nonfinite coordinates and neutral double areas at or below 0.0001 in magnitude. A sign change or collapse relative to neutral fails the pose. Exit 2 reports failed samples. Any other nonzero exit must also block acceptance. Inspect the first failing sample per mesh.
- Optional --physics takes a map like `{"SwingA":"LockA","SwingB":"LockB"}`. Use one independent output per mesh. The probe checks physics membership, moves each output to both endpoints and rejects missing motion or cross-coupling above 0.00001 coordinate units. It does not simulate dynamics.
- Record before/after counts, export warnings, source hashes, tool versions and unmet gates. Local structural tests cannot verify official binary compatibility, clipping, visual fidelity or time-dependent spring return.

## 5. Repair part boundaries on an existing Cubism rig

Use this manual workflow when a model already tracks correctly but shows seams or clipped art. Do not regenerate the rig to fix a local texture defect.

1. **Reproduce and isolate.** Keep the affected part fully inside the viewport. Match framing, zoom, background, and parameter values for every before/after pair. Compare neutral, left and right roll (`ParamAngleZ` where mapped), then roll combined with X/Y. An edge that still splits inside the viewport is not explained by screen cropping alone.
2. **Choose the smallest repair.** Inspect the suspect layer's RGB and alpha with overlapping parts hidden before editing the mesh. A skin-colored strip baked into a brow or eye texture, or collar pixels carried by a head layer, calls for a local texture or overlap correction. If the isolated texture is clean, check clipping masks, draw order, ArtMesh coverage, and deformer alignment separately. Do not count a reduced tracking range as a seam fix.
3. **Replace the PSD in a project copy.** Keep the canvas, layer names, hierarchy, and layer bounds/offsets stable where needed for matching. Apply a targeted pixel/alpha edit to a copy, then replace the linked PSD in the existing Cubism project rather than creating a new model. Review layer matches before saving. Reload the saved project and check bindings and visual poses; layer matching alone does not prove that the old rig still behaves the same.
4. **Re-export and verify separately.** Export a fresh MOC3 and keep it with its matching model manifest, textures, and required expression, motion and physics files. Retest neutral and both tilt directions, mixed angles, blink, gaze, mouth open/closed and lip sync, and independent hair motion. Record residual defects and mark Editor export, Viewer rendering and VTube Studio tracking separately. Successful export or a clean numeric mesh check does not establish player compatibility.

Keep the before/after images, model files, source artwork, and project-specific paths private unless their owner explicitly approves sharing. A case-specific texture edit is not a general-purpose patch or proof of automatic repair.

## Observed failures and evidence

A local migration had 116 affected base poses and 1,192 affected interpolations. Repair reduced both to zero with the same sampling plan. Eye closure still showed a skin boundary, and the smile could produce a thin lip line. Inspect lid overscan, mouth stroke weight and the neutral atlas in a real player.

The independent ellipse fixture initially had a degenerate neutral pose. At 6% clearance, five base poses and fourteen interpolations still failed after parent deformation. At 25%, all 165 base and 1,353 interpolation samples passed. The thresholds in the evaluator did not change. The exporter still warned about the mouth's neutral bounds and atlas recomposition. Reproduce locally with `python -B tests/export_probe.py "$APP"` and the dependencies above. Do not treat 25% as a universal setting.
