# VTuber Production Skill

[English](README.en.md) · [변경 기록](CHANGELOG.md) · [보안 안내](SECURITY.md)

2D 버튜버 모델의 제작 절차와 품질 검사를 재사용하는 Codex Agent Skill입니다.
메시 면적 회귀, 눈·입·물리 제어값, PNG 알파 비교, 해시와 증빙 점검,
선택형 로컬 Chromium 검사 도구를 제공합니다. 공개 예시는 합성 도형을 기반으로 제작했습니다.

## v1.1.0에서 추가된 기능

[표준 모델 제작 절차](references/cubism.md)에 PSD2Live CLI와 stdio MCP, 셰이더 파츠 분리, 키폼 자동 보정과 중간 보간 검사 방법을 정리했습니다. 먼저 `python -B scripts/production.py --help`로 사용할 수 있는 명령을 확인하세요. 바이너리 보정은 Linux용 특정 도구 조합에서 시험한 실험 기능입니다. 공식 Cubism Editor, Cubism Viewer, VTube Studio와의 호환성은 아직 검증하지 않았습니다.

## 합성 모델 데모

[타원 7개로 만든 테스트 모델](tests/export_probe.py)의 전체 캔버스는 512 × 512입니다. 보정한 MOC3를 PSD2Live로 평가하고 텍스처를 소프트웨어로 합성했습니다. 72프레임 동안 고개 회전, 시선, 깜빡임, 입 움직임을 비교할 수 있습니다.

![합성 테스트 모델의 움직임](docs/demo/motion.gif)

![입 보정 전후와 삼각형 와이어프레임](docs/demo/comparison.png)

입 형태 −1에서 열린 입을 기준으로 뒤집히거나 퇴화한 입 삼각형이 38개에서 0개로 줄었습니다. 보정 후 입이 더 열린 채로 남고 윤곽이 바뀌어 표정 보존은 별도로 검토해야 합니다. 합성 모델은 보정 여유 25%에서 기본 165개와 추가 1,353개 자세 검사를 통과했습니다.

**바이너리 보정은 실험 기능이며, 공식 Cubism Editor·Cubism Viewer·VTube Studio 호환성은 아직 검증하지 않았습니다.** 출력 도구가 입 경계와 아틀라스 경고를 남겼습니다. 공식 런타임을 사용한 영상은 아닙니다.

## v1.1.0 설치와 사용

릴리즈 ZIP과 SHA-256 파일을 같은 폴더에 받은 뒤 체크섬을 대조하세요.
저장소에만 적용하려면 `.agents/skills/`, 계정의 로컬 프로젝트에서 공통으로 쓰려면
`~/.agents/skills/`에 압축을 풉니다. 기존 폴더를 덮어쓰기 전에는 백업하세요.

```sh
sha256sum -c vtuber-production-v1.1.0.zip.sha256
# macOS: shasum -a 256 -c vtuber-production-v1.1.0.zip.sha256
mkdir -p .agents/skills
unzip -n vtuber-production-v1.1.0.zip -d .agents/skills
cd .agents/skills/vtuber-production
python3 -B -m unittest discover -s tests -v
python3 -B scripts/mesh.py
```

Windows는 PowerShell의 `Get-FileHash -Algorithm SHA256`과
`Expand-Archive`, Python 실행에는 `py -3`를 사용합니다. 새 Codex 세션에서
`/skills`를 확인하고 다음 예시처럼 스킬을 직접 호출하세요.

> $vtuber-production 합성 메시 검사를 실행하고 삼각형 수, 실패 수,
> 실제 모델에서 다시 확인해야 할 항목을 알려주세요.

표준 도구는 Python 3.10 이상에서 동작하며 PNG에는 호환 Pillow, 브라우저
검사에는 별도 Playwright·Chromium이 필요합니다. 자세한 명령은 [영문 설치 안내](README.en.md)를 참고하세요.

## 지원 범위

- **제공:** [SKILL.md](SKILL.md), [체크리스트](CHECKLIST.md), 합성 예제와 검사 스크립트.
- **설계 안내만 제공:** MediaPipe, WebGL, OBS. 공식 Live2D Cubism SDK,
  캐릭터 렌더러, 얼굴 추적 모델은 포함하지 않습니다.
- **향후 계획:** [Blender·VRM 1.0·ARKit](references/future-vrm.md). VRM 제작·내보내기
  및 iPhone 얼굴 추적은 아직 구현하거나 검증하지 않았습니다.

원본 코드와 문서는 [Apache-2.0](LICENSE), 외부 도구는 [각 도구의 라이선스 조건](THIRD_PARTY_NOTICES.md)을 따릅니다.
