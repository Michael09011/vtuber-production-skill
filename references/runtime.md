# 추적·렌더링·방송

## 입력 어댑터

1. 동의 이후에만 설치된 MediaPipe Tasks Vision의 FilesetResolver.forVisionTasks(로컬 WASM 경로)와 FaceLandmarker.createFromOptions를 호출한다. 무결성을 확인한 로컬 modelAssetPath, runningMode VIDEO, numFaces 1, outputFaceBlendshapes와 outputFacialTransformationMatrixes를 설정한다. 공식 API는 설치 버전의 타입 정의와 대조한다.
2. 비디오 프레임이 바뀔 때 단조 증가하는 밀리초 시각으로 detectForVideo를 한 번 호출한다. 결과가 비면 잠시 유지 후 중립으로 감쇠한다. faceBlendshapes[0].categories를 categoryName → score로 바꿔 scripts/rig.py의 eyes에 매핑한다. 눈 감기와 좌우 시선 자료는 따로 보존한다. 같은 시선 축으로 부호를 맞춘 뒤 눈을 감은 쪽의 기여를 낮춘다.
3. 정면 약 1초 동안 유효한 시료의 중앙값을 중립으로 잡는다. 회전 행렬의 배치와 좌표계를 세 축 단독 테스트로 확인하고 기준 회전의 역행렬을 적용한다. 좌우 반전은 미리보기 또는 어댑터 한 곳에서 한다. 배우 기준 한쪽 눈을 감고 같은 쪽만 반응하는지 확인한다.
4. smooth는 시간 기반 저역 통과 필터다. 눈꺼풀 26 Hz, 입 14 Hz, 머리 1.5~5 Hz부터 조절한다. 표정 데이터와 jawOpen, 마이크 입력의 우선순위를 명시한다. 눈 깜빡임에 머리용 필터를 쓰면 빠른 신호가 사라진다.
5. 종료 시 각 MediaStreamTrack.stop(), detector.close(), 생성한 오디오 컨텍스트와 객체 URL 해제를 수행한다. 추적 재시작과 권한 거부도 시험한다.

## 렌더링과 계측

렌더러 인터페이스는 load → update(pose, dt) → draw(view) → dispose로 나눈다. 자체 WebGL과 공식 Cubism은 독립 백엔드로 둔다. 공식 SDK와 라이선스 및 유효한 모델이 없으면 해당 경로를 명시적으로 비활성화한다.

WebGL의 인덱스·UV·영향도와 텍스처는 미리 올리고 움직이는 버퍼만 갱신한다. GPU 읽기는 검사 프레임으로 제한한다. 추적과 화면 갱신 주기를 분리하고 지연되면 오래된 입력을 버린다. 제어기와 OBS가 동일한 포즈를 사용하도록 로컬 소켓에 허용된 유한 숫자만 보낸다. 호스트·오리진·메시지 크기를 검사하고 외부 제어는 꺼 둔다.

OBS 브라우저 소스는 투명 캔버스, CSS 배경 없음, 알파 0으로 클리어한다. 초록 배경도 별도 시험한다. 뷰포트 변경 시 종횡비와 자르기 위치를 고정한다. 실제 OBS와 브라우저 단독 시험을 구분한다.

5초 예열 후 최소 60초의 프레임 간격 중앙값과 p95, 해상도·DPR·GPU·동시 탭 수를 기록한다. 60fps 예산은 약 16.7ms다. CPU의 추적 비용, GPU의 채우기 비용을 따로 측정한다. 저사양에서는 DPR·출력 크기·추적 빈도를 순서대로 낮춘 후 얼굴 격자 감소를 검토한다. 오프라인 동영상의 인코딩 fps는 실시간 처리량이 아니다.
