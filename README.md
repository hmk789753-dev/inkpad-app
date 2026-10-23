# 필기 노트

펜·연필·색연필·붓으로 쓰고 그리는 노트 앱이에요. 폴더 정리, 만화 칸·스토리보드 종이, 글상자, 드로잉 참고 자료(360° 회전)를 지원해요.

이 폴더는 **claude.ai 없이 혼자 돌아가는 버전**이에요. 앱스토어 출시 준비 1단계예요.

- 글꼴 8종과 PDF 라이브러리가 폴더 안에 들어 있어서 인터넷 없이도 돼요.
- 한 번 열면 기기에 저장돼서 오프라인에서도 열려요(서비스 워커).
- 홈 화면에 추가하면 앱처럼 열려요(웹 앱 매니페스트).

## 실행하기

브라우저에서 `index.html`을 파일로 바로 열어도 되지만, 오프라인 기능은 웹 서버로 열어야 동작해요.

```bash
# 이 폴더에서
python3 -m http.server 8080
# 또는
npx serve .
```

그다음 브라우저에서 http://localhost:8080 을 열면 돼요.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 앱 전체(화면, 그리기, 저장) |
| `fonts.css`, `fonts/` | 글꼴 8종 (필요한 글자만 나눠 받는 파일들) |
| `vendor/jspdf.umd.min.js` | PDF 내보내기 라이브러리 (jsPDF 2.5.1) |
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

저장되는 노트에는 `schema` 번호가 붙어요(지금 2). 나중에 저장 형식을 바꿀 때 예전 노트를 안전하게 변환하는 데 써요.

## 라이선스

- 글꼴: Gowun Batang, Gowun Dodum, IBM Plex Sans KR, IBM Plex Mono, Nanum Pen Script, Gaegu, Jua, Black Han Sans — 모두 SIL Open Font License 1.1 (`licenses/OFL-*.txt`)
- jsPDF — MIT (`licenses/jsPDF-LICENSE.txt`)
