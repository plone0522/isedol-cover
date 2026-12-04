# 이세돌 커버곡 복구 실황

컴퓨터를 꺼 둬도 GitHub가 30분마다 유튜브에서 커버곡 공개 여부를 확인하고,
결과를 웹페이지(폰에서도 열림)로 보여줍니다. 비용은 들지 않습니다.

## 파일 구성
- `docs/index.html` — 실황 페이지
- `docs/covers.json` — 커버곡 목록 (나무위키 기준 163개 영상). 곡을 추가·수정하려면 여기를 고치면 됩니다.
- `docs/status.json` — 확인 결과 (자동으로 만들어지고 갱신됨)
- `check.py` — 유튜브 확인 프로그램
- `.github/workflows/check.yml` — 30분마다 check.py를 실행하는 설정

## 설치 (한 번만, 10분 정도)
1. github.com 가입 후 로그인
2. 오른쪽 위 `+` → **New repository** → 이름 예: `isedol-cover` → **Public** 선택 → Create repository
3. 새 저장소 화면에서 **uploading an existing file** 클릭 → 압축을 푼 폴더 안의 `docs` 폴더와 `check.py`, `README.md`를 끌어다 놓기 → **Commit changes**
4. 자동 실행 설정 파일 만들기: **Add file → Create new file**
   - 파일 이름 칸에 `.github/workflows/check.yml` 입력 (슬래시를 치면 폴더가 자동으로 생겨요)
   - 내용 칸에 `check.yml` 파일 내용을 그대로 붙여넣기 → **Commit changes**
   - (`.github` 폴더는 맥·윈도우에서 숨김 폴더라 끌어다 놓기로는 안 올라갈 수 있어서 이렇게 만듭니다)
5. **Settings → Pages** → Source: **Deploy from a branch** → Branch: `main`, 폴더: `/docs` → Save
6. **Actions** 탭 → (안내가 나오면 활성화 버튼 클릭) → 왼쪽 **커버곡 상태 확인** → **Run workflow** → 1~2분 기다리기
7. 페이지 주소: `https://내아이디.github.io/isedol-cover/` (Settings → Pages 위쪽에 표시됨)

첫 실행은 ‘기준선’입니다. 이때 이미 공개된 곡은 ‘첫 확인 때 이미 공개’로 표시되고,
그 다음 실행부터 비공개 → 공개로 바뀐 곡이 ‘복구’로 실황 로그에 올라옵니다.

## 선택: 유튜브 API 키
키 없이도 동작합니다. 확인이 자주 실패하면(로그에 ‘판단 불가’ 숫자가 큼)
Settings → Secrets and variables → Actions → **New repository secret** →
이름 `YOUTUBE_API_KEY`, 값에 키를 넣으세요.

## 참고
- GitHub 예약 실행은 몇 분씩 늦을 때가 있습니다.
- 저장소에 60일간 변화가 없으면 GitHub가 예약 실행을 멈추는데, 결과가 30분마다 저장되므로 보통은 해당되지 않습니다. 멈추면 Actions 탭에서 다시 켜면 됩니다.
