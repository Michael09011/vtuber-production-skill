---
name: vtuber-production
description: "2D VTuber 제작과 기존 모델 개선에 사용한다. 원화 분석·파츠 분리·PSD 설계, 자체 삼각형 메시 리깅, 표정·립싱크·물리, MediaPipe 얼굴 추적, WebGL·OBS, 회귀 검사, 라이선스·C2PA·개인정보 감사에 적용한다. Blender VRM 1.0은 향후 설계 검토만 지원한다."
---

# VTuber 제작

사용자가 지정한 최신 기준 원화와 기존 동작을 우선한다. 범위에 맞는 아래 문서만 읽고 실제 프로젝트에서 구현·검증한다. 경로는 이 SKILL.md가 있는 디렉터리 기준이다. 프로젝트 코드는 대상 저장소에서 편집하고 스킬 및 입력 원본은 그대로 둔다.

1. 저장소 지침, 기술 스택, 사용 권한, 목표 플랫폼과 원본 해시를 확인한다. 기존 앱과 기준 프레임을 복제해 작업 전 테스트를 보관한다. 증빙이 없는 날짜·생성기·저작권은 미확인으로 남긴다.
2. [원화·PSD](references/art.md)에서 분리형과 중복 크롭형을 판별하고 중립 합성의 오차를 먼저 줄인다. 재설계 허가 없이 생성·인페인팅하지 않는다.
3. [메시·모션](references/rig.md)과 [센서·출력](references/runtime.md)을 따라 렌더러와 입력 어댑터를 분리한다. 실제 렌더링을 확인한다. 자체 메시를 공식 Cubism 모델로 표기하지 않는다.
4. [검증과 실패 사례](references/qa.md)에 따라 극단값과 중간 프레임을 검사한다. 실패하면 원인 하나씩 수정 후 같은 입력으로 재검사한다.
5. [권리·보안](references/audit.md)을 적용하고 [체크리스트](CHECKLIST.md)를 작업 폴더에 복사해 결과를 남긴다. [VRM 계획](references/future-vrm.md)은 기술 검토용이다.
6. 변경 파일, 원본 동일성, 명령과 결과, 실제 장치·합성·미검증 구분, 재현 방법, 잔여 문제를 보고한다. 사용자 승인 없이 파일 공개·외부 업로드·결제·계약을 진행하지 않는다.

## 도구

Python 3.10 이상. 신뢰하는 로컬 입력만 사용한다. 스킬 폴더에서 다음을 실행한다.

```sh
python -B -m unittest discover -s tests -v
python -B scripts/mesh.py
python -B scripts/rig.py
python -B scripts/evidence.py --help
```

기본 테스트는 표준 라이브러리로 동작한다. PNG 검사는 Pillow, 동적 통신 검사는 Playwright 및 Chromium이 설치된 경우에 사용한다. 누락된 선택 테스트는 건너뛰었다고 기록한다. 제공 예제는 합성 데이터다. 사용자 모델 검증은 실제 어댑터·프레임·권리 증빙으로 다시 수행한다.
