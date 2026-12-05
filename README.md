# LATTICE-C2 Tactical Rescue Commander (`rescue-commander`)

## 1. 지금 바로 실행 (로봇 연결 전 MOCK 리허설)

압축을 푼 폴더에서 터미널에 아래 한 줄만 치면 됩니다:

```bash
chmod +x run.sh && ./run.sh
```

또는 직접 실행:

```bash
source ~/dream-env/bin/activate
pip install -r requirements.txt
MOCK_MODE=true uvicorn rescue_server:app --host 127.0.0.1 --port 8095 --reload
```

브라우저에서 **`http://127.0.0.1:8095/`** 를 열면 전술 C2 화면이 바로 뜹니다. (`dreamcli setup`이 쓰는 8092 포트와 안 겹치도록 **8095 포트**를 씁니다!)

## 2. 나중에 로봇팔(reBot B601-RS) 연결했을 때

1. `ls /dev/cu.usb*`로 포트 확인 후 `~/my_robot/my_robot.yaml` (또는 `~/.dreamlabs/station.yaml`) 저장
2. `dreamcli robot run --config ~/my_robot/my_robot.yaml --task "Pick up the white bear" --dry-run --view`로 카메라·관절 1회 확인
3. 화면 우상단의 **`MOCK SIM`** 버튼을 클릭해 **`LIVE ROBOT`**으로 전환!
4. 이제 지도에서 생존자 옆에 **점(핀)을 찍고 `🎯 이 지점 생존자 구출`** 또는 음성 명령을 내리면 실제 `dreamcli robot run`이 실행됩니다.

- 비상 정지: 키보드 `Esc` 또는 우상단 빨간 `⛔ E-STOP` 버튼 (실행 중인 `dreamcli` 프로세스를 즉시 중단합니다)
- 선택 옵션: `export GEMINI_API_KEY="본인_키"`를 넣고 실행하면 Gemini 4 Neon 자연어 파서도 함께 활성화됩니다.
