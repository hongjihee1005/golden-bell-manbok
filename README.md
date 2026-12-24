# 만복이네 떡집 독서골든벨

초등 교실에서 학생들이 각자 기기로 접속해 푸는 실시간 퀴즈입니다. (김리리 글 「만복이네 떡집」 문제 50개)

- 선생님: 주소에 들어가 **선생님 방 만들기** → 방 번호 6자리와 QR 코드가 나옵니다.
- 학생: 같은 주소(또는 QR)로 들어가 방 번호, 이름, 떡 캐릭터를 고르고 들어옵니다.
- 문제와 정답 목록: [questions.md](questions.md)

서버 없이 선생님 브라우저가 방장이 되어 PeerJS(WebRTC)로 학생과 연결됩니다. 수업 중에는 선생님 화면을 닫지 마세요.

`src/`는 원본 코드입니다(문제는 `src/questions.js`).

## 기호 3번 안석뽕 독서골든벨 (`seokppong/`)

진형민 글 「기호 3번 안석뽕」 문제 50개(초안). 원본 `seokppong/src/`(문제 `questions.js`), 빌드 `GBDEPS=… node seokppong/src/build.js`. 문제와 정답: [seokppong/questions.md](seokppong/questions.md)

## 한밤중 달빛 식당 독서골든벨 (`moonlight/`)

이분희 글 「한밤중 달빛 식당」 문제 50개(초안). 원본 `moonlight/src/`(문제 `questions.js`), 빌드 `GBDEPS=… node moonlight/src/build.js`. 문제와 정답: [moonlight/questions.md](moonlight/questions.md)

## 잘못 뽑은 반장 독서골든벨 (`wrongleader/`)

이은재 글 「잘못 뽑은 반장」 문제 50개(초안). 원본 `wrongleader/src/`(문제 `questions.js`), 빌드 `GBDEPS=… node wrongleader/src/build.js`. 문제와 정답: [wrongleader/questions.md](wrongleader/questions.md)
