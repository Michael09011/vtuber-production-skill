# 권리·무결성·개인정보

## 파일별 감사

소유자·생성 도구·버전·날짜·약관 URL과 시행일·원본 SHA-256·수정 내역·상업 방송·개작·재배포·필요한 고지·확인 수준을 표로 남긴다. 생성 서비스의 출력물 권리와 법적 독점 저작권을 구분한다. 작성자 전달 기록과 직접 검증한 파일도 구분한다. 코드와 캐릭터 정책을 분리하고 외부 구성품의 권리를 보존한다.

```sh
python scripts/evidence.py sha256 input.png
python scripts/evidence.py sha256 model.task --expect EXPECTED_HEX
# 아래 명령은 대상 npm 프로젝트에서 실행
npm sbom --sbom-format cyclonedx > SBOM.json
# 스킬 폴더로 돌아온 후 대상 파일의 실제 경로를 지정
python scripts/evidence.py sbom path/to/SBOM.json
```

잠금 파일과 설치 트리를 대조한다. 설치 스크립트를 실행하기 전에 검토한다. SBOM 점검기는 CycloneDX components와 중첩 components의 라이선스 표기 누락을 역순 순회 번호로 알려준다. 식별자 유효성·법적 호환성·도구 외부 파일의 완전성을 판정하지 않는다. 모델, 텍스처, 원화, 폰트, 아이콘, 네이티브 바이너리, SDK의 JS·WASM, 제작·QA 도구를 별도 목록과 대조한다.

- MediaPipe의 [공식 안내](https://ai.google.dev/edge/mediapipe/solutions/vision/face_landmarker)에서 실제 버전의 모델 카드와 배포 경로를 확인한다. SDK와 가중치의 조건을 각각 조사한다. 번들과 얼굴 검출·랜드마크·표정·메타데이터를 해시하고 외부 제공 해시와 직접 계산한 내부 해시를 구분한다.
- 설치된 LICENSE와 NOTICE를 보존한다. MIT 고지, Apache 전문·수정 표시, MPL 적용 파일의 대응 소스, 일부 BSD 광고 문구, AGPL 코드 통합·서비스 제공 시 소스 의무를 확인한다. 바이너리 문자열은 조사 단서다. 실제 포함 여부는 빌드 맵·대응 소스로 확인한다. 개인 사용, 영상 수익화, 소프트웨어·모델 파일 배포별로 따로 판정한다.
- 외부 캐릭터, SDK Core, 제3자 예제와 폰트가 HTML·아틀라스에 내장됐는지도 살핀다. 미확인 자료는 배포 보류한다.

## C2PA

원본 사본을 외부에 업로드하지 않는다. 신뢰할 수 있는 [공식 c2patool](https://github.com/contentauth/c2pa-rs) 설치본의 버전과 도움말을 확인한다. 네트워크가 차단된 환경에서 원본과 함께 전달된 사이드카만 사용하고 원격 매니페스트 자동 조회를 허용하지 않는다.

```sh
c2patool --version
c2patool --help
c2patool input.png > private-report.json
python scripts/evidence.py c2pa private-report.json
```

해당 버전의 JSON 기본 출력과 신뢰 목록 옵션을 확인한 뒤 적용한다. 도구 오류·빈 파일·알 수 없는 형식이면 미확인으로 둔다. 서명 유효성, 체인과 신뢰 앵커, 타임스탬프, 활성 매니페스트와 입력의 데이터 바인딩, 재료 이력, 취소 상태를 각각 검토한다. 오프라인에서 상태 확인이 불가능하면 별도 표시한다. 전체 파일 SHA-256은 C2PA의 제외 영역을 고려한 데이터 해시와 직접 비교할 수 없다. 서명이 없다고 변조로 단정하지 않는다.

evidence.py는 JSON의 활성 항목과 상태·실패 항목을 보수적으로 선별한다. hold는 재검토, manual_review는 수동 심사 대기다. 종료 코드 0도 서명 검증 완료를 뜻하지 않는다. 실서명 검증은 별도 도구가 수행한다. 인증서·신원·원본 경로가 담길 수 있는 상세 보고서는 공유하지 않는다.

## 통신 경계

서버는 127.0.0.1에만 바인딩한다. 정적 파일 허용 목록, Host·Origin 검사, 제어 토큰, 요청량 제한을 둔다. 예시 헤더의 포트는 실제 포트로 변경한다.

```text
Content-Security-Policy: default-src 'self'; connect-src 'self' ws://127.0.0.1:3210; script-src 'self' 'wasm-unsafe-eval'; worker-src 'self' blob:; media-src 'self' blob:; object-src 'none'; frame-ancestors 'none'
```

외부 모델·폰트·분석 스크립트를 로드하지 않는다. 영상·오디오·원시 랜드마크를 기록하거나 외부로 전달하지 않는다. SDK 지표 생성과 전송 차단은 구분한다. 동의 전에는 SDK를 로드하지 않는다. 비활성화 옵션이 없으면 문서화하고 외부 전송이 금지된 경우 차단된 환경에서만 사용한다.

python scripts/network.py 3210 --chromium /usr/bin/chromium --seconds 65 로 신뢰하는 로컬 앱을 관찰한다. Playwright 1.48 이상과 Chromium이 필요하다. --click '#input' --click '#camera'처럼 순서대로 지정할 수 있다. Chromium의 가짜 카메라·마이크 권한은 자동 허용한다. 실제 센서 입력은 사용하지 않으며, 앱 자체의 동의 UI는 사용자가 지정한 선택자를 누르는 경우에만 조작한다. 앱별 합성 시험에서 동의 절차와 센서 모의 동작을 각각 확인한다. 시간은 SDK 전송 주기보다 길게 잡는다. 기본 실행만으로 센서가 켜졌다고 추정하지 않는다.

csp_blocks는 페이지 자체 차단 횟수다. http_guard와 ws_guard는 시험 도구가 대신 막은 요청이므로 1건이라도 있으면 실패다. 마지막 별도 대조 요청도 CSP로 거부되어야 한다. 이 검사는 신뢰하는 로컬 앱의 브라우저 페이지를 관찰하는 도구이며 강제 격리, OS 방화벽이나 패킷 감사 기능이 없다. WebRTC, 브라우저 자체 통신, 다른 프로세스까지 검증하려면 별도 격리된 시험 환경을 사용한다.
