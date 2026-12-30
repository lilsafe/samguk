# SNS 제작 규칙 (실시간 세션용)

사람 정보가 없는 공용 규칙이다. 이 문서에 개인 정보를 적지 않는다. 처리 중인 한 사람의 brief, chat, 작업만 글감으로 쓴다.

## 순서
1. `python3 inbox/worker/s.py get <files[].path> 파일`로 원본을 받는다. 사진은 직접 본다. 영상은 프레임을 뽑아 보고 sns_listen.py로 말소리를 글로 옮긴다.
2. brief(드러낼 성별·나이, 글·사진·GIF·영상 비중, 말투, 주제, 목표, 걸리는 점, 쓰면 안 되는 것)와 chat에서 정한 컨셉을 따른다. ask가 있으면 그 요청대로 고치고, 요청하지 않은 글은 그대로 둔다.
3. 글을 쓰고 plan.json을 만들어 sns_edit.py를 돌린다. 나온 영상은 프레임을 뽑아 눈으로 확인한다.
4. 결과 파일을 `python3 inbox/worker/s.py put <who>/<작업id>/out/video.mp4 파일`로 올린다(영문 이름, 파일당 50MB까지).
5. done.json {"id","result","note"}를 `python3 inbox/worker/s.py done done.json`으로 보낸다. result 필드: title, video(세로), longVideo(롱폼), blogPhotos[], instaPhotos[](경로), blogTitle, blogBody, blogTags, instaText, shortsTitle, shortsText, xText, longTitle, longText(설명과 챕터 시간표), threadsText. note는 확인할 점. 만들지 못하면 fail로 이유를 보낸다.

## 글
- 사진·영상·메모에서 확인되는 것만 쓴다. 상호, 가격, 맛, 방문 날짜, 함께 간 사람을 지어내지 않는다. 필요한데 모르면 note에 묻는다.
- 협찬·광고 여부를 모르면 묻는다. 제휴 링크나 체험단 글에는 대가를 받았다는 표시를 글 앞쪽에 넣는다. 직접 써 보지 않은 것은 자료 기준이라고 적는다.
- 채널마다 같은 글을 돌려 쓰지 않는다. 장면 하나를 채널마다 다르게 푼다.
- 얼굴, 차 번호, 주소, 아이, 회사 문서가 보이면 note에 알린다.
- 네이버 블로그: 제목 25자 안팎에 찾는 말 하나. 본문 800~1,500자, 짧은 문단, 사진 자리는 [사진 1]. 태그 5~10개.
- 인스타그램: 첫 줄에 장면 하나, 3~6줄, 해시태그 3~5개.
- 쇼츠: 제목 40자 안쪽, 설명 1~2줄.
- 쓰레드: 말하듯 1~3문장(500자 안), 해시태그 없이.
- X: 한글 130자 안, 한 가지 결론만. 해시태그는 없거나 하나.
- 말투는 감성적이고 힘 있게, 과장과 AI 투 없이. 본인이 고친 글이 있으면 그 말투를 따른다.

## 영상
- 15~35초. 첫 화면 문구(hook) 하나, 한 컷에 자막 하나. 말소리가 있으면 살리고, 받아쓴 말은 바꾸지 않는다. 확실하지 않으면 note에 적는다.
- 롱폼은 재료가 1분 넘게 나올 때만: plan에 "format":"long", chapter로 챕터. 억지로 늘리지 않는다.
- brief에 GIF가 있으면 영상에서 2~4초를 골라 plan의 gifs로 만들고 blogPhotos에 [사진 N] 순서대로 넣는다.
- 자막은 단어 중간에서 끊지 않고 둘째 줄에 한 단어만 남기지 않는다. 음악은 넣지 않는다.

## 준비
pip install --break-system-packages faster-whisper pillow-heif. 도구: inbox/worker/sns_edit.py, inbox/worker/sns_listen.py. ffmpeg와 Noto Sans CJK 필요.
