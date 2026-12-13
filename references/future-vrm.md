# 향후 확장 전용 · Blender와 VRM 1.0

현재 제공 범위는 설계와 검토 절차다. 3D 메시·본·셰이더·VRM 내보내기, 프로그램 간 호환성은 구현 또는 검증하지 않았다.

1. 원본 디자인 허용 범위와 보이지 않는 면의 승인 자료를 확보한다. Blender 및 VRM 내보내기 도구, 애드온과 개별 소재의 상업 이용·수정·동봉 조건을 구분한다. 자체 제작을 우선하고 비상업·불명 소재를 제외한다.
2. 입력 인터페이스는 시간·정규화 시선·머리 회전·좌우 눈·모음·감정으로 유지한다. 향후 별도 3D 어댑터에서 Humanoid, Expressions, LookAt 및 SpringBone으로 매핑한다. 2D 리그를 자동 변환할 수 있다고 가정하지 않는다.
3. [VRM 공개 약관](https://vrm.dev/licenses/1.0/)과 [사양](https://github.com/vrm-c/vrm-specification)을 대조한다. authors, licenseUrl, avatarPermission, commercialUsage, creditNotation, allowRedistribution, modification, thirdPartyLicenses를 검토한다. onlyAuthor는 계약상 소유자와 저자가 다를 수 있다. personalNonProfit은 수령자에 대한 설정이다. 소유자의 수익화 권한을 별도 확인한다. 표준 약관과 배타적 정책이 충돌하면 파일을 비공개로 둔다.
4. 향후 내보낸 GLB의 VRMC_vrm.meta와 실제 권리표를 재대조한다. 두 뷰어에서 축·스케일, 눈 감기와 모음 혼합, 관통, 중립 복귀를 시험한 뒤에만 지원으로 표시한다.

## ARKit 얼굴 추적 (향후 작업)

- iPhone 입력은 별도 선택형 어댑터로 둔다. 사용자 동의를 얻은 뒤 호환
  앱과 기기가 제공하는 표정 계수·좌표계·전송 방식을 실제 문서로 확인한다.
- 좌우 윙크·턱·시선·중립 자세를 합성 패킷으로 먼저 검사한다. 실기기 확인
  시 추적 유실과 재연결을 검증하며 영상·오디오나 원시 기록은 기본 저장하지 않는다.
- 기기·수신 도구·VRM 뷰어를 명시하고, 실측 전에는 호환이나 지연 목표를 보장하지 않는다.
