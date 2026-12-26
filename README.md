# Doodle · 필기 노트

펜·연필·색연필·붓으로 쓰고 그리는 **웹 노트 앱**이에요. 설치 없이 브라우저에서 바로 열리고, 한 번 열면 오프라인에서도 동작해요.

**▶ 바로 써 보기: https://hmk789753-dev.github.io/inkpad-app/**

<p>
  <a href="https://hmk789753-dev.github.io/inkpad-app/"><img src="docs/qr.png" width="180" alt="Doodle 앱으로 연결되는 QR 코드"></a><br>
  <sub>휴대폰·태블릿 카메라로 QR 코드를 비추면 앱이 열려요.</sub>
</p>

## 화면

| 필기·그리기 | 드로잉 참고 자료 |
|---|---|
| ![노트에 펜으로 그림을 그린 화면](docs/screenshot-note.png) | ![동작별 마네킹 목록이 열린 화면](docs/screenshot-reference.png) |

## 주요 기능

- **쓰기·그리기:** 펜·연필·색연필·붓·형광펜·지우개, 필압, 도형 자동 보정(펜을 멈추면 직선·원·사각형), 자
- **편집:** 올가미로 골라 옮기기·크기·색·복사·붙여넣기, 글상자(글꼴 8종·크기·색·말풍선), 사진, 실행 취소
- **쪽:** 쪽 목록에서 넣기·복제·옮기기·지우기, 쪽마다 다른 무늬, PDF·사진을 불러와 그 위에 필기
- **종이:** 줄·모눈·점·코넬·오선지 등과 4컷·6컷·만화 칸·스토리보드·영상 콘티, 종이 색, A3~B6·레터·무한 크기
- **정리:** 폴더, 검색, 휴지통(30일), 백업 파일
- **드로잉 참고 자료:** 동작·표정·형태·가이드를 360° 돌려 보고 밑그림으로 깔기
- **내보내기:** 이미지, 쪽마다 한 장씩 PDF, 텍스트

## 기술

| 구분 | 사용한 것 |
|---|---|
| 언어 | HTML, CSS, JavaScript (프레임워크 없이) |
| 그리기 | Canvas 2D, Pointer Events (필압, `getCoalescedEvents`) |
| 저장 | IndexedDB |
| 오프라인·설치 | Service Worker, 웹 앱 매니페스트 (PWA) |
| PDF | jsPDF(내보내기), pdf.js(불러오기) |
| 빌드·배포 | Python 빌드 스크립트, GitHub Pages |

### 구현에서 신경 쓴 부분

- **캔버스 분리:** 배경(종이 무늬), 확정된 필기, 지금 긋는 선을 서로 다른 캔버스에 그려요.
- **참고 자료를 코드로 생성:** 관절 마네킹과 입체 도형을 이미지 파일 없이 코드로 그려서 돌려 볼 수 있어요.
- **외부 연결 없는 단독 실행:** 빌드할 때 글꼴과 라이브러리를 폴더 안의 파일로 바꾸고, 외부 링크가 남으면 빌드가 실패해요.

## 실행하기

브라우저에서 `index.html`을 파일로 바로 열어도 되지만, 오프라인 기능은 웹 서버로 열어야 동작해요.

```bash
# 이 폴더에서
python3 -m http.server 8080
# 또는
npx serve .
```

그다음 브라우저에서 http://localhost:8080 을 열면 돼요.

## 고치는 곳

앱은 **`src/app.html` 한 파일만** 고쳐요. 이 파일은 claude.ai 아티팩트로도 그대로 돌아가요.
고친 뒤에는 단독 버전을 다시 만들어요.

```bash
python3 tools/build.py   # src/app.html → index.html
```

`index.html`은 이 명령이 만드는 파일이라 직접 고치지 않아요.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `src/app.html` | 앱 원본 (여기만 고쳐요) |
| `tools/build.py` | 원본으로 `index.html`을 만드는 스크립트 |
| `index.html` | 단독 실행용 앱 (만들어지는 파일) |
| `fonts.css`, `fonts/` | 글꼴 8종 (필요한 글자만 나눠 받는 파일들) |
| `vendor/jspdf.umd.min.js` | PDF 내보내기 라이브러리 (jsPDF 2.5.1) |
| `vendor/pdf.min.js`, `vendor/pdf.worker.min.js` | PDF 불러오기 라이브러리 (pdf.js 3.11.174) |
| `sw.js` | 오프라인 지원 |
| `manifest.webmanifest`, `icons/` | 홈 화면 추가용 정보와 아이콘 (아이콘은 임시) |
| `licenses/` | 글꼴·라이브러리 라이선스 |

## 데이터는 어디에 저장되나요

지금은 **사용자 기기의 브라우저 저장소(IndexedDB)**에만 저장돼요. 다른 기기와 동기화되지 않고, 저장 공간이 부족하면 기기가 지울 수도 있어요. 노트 안 ⋯ 메뉴의 "전체 백업 저장"으로 파일 백업을 할 수 있어요.

서버를 붙이는 2단계에서는 `window.inkpadBackend`에 저장소를 연결하면 돼요. 앱 코드는 고치지 않아도 돼요.

```js
// index.html보다 먼저 실행되는 스크립트에서
window.inkpadBackend = async () => ({
  label: "내 계정에 자동 저장돼요",
  subscribe(onList, onError){ /* 노트 목록이 바뀔 때마다 onList(배열) */ },
  async load(id){ /* 노트 하나 (ink 포함) */ },
  async save(meta, inkChunks){ /* 노트 저장 */ },
  async patch(id, fields){ /* 일부 필드만 수정 */ },
  async remove(id){ /* 완전 삭제 */ },
  subscribeFolders(onList){ /* 폴더 목록 */ },
  async saveFolders(list){ /* 폴더 목록 저장 */ }
});
```

저장되는 노트에는 `schema` 번호가 붙어요(지금 2). 쪽 정보는 `pages` 배열에 들어가요. 나중에 저장 형식을 바꿀 때 예전 노트를 안전하게 변환하는 데 써요.

## 라이선스

- 글꼴: Gowun Batang, Gowun Dodum, IBM Plex Sans KR, IBM Plex Mono, Nanum Pen Script, Gaegu, Jua, Black Han Sans — 모두 SIL Open Font License 1.1 (`licenses/OFL-*.txt`)
- jsPDF — MIT (`licenses/jsPDF-LICENSE.txt`)
- pdf.js — Apache 2.0 (`licenses/pdfjs-LICENSE.txt`)
