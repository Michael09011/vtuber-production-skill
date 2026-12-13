# VTuber Production Skill

[English](README.en.md) · [변경 기록](CHANGELOG.md) · [보안 안내](SECURITY.md)

2D 버튜버 모델의 제작 절차와 품질 검사를 재사용하는 Codex Agent Skill이야.
메시 면적 회귀, 눈·입·물리 제어값, PNG 알파 비교, 해시와 증빙 점검,
선택형 로컬 Chromium 검사 도구를 제공해. 캐릭터 원화·PSD·텍스처·모델은 들어 있지 않아.

## 설치와 사용

릴리즈 ZIP과 SHA-256 파일을 같은 폴더에 받은 뒤 체크섬을 대조해.
저장소에만 적용하려면 `.agents/skills/`, 계정의 로컬 프로젝트에서 공통으로 쓰려면
`~/.agents/skills/`에 풀면 돼. 기존 폴더는 덮어쓰기 전에 백업해.

```sh
sha256sum -c vtuber-production-v1.0.0.zip.sha256
# macOS: shasum -a 256 -c vtuber-production-v1.0.0.zip.sha256
mkdir -p .agents/skills
unzip -n vtuber-production-v1.0.0.zip -d .agents/skills
cd .agents/skills/vtuber-production
python3 -B -m unittest discover -s tests -v
python3 -B scripts/mesh.py
```

Windows는 PowerShell의 `Get-FileHash -Algorithm SHA256`과
`Expand-Archive`, Python 실행에는 `py -3`를 사용해. 새 Codex 세션에서
`/skills`를 확인하고 예시처럼 직접 호출해.

> $vtuber-production 합성 메시 검사를 실행하고 삼각형 수, 실패 수,
> 실모델에서 다시 확인할 부분을 알려줘.

표준 도구는 Python 3.10 이상에서 동작하며 PNG에는 호환 Pillow, 브라우저
검사에는 별도 Playwright·Chromium이 필요해. 자세한 명령은 [영문 설치 안내](README.en.md)를 참고해.

## 지원 범위

- **제공:** [SKILL.md](SKILL.md), [체크리스트](CHECKLIST.md), 합성 예제와 검사 스크립트.
- **설계 안내만 제공:** PSD, MediaPipe, WebGL, OBS. 공식 Live2D Cubism SDK,
  캐릭터 렌더러, 얼굴 추적 모델을 동봉하지 않아.
- **향후 계획:** [Blender·VRM 1.0·ARKit](references/future-vrm.md). VRM 제작·내보내기
  및 iPhone 얼굴 추적은 아직 구현하거나 검증하지 않았어.

원본 코드와 문서는 [Apache-2.0](LICENSE), 외부 도구는 [각자의 조건](THIRD_PARTY_NOTICES.md)을 따라.
