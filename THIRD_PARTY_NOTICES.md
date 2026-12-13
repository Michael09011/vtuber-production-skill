# Third-party notices

This release does not redistribute third-party source code, binaries, SDKs,
weights, fonts or art. References to third-party specifications and identifiers
are for interoperability and documentation; the project license does not
apply to independently obtained tools or assets.

| External software | Role | Upstream terms |
| --- | --- | --- |
| CPython | Interpreter and standard library, installed separately | [Python licenses](https://docs.python.org/3/license.html) |
| Pillow | Optional PNG analysis and tests | [MIT-CMU and component notices](https://github.com/python-pillow/Pillow/blob/main/LICENSE) |
| Playwright Python | Optional browser probe | [Apache-2.0](https://github.com/microsoft/playwright-python/blob/main/LICENSE) |
| Chromium | Separate test browser | [BSD-style root license](https://chromium.googlesource.com/chromium/src/+/main/LICENSE) and component notices |

MediaPipe Tasks Vision, C2PA tooling, npm/CycloneDX, OBS, Blender, Live2D Cubism,
VRM and ARKit appear as references or integration targets. This is not a grant
of rights to their code, model weights, brands, SDKs or sample assets.

## Optional production integrations and research

- [PSD2Live 3.13.2](https://github.com/tsunehimatoi/psd2live/tree/v3.13.2) uses [GPLv3](https://github.com/tsunehimatoi/psd2live/blob/v3.13.2/LICENSE). Review its third-party notices and any bundled preview terms. The CLI runs separately. The experimental in-process JVM adapter loads GPL classes. Review combined-work obligations before distributing an integrated build. No JAR, runtime, editor, Core or plugin is bundled.
- [Live2D Autorig Claude](https://github.com/henceketh/live2d-autorig-claude/tree/9c21423559cd4dafebf4c4304f1b2dacdd9f7d31) is MIT at the reviewed revision. The optional adapter imports its independently installed moc3 reader. Its generated layout cites PurismCore. Review upstream rights separately before redistribution. No triangulation package from that project is needed.
- [libigl SLIM](https://github.com/libigl/libigl/blob/fef4d6da6a192c91eed6b269c3e9c420c495907a/include/igl/slim.cpp) is a research reference under MPL-2.0 for that file. The local NumPy algorithm uses a projected template and signed-area bounds. No libigl code is bundled or required.
- [CubismWebSamples](https://github.com/Live2D/CubismWebSamples/blob/b1de66b0b1f1cb881d95fb6158622aeb6a2827bd/LICENSE.md) documents Live2D Open Software License, SDK Release License and distinct sample-model terms. No samples or SDK assets are provided.
- Optional dependencies installed separately include [NumPy](https://numpy.org/doc/stable/license.html) under BSD-3-Clause with component notices, [JPype](https://github.com/jpype-project/jpype/blob/master/LICENSE) under Apache-2.0, [psd-tools](https://github.com/psd-tools/psd-tools/blob/main/LICENSE) under MIT and the [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk/blob/main/LICENSE) under MIT. Check the transitive dependencies of your environment.

Apache-2.0 covers original skill materials. It grants no rights to character designs, artwork, render captures, production recipes or models used for validation.
