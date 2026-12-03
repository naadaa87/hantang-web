# HANTANG 한탕 — Korea Sauna & Bath Guide

한탕 공식 홈페이지 정적 사이트입니다. 빌드 과정 없이 그대로 배포됩니다.

> **이 저장소가 원본입니다 (2026-11-20부터).** 예전에는 따로 둔 개발용 소스에서 사이트를 만들어 이 저장소에 덮어썼지만, 그 소스는 2026-11-08 백업(`한탕_다국어_개발용소스.zip`)까지만 남아 있고 이후 변경(회원·게시판, KPI, 온천 안내, 저널, 지점 사진·영상, 테마 페이지)은 이 저장소에만 있습니다. 옛 소스로 사이트 전체를 다시 만들어 덮어쓰지 마세요. 페이지는 이 저장소의 파일을 직접 고치거나 `tools/` 아래 도구(`tools/journal/build.py`, `tools/media/build.py`, `tools/cat/build.py`)로 고칩니다.

## 파일 구성

| 파일 | 역할 |
|---|---|
| `index.html` | 메인 페이지, 영어 (전체 스타일·스크립트 포함 단일 파일) |
| `ja/` `zh-hant/` `zh-hans/` `vi/` `th/` `ru/` | 언어별 메인 페이지 (일본어·중국어 번체·중국어 간체·베트남어·태국어·러시아어) |
| `guide/` | 가이드 글 14편과 목록 페이지 (`guide/first-visit/` 처럼 글마다 폴더 하나). 언어별은 `ja/guide/` … |
| `baths/` | 시설 목록 페이지. 위쪽은 직접 정리한 대표 시설 카드(서울·부산·전국 온천 등), 아래쪽은 전국 16개 시·도별 목욕장 목록(2026년 7월 통합된 전남광주통합특별시는 한 페이지)(`baths/seoul/`, `baths/busan/` …)과 1인·프라이빗 목욕탕 모음(`baths/private/`). 언어별은 `ja/baths/` … |
| `baths/popular/` | 한탕 인증(HANTANG Top Rated) 업장 모아보기. 평점·후기 기준을 넘은 곳만 |
| `baths/hot-springs/` | 온천마을·무료 족욕장 14곳 (관광공사 자료·사진) |
| `data/baths.json` | 메인 페이지 시설 카드용 공개 데이터 (서울·부산 대표 시설). 시설 목록에서 자동 생성 |
| `data/places.min.json` | 전국 검색·내 주변·업주 등록 화면이 쓰는 가벼운 전국 목록 (이름·지역·유형·좌표만, 주소·전화 없음) |
| `board/` | 커뮤니티 게시판(자유·질문·팁). 글 한 편은 `board/p/<번호>` 주소로 열리며, 서버가 제목·본문·댓글을 페이지 안에 넣어 보내 검색엔진이 읽을 수 있습니다. 언어별은 `ja/board/` … |
| `me/` | 로그인·회원가입·마이페이지(찜 목록, 내가 쓴 글, 비밀번호 변경, 탈퇴). 검색 제외 |
| `baths/p/<시설>/` | 대표 시설 84곳(직접 정리한 36곳 + 1인·프라이빗 48곳)의 상세 페이지와 후기. 언어별은 `ja/baths/p/…` |
| `terms/` `privacy/` | 이용약관·개인정보처리방침 (한국어 `ko/terms/`, 영어 `terms/`) |
| `assets/hc.js` `assets/hc.css` `assets/hc.*.json` | 회원·찜·후기·게시판 화면. 로그인한 적이 없는 방문자는 서버를 부르지 않습니다 |
| `.github/workflows/indexnow.yml` | 사이트가 바뀌면 바뀐 주소만 IndexNow 로 자동 알림 (아래 '검색엔진 등록' 참고) |
| `partner/` | 업주용 한국어 페이지 「우리 업장 등록하기」 (모든 페이지 바닥글에서 연결) |
| `admin/` | 업주 신청 검토·승인 화면 (Cloudflare Zero Trust Access 로 잠가야 함, 검색엔진 제외) |
| `admin/kpi/` | KPI 대시보드: 방문자·페이지·국가·유입 경로·지점별 조회와 클릭·회원 활동 (admin 과 같이 Access 로 잠김) |
| `assets/an.js` `functions/api/an.js` | 방문 통계 수집 (쿠키·IP 저장 없음, 날짜별 합계만 D1 에 저장) |
| `og/` | 페이지별·언어별 공유 미리보기 그림(1200×630). 메신저에 링크를 붙이면 그 언어 제목 그림이 뜸 |
| `icons/` `sw.js` `*/manifest.webmanifest` `offline/` | 앱처럼 홈 화면에 설치·오프라인 보기(PWA). 한 번 연 페이지와 찜 목록은 인터넷이 끊겨도 보임 |
| `_headers` | Cloudflare 응답 헤더: 언어 폴더별 Content-Language, 서비스 워커·매니페스트 캐시 끄기, 관리자 noindex |
| `indexnow-key.txt` | IndexNow 키 (Bing·Naver·Yandex 등에 새 페이지 알림용, 관리자 화면 버튼으로 전송) |
| `functions/` | Cloudflare Pages Functions: `/api/partner`(신청 접수), `/api/listings`(승인된 업주 정보), `/api/photo/…`(승인된 사진), `/api/auth/…`(가입·로그인), `/api/saved`(찜 동기화), `/api/comments`(후기·댓글), `/api/board`(게시판), `board/p/…`(게시글 페이지), `/api/admin/…`(검토·관리, Access 인증 필수) |
| `404.html` | 없는 주소 접속 시 페이지 (Cloudflare Pages가 자동 인식) |
| `favicon.svg` | 브라우저 탭 아이콘 (탕 심볼) |
| `og.png` | 카톡·SNS 공유 시 미리보기 이미지 (1200×630) |
| `robots.txt` | 검색엔진 수집 허용 설정 (`/tools/`·`/admin/`·`/api/`는 제외) |
| `tools/kto/` | 내부 도구: 한국관광공사 관광정보 API로 목욕·온천 시설 사진(공공누리)을 모으는 화면. 검색엔진에 노출되지 않음 |
| `journal/` | 매일 23시에 한 편씩 올리는 짧은 글(저널)과 목록 페이지. 언어별은 `ja/journal/` … (아래 '저널' 참고) |
| `tools/media/` | 지점 사진·영상 목록(`media.json`)과 페이지에 넣는 도구(`build.py`), 지점 일러스트 변환 도구(`illust.py`, `illust.json`). 검색엔진에 노출되지 않음 (아래 '지점 사진·영상' 참고) |
| `tools/seo/` | 검색·AI 답변 노출 도구(`build.py`): 가이드 검색 제목(`titles.json`), 지점·주변·지역 페이지 '자주 묻는 질문', 용어집(`glossary.json`), sitemap 이미지·날짜 (아래 '검색·AI 답변 노출' 참고) |
| `assets/illust/` | 지점 일러스트 WebP(가로 960·640·400). `tools/media/illust.py` 가 만듦 |
| `assets/mx.css` `assets/mx.js` | 지점 페이지의 사진 모아보기·크게 보기, 유튜브 영상 재생 |
| `tools/journal/` | 저널 원고(`posts/`), 생성기(`build.py`), 편집 규칙(`EDITORIAL.md`), 주제 목록(`calendar.json`). 검색엔진에 노출되지 않음 |
| `sitemap.xml` | 검색엔진용 사이트맵 (언어별 메인·가이드·저널·시설 목록 페이지와 `/play/` 포함) |
| `play/index.html` | 한탕 온라인 게임 본체 (단일 파일, hantang.kr/play) |
| `play/config.js` | 게임 온라인 설정. 비워 두면 오프라인으로 동작 |
| `play/preview.png` | 홈페이지 게임 소개 섹션·링크 공유용 미리보기 |
| `play/preview-*.png` | 언어별 페이지에 들어가는 게임 미리보기 (그 언어로 찍은 화면) |
| `play/vendor/supabase.js` | 게임 온라인 기능을 켰을 때만 불러오는 라이브러리 |
| `play/lang/*.js` | 게임 언어팩 (고른 언어 하나만 내려받음) |
| `play/fonts/*.woff2` | 일본어·중국어·태국어용 보조 글꼴과 라이선스 (해당 언어일 때만 내려받음) |

## 배포 순서 (GitHub 연동 → Cloudflare Pages)

1. **GitHub 저장소 만들기**
   - github.com → New repository → 이름 예: `hantang` → Public → Create
   - 이 폴더의 파일 전체를 업로드 (Add file → Upload files → 드래그)

2. **Cloudflare Pages 연결**
   - Cloudflare 대시보드 → Workers & Pages → Create → **Pages** → Connect to Git
   - 방금 만든 저장소 선택
   - 설정값: Framework preset **None** / Build command **비워두기** / Build output directory **`/`**
   - Save and Deploy → 1~2분 뒤 `프로젝트명.pages.dev` 주소 발급

3. **이후 수정·업데이트**
   - GitHub에서 파일을 수정해 커밋하면 Cloudflare가 자동으로 재배포합니다. 별도 조작이 필요 없습니다.
   - (참고) GitHub 없이 Workers & Pages → Upload assets로 zip 직접 업로드하는 방식도 가능하지만, 자동 배포가 안 되므로 이번에는 Git 연동을 권합니다.

4. **도메인 연결 (선택)**
   - Pages 프로젝트 → Custom domains → 도메인 입력 (예: `hantang.kr`)
   - 도메인 네임서버를 Cloudflare로 옮겨두면 인증서까지 자동 처리됩니다.

## 배포 전·후 수정 포인트

- **도메인 주소**: 모든 페이지의 canonical·hreflang·og:url·og:image, `sitemap.xml`, `robots.txt`, RSS, 공유 그림 속 주소가 `https://hantang.kr/` 기준입니다. 주소는 개발용 소스 `site/build_site.py`의 `BASE` 한 곳에서 정하고 다시 빌드하면 전체가 바뀝니다. 예전 주소(`hantang-web.pages.dev`)나 `www.hantang.kr`로 들어오면, hantang.kr이 실제로 응답할 때만 같은 경로의 hantang.kr로 옮겨 줍니다(각 페이지 머리의 작은 스크립트). 미리보기 배포 주소(`<해시>.hantang-web.pages.dev`)에는 검색 제외(noindex) 헤더가 붙습니다.
- **시설 정보**: 메인 페이지 카드(`data/baths.json`)와 시설 목록(`baths/`)은 개발용 소스의 `site/data/directory.json` 한 파일에서 만들어집니다. 지금 실린 시설은 모두 시설 공식 안내·언론·여행 플랫폼 자료로 정리한 것이고, 카드마다 "공식 정보 기준 · 현장 확인 예정"과 확인 시점(연-월)이 표시됩니다. 현장 실사를 마친 시설은 `verified`를 `true`로 바꾸면 "현장 확인 완료"로 바뀝니다. 공개 파일에는 전화번호·조사자·메모·청결 점수·제휴 의향을 넣지 않습니다. 실사 대시보드의 `publish_to_web.py`로 `data/baths.json`을 내보내면 메인 카드가 실사 데이터로 바뀌지만 시설 목록 페이지(`baths/`)는 그대로이니, 실사 결과는 `directory.json`에도 같이 반영하는 편이 좋습니다. 문을 닫은 곳(드래곤힐스파, 서울역 실로암사우나, 이태원랜드 등)은 목록에서 빼고 가이드 글에만 "폐업"으로 적었습니다.
- **전국 목욕장 목록**: 행정안전부 「생활 목욕장업」 인허가 공공데이터(data.go.kr, 이용허락 제한 없음)에서 '영업' 상태인 곳만 골라 만들었습니다. 2026-10-31 기준 5,744곳 중 헬스장 부속 샤워 시설·회원 전용 시설 108곳과 폐업이 확인된 2곳을 빼고 5,634곳, 여기에 피부미용업으로 신고한 세신샵·한증막·효소찜질 6곳을 더해 5,640곳이 실려 있습니다. 시·군·구, 유형(목욕탕·찜질방·한증막 등), 1인·온천·해수·24시간 같은 특징으로 거르고, '내 주변' 버튼으로 가까운 순서로 볼 수 있습니다. 인허가 자료라 실제로는 문을 닫았거나 이름이 바뀐 곳이 섞여 있을 수 있고, 페이지에도 그렇게 안내합니다. 전화번호는 원자료에 있어도 싣지 않습니다. 각 시설에는 네이버 지도·카카오맵 검색 링크가 붙어 있어 방문자가 그쪽에서 사진과 후기를 볼 수 있습니다. 목록은 개발용 소스의 `site/data/build_index.py`로 다시 만듭니다.
- **시설 사진**: 저작권 문제가 없는 사진만 씁니다. 한국관광공사 관광정보의 공공누리 제1·3유형 사진과 위키미디어 공용의 자유 이용 사진(CC0·CC BY 등)이고, 사진마다 출처를 표시합니다. 네이버 플레이스·카카오맵·블로그·인스타그램 사진은 올린 사람에게 저작권이 있고 약관상 퍼 오는 것도 금지돼 있어 쓰지 않습니다. 관광공사 사진은 `tools/kto/` 화면에 공공데이터포털에서 받은 인증키를 넣고 수집을 누르면 모입니다. 키는 그 화면 안에서만 쓰이고 저장되지 않습니다. 2026년 10월 31일 수집분(관광공사 등록 시설 197곳)에서 이름과 위치(800 m 이내)가 맞는 98곳의 대표사진을 전국 목록과 시설 카드에 붙였습니다. 관광지구·족욕장·공원처럼 특정 목욕장이 아닌 항목과 이름만 비슷한 다른 시설은 뺐습니다. 사진은 관광공사 서버의 원본을 그대로 불러오며(복사·편집 없음), 지역 페이지 아래에 공공누리 유형별로 출처를 적었습니다. 시설 주인에게 직접 사진을 받아 쓰는 경우에는 사용 허락을 글로 받아 두세요.
- **가이드 글**: 개발용 소스의 `site/guides/en/*.md`(영어 원문)와 `i18n/out/<언어>/guides/*.md`(번역)에서 만들어집니다. 글마다 끝에 출처 목록이 붙어 있고, 요금·시간은 확인 시점을 함께 적었습니다. 글을 고칠 때는 `site/guides/WRITING.md`의 작성 규칙을 따르고 생성기로 페이지를 다시 만듭니다.
- **이메일 폼**: PASS 웨이트리스트 폼은 현재 화면 데모입니다. 실제 수집은 [Formspree](https://formspree.io) 무료 플랜으로 form 태그에 action 주소만 넣으면 5분 내 연동됩니다.
- **문의 메일**: `hello@hantang.kr`로 적어두었습니다. 실제 사용할 주소로 교체하세요.
- **언어**: 영어(기본), 일본어, 중국어 번체, 중국어 간체, 베트남어, 태국어, 러시아어 7개 외국어와 한국어판입니다. 언어별 페이지는 `/ja/`, `/zh-hant/`, `/zh-hans/`, `/vi/`, `/th/`, `/ru/`, `/ko/` 에 있고, 같은 페이지가 있는 언어끼리 hreflang·canonical·사이트맵으로 서로 연결돼 있습니다. 영어 첫 화면에서는 방문자 브라우저 언어가 위 언어 중 하나면 맨 위에 그 언어 페이지 안내가 작게 뜹니다(자동 이동은 하지 않음).
- **한국어판 (/ko/)**: 외국어판의 번역이 아니라 한국어 독자(외국인을 데려가는 한국 사람, 외국인 손님을 받는 업주, 한국어를 읽는 외국인)를 위해 따로 만든 영역입니다. 한국어 첫 화면, 전국·지역·관광지 주변·인기·온천·1인 사우나 목록(한국어), 한국어 글 6편(외국인 손님 맞이 가이드, 7개 언어 안내문 인쇄, 지도 앱에 업장 알리기, 외국인 친구와 찜질방 가기, 찜질방·때밀이 외국어 표기, 전국 목욕탕 현황)이 있습니다. 글 원문은 개발용 소스 `site/guides/ko/*.md`, 안내문 문장은 `site/data/signs.json`입니다.
- **관광지·역 주변 (baths/near/)**: 명동·홍대·강남역·동대문·인사동·서울역·이태원·잠실·여의도·성수, 해운대·서면·남포동·광안리·부산역, 제주시·서귀포, 인천공항·경주·전주·대구·유성·강릉·속초·여수 25곳을 기준으로 인허가 좌표에서 가까운 목욕장을 거리순으로 보여 줍니다(8개 언어). 기준점·반경·소개 글은 `site/data/hubs.json`에서 고칩니다.
- **문구 수정 시 주의**: 언어별 페이지는 영어 페이지를 바탕으로 생성기가 만든 파일입니다. `index.html` 문구만 직접 고치면 다른 언어 페이지에는 반영되지 않으니, 문구를 바꿀 때는 개발용 소스(`한탕_다국어_개발용소스`, 저장소 밖 보관)의 생성기로 7개 페이지를 함께 다시 만드는 편이 안전합니다.

- **지도·길찾기**: 모든 시설에 구글 지도·네이버 지도·카카오맵 링크와 '길찾기·택시 카드' 버튼이 붙습니다. 택시 카드는 시설 이름과 주소를 큰 한글로 보여 주고 "기사님, 이 주소로 가 주세요"를 함께 띄우며, 주소 복사와 네이버·카카오(도보·대중교통)·구글(대중교통) 길찾기로 이어집니다. 지역 페이지에는 '지도' 보기가 있어 거른 결과를 지도 위에 점으로 보여 줍니다(Leaflet + OpenStreetMap, 방문자가 지도를 열 때만 불러옴). 방문자가 많아지면 OpenStreetMap 기본 타일 대신 유료 지도 타일(예: MapTiler) 키로 바꾸는 편이 좋습니다.
- **구글 지도 자료**: 구글 지도는 링크로만 씁니다. 구글 지도 플랫폼 약관은 장소 정보·평점을 긁어 오거나 저장하는 것을 금지하고(장소 ID만 보관 가능), 장소 API는 유료 키가 필요합니다. 한국에서는 2026년 2월 정부가 구글의 지도 데이터 반출을 조건부로 허가했지만, 2026년 8월 기준 도보·자동차 길안내는 아직 열리지 않았고 대중교통 길찾기만 됩니다. 그래서 길찾기 버튼은 네이버·카카오를 먼저 보여 줍니다.
- **무작위 순서**: 지역 목록, 사진 줄, 대표 시설 카드, 1인 목욕탕 카드, 인기 업장 카드는 페이지를 열 때마다 순서가 바뀝니다. 돈을 받고 위에 올리는 자리는 없고, 페이지에도 그렇게 적었습니다.
- **찜하기**: 시설마다 '♡ Save' 버튼이 있고, 찜한 곳은 시설 목록 첫 화면(`baths/#saved`)과 마이페이지에 모입니다. 로그인하지 않으면 방문자 기기 안(브라우저 저장소)에만 남고, 로그인하면 계정에 저장돼 휴대폰·노트북 어디서나 같은 목록이 보입니다(로그인 전에 찜한 것도 합쳐짐).
- **회원·후기·게시판**: 해외 여행자가 주 대상이라 가입에 이메일·전화번호를 받지 않습니다. 닉네임(어느 언어 글자든 가능)과 비밀번호만으로 가입하고, 가입 직후 한 번만 보여 주는 16자리 복구 코드로 비밀번호를 다시 정합니다. 비밀번호는 브라우저에서 한 번 더 늘린 값만 서버로 가고, 서버에는 그 값의 해시만 남습니다. 후기는 시설 목록의 '★ 후기' 단추, 시설 상세 페이지, 가이드 글 끝 댓글 칸에서 쓰고, 별점은 한 사람이 한 시설에 하나(다시 쓰면 바뀜)입니다. 게시판은 자유·질문·팁 세 갈래이고 글과 댓글 모두 닉네임 또는 '익명'으로 쓸 수 있습니다(익명은 글마다 익명1·익명2로 구분, 글쓴이 표시). 다른 언어로 쓴 글에는 '번역' 링크(구글 번역)가 붙어 어느 나라 사람이든 읽을 수 있습니다. 광고 글을 막으려고 가입 직후 하루는 링크를 1개까지만, 글·댓글은 시간당 횟수 제한, 신고 3건이면 자동 가림이 걸려 있습니다. 작성자가 단 별점은 검색 결과에 별로 표시되지 않도록 구조화 데이터에 넣지 않았습니다(구글 규정).
- **한탕 인증 뱃지 (HANTANG Top Rated)**: ① 구글 지도·카카오맵 평점 4.2 이상이면서 후기 500개 이상, 또는 ② 외국인이 쓰는 예약 사이트(Klook·Creatrip·Trazy·KKday·Tripadvisor) 평점 4.5 이상이면서 후기 100개 이상, 또는 ③ 네이버 방문자 리뷰 2,000개 이상이면서 다른 곳 평점 4.0 이상인 곳에 붙입니다. 영업 중이어야 하고, 돈을 받고 다는 뱃지가 아닙니다. 2026-10-31 조사에서 11곳이 기준을 넘었습니다(스파랜드 센텀시티, 클럽디 오아시스, 허심청, 아쿠아필드 하남·고양, 해운대온천센터, 산방산탄산온천, 세이안 연남, 더 설하, 세신샵 담다, 비단). 근거는 개발용 소스 `research/popularity/`와 `site/data/popular.json`에 있습니다. 후보 230곳 가운데 이번에 확인하지 못한 곳이 많아, 다음 조사 때 더 늘어날 수 있습니다. 네이버·카카오 페이지는 자동 수집이 막혀 있어 숫자를 가져오지 않았습니다.
- **세신샵**: 상호로 분명한 세신샵 40곳을 '기타 목욕장'에서 'Scrub shop' 유형으로 따로 묶었습니다(목욕장업 인허가 34곳 + 피부미용업 인허가 6곳). 미용업 인허가 자료(영업 중 19만여 곳)에는 '세신'이 들어간 상호가 몇 곳뿐이라, 상호로 분명한 곳만 넣었습니다. 1인 세신샵 조사 카드는 48곳입니다.
- **업주 등록 (partner/)**: 업주가 상호·주소·영업시간·요금·외국어 응대·타투 정책·시설·예약 방법·소개·사진(최대 5장, 사용 허락 동의)·담당자 연락처를 보내면 `/api/partner`가 Cloudflare KV에 저장합니다. 관리자가 `admin/`에서 내용을 고치고(영문 소개 추가 등) 승인하면, 해당 지역 페이지 위쪽 'Information from the owners' 칸과 인허가 목록의 같은 업장 옆에 바로 나타납니다(다시 빌드할 필요 없음). 담당자 이름·연락처·사업자번호는 공개되지 않습니다. 같은 곳에서 한 시간에 5번까지만 보낼 수 있고, 자동 등록 방지용 빈칸과 최소 작성 시간 확인이 들어 있습니다. 아래 '업주 등록 기능 설정'을 마쳐야 접수가 시작됩니다.

- **공유하기**: 모든 페이지 머리의 'Share' 버튼과 오른쪽 아래 'Help' 버튼에서 엽니다. 휴대폰에서는 기기 기본 공유(카카오톡·Zalo·Max·iMessage 등 설치된 앱 전부)가 먼저 나오고, 언어별로 많이 쓰는 앱 버튼이 이어집니다. 영어 WhatsApp·Facebook·Messenger·X·Reddit·Threads·Telegram / 일본어 LINE·X·Instagram(복사)·Facebook·はてな / 중국어 번체 LINE·Facebook·Threads·WhatsApp / 중국어 간체 위챗(QR 코드)·샤오홍슈(복사+QR)·웨이보 / 베트남어 Zalo(복사+QR)·Facebook·Messenger / 태국어 LINE·Facebook·Messenger·X / 러시아어 Telegram·VK·WhatsApp·OK. 시설 길찾기 카드의 '이 시설 공유'는 그 시설 위치(#주소)로 바로 열리는 링크를 보냅니다. 앱 키가 필요한 카카오톡·Zalo 공식 버튼과 위챗 JS-SDK는 쓰지 않았습니다(휴대폰 기본 공유로 대신).
- **도움말 (Help)**: 직원에게 보여 주는 한국어 문장 19개(로마자·각 언어 뜻), 1330 관광통역안내(해외 전화는 +82-2-1330), 긴급 112·119·1339, 내 주변 찾기·찜 목록·앱 설치. 문장은 해요체로 썼고 원어민 검수를 한 번 더 받으면 좋습니다. 1330 운영 시간은 자료마다 달라(24시간 또는 07–24시) 적지 않았습니다.
- **검색 노출(SEO)**: 언어별 검색어 조사(`research/hantang final/`, 개발용 소스)를 바탕으로 페이지 제목·설명을 그 나라 사람이 실제로 쓰는 말로 새로 썼습니다(일본어 チムジルバン·アカスリ, 중국어 汗蒸幕·搓澡, 베트남어 Jjimjilbang·xông hơi, 태국어 จิมจิลบัง, 러시아어 чимчильбан 등). 시설 목록 첫 화면에는 언어별 표기를 모은 용어 상자가 있습니다. 사이트맵은 실제로 바뀐 날짜(lastmod)만 적고 구글이 쓰지 않는 changefreq·priority는 뺐습니다. 구조화 데이터는 Breadcrumb·Article·CollectionPage·Organization과, 인기·온천·1인 목욕탕처럼 작은 목록에만 장소 정보를 넣었습니다(평점은 넣지 않음 — 구글 규정상 직접 모은 평점은 표시 불가). 글꼴은 화면 표시를 막지 않게 불러와 중국처럼 구글 글꼴이 막힌 곳에서도 바로 보입니다.
- **검색엔진용 파일**: `sitemap.xml`(8개 언어, hreflang 포함), `robots.txt`, 언어별 RSS(`/feed.xml`, `/ko/feed.xml` 등 — 네이버 서치어드바이저에 RSS로도 제출 가능), AI 검색 도구용 사이트 소개 `llms.txt`. 확인 코드는 `site/data/verify.json`(구글·빙·네이버·얀덱스는 메타 태그, 다음은 robots.txt 줄)에 넣고 다시 빌드합니다.
- **검색엔진 등록 (해 주실 일)**: 아래 '도메인 연결 후 검색엔진 등록' 참고.

## hantang.kr 도메인 연결 (Cloudflare 대시보드, 처음 한 번)

1. **네임서버**: 도메인 구입처에서 네임서버를 Cloudflare가 알려 준 두 개(`dahlia.ns.cloudflare.com`, `eric.ns.cloudflare.com`)로 바꿉니다. 2026-11-08 확인 결과 이미 바뀌어 있습니다.
2. **Pages에 도메인 붙이기**: Workers & Pages → `hantang-web` → Custom domains → Set up a custom domain → `hantang.kr` 입력 → Activate. 같은 방법으로 `www.hantang.kr`도 추가합니다. DNS 레코드와 인증서는 Cloudflare가 자동으로 만듭니다(몇 분~최대 하루).
3. **확인**: `https://hantang.kr/` 이 열리면 끝입니다. 그때부터 `hantang-web.pages.dev`와 `www.hantang.kr`로 들어온 방문자는 페이지 안의 스크립트가 hantang.kr 같은 경로로 옮겨 줍니다.
4. **(선택) 정식 301 이동**: 검색엔진에 주소 이전을 더 확실히 알리려면 Cloudflare → 계정 홈 → Bulk Redirects → Create list(`hantang-web.pages.dev` → `https://hantang.kr`, Preserve query string·Subpath matching·Preserve path suffix 체크, 301) → Create rule. `www`는 hantang.kr 영역의 Rules → Redirect Rules → 템플릿 'Redirect from WWW to root'로 처리합니다.

## 도메인 연결 후 검색엔진 등록

1. **Google Search Console**: '도메인' 속성으로 `hantang.kr` 추가 → DNS 확인 화면에 Cloudflare 자동 확인이 보이면 그것으로, 보이지 않으면 안내된 TXT 값을 Cloudflare → hantang.kr → DNS → Add record(Type TXT, Name @)에 붙여 넣고 확인 → 왼쪽 Sitemaps에 `sitemap.xml` 제출.
2. **네이버 서치어드바이저** (searchadvisor.naver.com): 소유 확인용 HTML 태그(`naver-site-verification`)와 HTML 파일(`naver939cce5e5b43ea1aad82ea6e836c3627.html`)이 모두 올라가 있습니다. 어느 방식으로든 '소유확인'을 누르면 됩니다. 확인 뒤 요청 → 사이트맵 제출에 `https://hantang.kr/sitemap.xml`, RSS 제출에 `https://hantang.kr/ko/feed.xml`을 넣고, 검증 → 웹 페이지 최적화에서 `https://hantang.kr/`를 한 번 점검해 두면 좋습니다.
3. **다음 웹마스터도구** (webmaster.daum.net): 사이트 등록 후 받은 PIN 코드 문자열을 `verify.json`의 `daum`에 넣고 배포하면 robots.txt 맨 위에 들어갑니다.
4. **Bing Webmaster Tools**: 'Google Search Console에서 가져오기'로 한 번에 등록.
5. **Yandex Webmaster**(러시아어 검색): 메타 태그 값을 `yandex-verification`에 넣고 배포.
6. **IndexNow (자동)**: 저장소에 새 버전이 올라가면 GitHub Actions(`.github/workflows/indexnow.yml`)가 Cloudflare 배포가 끝나기를 기다렸다가, 사이트맵에서 날짜가 바뀐 주소만 골라 IndexNow 와 네이버 서치어드바이저에 보냅니다(Bing·Yandex·Seznam 등은 IndexNow 로 함께 받음). 따로 할 일은 없고, 처음 한 번은 GitHub 저장소 → Actions → IndexNow → Run workflow 에서 'all'을 체크해 전체 주소를 보내 주세요. 관리자 화면의 'IndexNow 보내기' 단추도 그대로 쓸 수 있습니다.
7. 바이두는 중국 내 인가(ICP) 없는 사이트라 효과가 낮아 지금은 권하지 않습니다. Cloudflare의 Crawler Hints(Caching → Configuration)를 켜 두면 Bing·Yandex가 바뀐 페이지를 더 빨리 가져갑니다.

## 업주 등록 기능 설정 (처음 한 번, 브라우저에서)

1. **KV 저장소 만들기**: Cloudflare 대시보드 → Storage & Databases → KV → Create → 이름 `hantang-partner`.
2. **Pages 에 연결**: Workers & Pages → `hantang-web` → Settings → Bindings → Add → KV namespace → 변수 이름 **`HANTANG_KV`**, 방금 만든 `hantang-partner` 선택 → Save. (Production 에 추가)
3. **관리자 화면 잠그기 (Zero Trust Access)** — 2026-12-03 설정 완료. Zero Trust → Access controls → Applications 의 `한탕 관리자 페이지`가 `hantang.kr/admin`, `hantang.kr/api/admin` 두 경로를 잠그고, 정책 `한탕 관리자`(Allow → Emails)에 적힌 이메일만 들어올 수 있습니다. 로그인은 이메일로 받는 6자리 인증번호(One-time PIN)입니다. 팀 도메인은 `hidden-fire-dba8.cloudflareaccess.com`.
4. **환경 변수** (Workers & Pages → `hantang-web` → Settings → Variables and secrets, Production) — 설정 완료.
   - `ACCESS_TEAM_DOMAIN` = `hidden-fire-dba8.cloudflareaccess.com`
   - `ACCESS_AUD` = 위 앱의 Application Audience(AUD) 값 (Secret). 앱을 지우고 새로 만들면 값이 바뀌므로 다시 넣어야 합니다.
   - `ADMIN_OWNERS` = 총관리자 이메일(여러 명이면 쉼표로 구분). 아래 '관리자 등록' 참고.
5. 환경 변수를 바꾼 뒤에는 Deployments → 맨 위 배포의 ⋯ → Retry deployment 를 눌러야 반영됩니다(새 커밋이 올라가도 반영됨).

### 관리자 등록 — 총관리자와 운영자

- **총관리자**: 승인·보류·반려·게시 중단, 글 가리기·다시 보이기에 더해 완전 삭제, 회원 이용 정지·해제, '이 회원 글 모두 가리기', IndexNow 보내기까지 할 수 있습니다.
- **운영자**: 승인·보류·반려·게시 중단, 글 가리기·다시 보이기만 됩니다. 삭제·정지 버튼은 화면에 나오지 않고, API 도 거부합니다.
- **운영자 추가**: Zero Trust → Access controls → Policies → `한탕 관리자` → Include 의 Emails 칸에 이메일 추가 → Save. 바로 적용되고 재배포는 필요 없습니다.
- **총관리자 추가**: 위처럼 정책에 이메일을 넣고, Pages 환경 변수 `ADMIN_OWNERS` 에도 쉼표로 이어 적은 뒤(예: `a@gmail.com,b@gmail.com`) Retry deployment.
- **권한 빼기**: 정책에서 이메일을 지우면 다음 로그인부터 막힙니다. 이미 열린 세션까지 바로 끊으려면 Zero Trust → Team & Resources → Users 에서 해당 사용자를 Revoke 합니다.
- `ADMIN_OWNERS` 가 비어 있으면 정책을 통과한 사람 모두가 총관리자로 동작합니다. 처리 기록(`decided_by`)에는 처리한 사람의 이메일이 남습니다.

설정 전에는 신청서가 "접수 시스템을 준비하고 있습니다"라고 안내하고, 관리자 API 는 항상 거부합니다(인증 값이 없으면 열리지 않도록 만들어 둠).

## 회원·후기·게시판 기능 켜기 (처음 한 번, 브라우저에서)

D1 데이터베이스를 연결하기 전에는 로그인·후기·게시판 칸에 "준비 중"이라고만 나오고, 찜은 지금처럼 기기 안에만 저장됩니다. 무료 플랜 안에서 동작합니다.

1. **D1 만들기**: Cloudflare 대시보드 → Storage & Databases → D1 SQL Database → Create → 이름 `hantang` → Create. 표(테이블)는 첫 접속 때 사이트가 알아서 만듭니다.
2. **Pages 에 연결**: Workers & Pages → `hantang-web` → Settings → Bindings → Add → D1 database → 변수 이름 **`HANTANG_DB`**, 데이터베이스 `hantang` 선택 → Save. (Production 에 추가)
3. **다시 배포**: Deployments → 맨 위 배포의 ⋯ → Retry deployment. 이후 `hantang.kr/me/`에서 가입이 되면 끝입니다.
4. **관리 화면**: 위 '업주 등록 기능 설정'의 Zero Trust Access(`admin`, `api/admin` 경로)를 마쳤다면 `hantang.kr/admin/` 아래쪽 '회원 글·후기 관리'에서 신고된 글, 자동으로 가려진 글, 전체 글·후기·회원을 보고 가리기·삭제·이용 정지를 할 수 있습니다. Access 설정이 없으면 관리 API 는 항상 거부합니다.
5. **(선택) 가입 로봇 막기 — Turnstile**: 가입 스팸이 생기면 Cloudflare 대시보드 → Turnstile → Add widget(도메인 `hantang.kr`, Managed) → 받은 Site Key 와 Secret Key 를 Pages → Settings → Variables and Secrets 에 `TURNSTILE_SITEKEY`(Text), `TURNSTILE_SECRET`(Secret)으로 넣고 다시 배포합니다. 넣으면 가입 화면에 확인 상자가 붙습니다.
6. **문의 메일 받기 — Email Routing**: 약관·개인정보처리방침에 적은 `hello@hantang.kr`로 오는 메일을 받으려면 Cloudflare → hantang.kr → Email → Email Routing → Get started → Custom address `hello` → 받을 메일 주소(예: 본인 Gmail) 입력 → 그 메일함에 온 확인 메일에서 승인. 필요한 DNS 레코드는 Cloudflare가 자동으로 추가합니다.

이용약관·개인정보처리방침(`terms/`, `privacy/`, `ko/terms/`, `ko/privacy/`)은 일반적인 내용으로 쓴 초안입니다. 정식 서비스 전에 법률 검토를 한 번 받아 두는 편이 좋습니다. 문장 원본은 개발용 소스 `site/data/legal.json`입니다.

## KPI 대시보드 (admin/kpi/)

`hantang.kr/admin/kpi/` 에서 방문 통계와 회원 활동을 한 화면에 봅니다. 관리자 화면 위쪽 메뉴 'KPI 대시보드'로도 들어갈 수 있습니다.

**켜는 법**: 위 '회원·후기·게시판 기능 켜기'의 D1(`HANTANG_DB`) 연결과 '업주 등록 기능 설정'의 Zero Trust Access(`admin`, `api/admin` 경로)가 되어 있으면 따로 할 일이 없습니다. D1 이 없으면 화면에 연결 방법이 나오고, Access 가 없으면 열리지 않습니다. 숫자는 배포한 날부터 쌓입니다(그 전 기록은 없음).

**보는 것**
- 방문자·방문(세션)·페이지뷰·평균 참여 시간·참여율·해외 방문자 비중·재방문 비율 (직전 같은 기간과 비교)
- 일별 추이, 국가별 방문자, 유입 경로(검색·SNS·직접·캠페인), 사이트 언어판·브라우저 언어·기기
- 페이지별 조회·진입·평균 참여 시간·끝까지 읽은 비율, 콘텐츠 유형별 합계
- 지점별 상세 조회와 지도·길찾기·찜·후기 창·홈페이지 클릭, 지역별 관심
- 공유·언어 전환·외부 링크, UTM 캠페인별 방문, 회원가입·게시글·후기·댓글·찜, 업주 등록 신청
- 일별·지점별 CSV 내려받기

**숫자 정의**: 방문자 = 그날 처음 온 브라우저 수(날짜만 기기에 저장), 방문 = 다른 사이트나 주소창에서 들어온 횟수, 참여 시간 = 화면이 보이고 2분 안에 손을 움직인 시간(5초 단위, 한 페이지 최대 30분), 참여율 = 10초 이상 머문 페이지뷰 비율. 날짜는 한국 시간입니다. 검색어는 여기 없고 Google Search Console·네이버 서치어드바이저에서 봅니다.

**개인정보**: 쿠키를 쓰지 않고 IP 를 저장하지 않으며, 날짜·페이지·국가·기기 종류별 합계만 남깁니다. Do Not Track·GPC 를 켠 브라우저, 자동화 브라우저, `/admin` 화면은 세지 않습니다. 개인정보처리방침(`privacy/`, `ko/privacy/`)에 같은 내용을 적어 두었습니다.

**내 방문 빼기**: 운영자가 쓰는 휴대폰·PC 마다 대시보드의 '이 브라우저 방문 빼기'를 한 번 누르면 그 브라우저의 방문은 세지 않습니다.

**홍보 링크**: 인스타그램·블로그·카페에 올리는 링크는 대시보드 아래 '홍보 링크 만들기'로 `utm_source`·`utm_medium`·`utm_campaign` 을 붙여 쓰면 캠페인별 방문이 따로 잡힙니다.

**무료 한도**: Cloudflare 무료 플랜은 하루 Functions 요청 약 10만 건, D1 쓰기 약 10만 행입니다. 페이지를 떠날 때 한 번만 보내므로 하루 방문 수천 명까지는 넉넉합니다. 더 정밀한 비교가 필요하면 Cloudflare Web Analytics(무료, 쿠키 없음)를 함께 켜 두어도 됩니다.

## 지점 사진·영상 (tools/media/)

지점 상세 페이지(`baths/p/<지점>/`, 8개 언어)의 '사진·영상' 영역, 카드 맨 위 대표 사진, 온천 페이지(`baths/hot-springs/`) 카드의 사진은 `tools/media/media.json` 한 파일에서 나옵니다. 이 파일을 고친 뒤 저장소 맨 위에서 `python3 tools/media/build.py` 를 돌리면 페이지에 반영됩니다. 여러 번 돌려도 결과는 같습니다.

**사진으로 쓸 수 있는 것**
- 한국관광공사 관광정보 사진: 공공누리 제1유형(출처표시)·제3유형(출처표시+변경금지). 원본 주소를 그대로 불러오고, 사진마다 유형을 적습니다. 수집은 `tools/kto/` 화면(관광공사 인증키 필요)으로 합니다.
- 위키미디어 공용 사진: 퍼블릭 도메인·CC0·CC BY·CC BY-SA. 작성자와 라이선스를 적고 원본 페이지로 연결합니다.
- 업주가 등록 신청서에서 공개에 동의하고 관리자가 승인한 사진.
- 네이버·카카오·블로그·인스타그램·예약 사이트 사진은 쓰지 않습니다(저작권·약관).

**영상**: 유튜브 '퍼가기'로만 보여 줍니다. 페이지에는 미리보기 그림만 있고, 방문자가 재생을 누른 뒤에 유튜브 플레이어(youtube-nocookie.com)를 불러옵니다. 지점 이름이 제목·설명에 분명히 나오는 영상만 고르고, 퍼가기가 막힌 영상은 넣지 않습니다. 페이지 언어에 맞는 영상(영어·일본어·중국어)이 있으면 그 영상을 앞에 둡니다. 지점마다 최대 3편.

**media.json 고치는 법**
- `places.<지점 id>.photos`: 사진 목록. `kind`(`kto`/`commons`), `src`(원본 주소), `w`·`h`(크기), `lic`(`KOGL-1`·`KOGL-3`·`CC BY-SA 4.0` 등), 위키미디어는 `by`(작성자)·`page`(원본 페이지)·`thumb`(500px), 설명이 필요하면 `cap`(언어별 글).
- `places.<지점 id>.videos`: `id`(유튜브 영상 id), `title`, `channel`, `sec`(길이, 초), `pub`(게시일), `lang`(`en`·`ko`·`ja`·`zh`·`th`), 공식 채널이면 `official: true`.
- `places.<지점 id>.hero: true`: 대표 사진이 없던 지점의 카드 맨 위에 첫 사진을 넣습니다(상세·목록 페이지 모두).
- `springs.<온천 id>.photos`: 온천 카드의 사진. 첫 사진은 카드 맨 위에, 나머지는 카드 안에 한 줄로 들어갑니다.
- 영상이 지워졌거나 퍼가기가 막히면 그 항목을 지우고 다시 돌립니다.

관리자 KPI 화면의 '이벤트'에 **영상 재생**·**사진 크게 보기** 횟수가 잡힙니다.

### 지점 일러스트 (2026-11-21부터)

실제 사진이 없는 지점 64곳과 테마 페이지의 관광공사 지점 4곳(`kto-…`)에는 ChatGPT 로 그린 일러스트(펜 스케치+수채, '여행자의 펜 수첩' 화풍)를 씁니다. 원본 PNG 와 사용 대장은 구글 드라이브 `01_메인 일러스트_여행자의 펜 수첩` 폴더에 있습니다.

- 들어가는 곳: 지점 상세 페이지 맨 위, 목록·인기·1인실 페이지 카드, 테마 페이지 카드, 지역 목록에서 한탕이 소개하는 지점 줄(작은 썸네일), 지점 상세의 공유 미리보기(`og/p-<지점>.jpg`).
- 그림 왼쪽 아래에 언어별 'Illustration' 표시가 붙습니다(상세 페이지는 '실제 모습과 다를 수 있어요'까지). PNG 에는 글자를 넣지 않습니다.
- 사진이 먼저입니다. `media.json` 에서 `hero: true` 인 사진이나 다른 도구가 넣은 대표 사진이 있으면 그 사진이 카드 맨 위에 오고, 일러스트는 쓰지 않습니다. 웨스틴 조선 '온기'는 대표 사진이 호텔 외관이라 `hero` 를 끄고 일러스트를 맨 위에, 외관 사진은 '사진' 영역에 둡니다.
- 구조화 데이터(LocalBusiness `image`)에는 일러스트를 넣지 않습니다. 실제 사진만 넣습니다.

**새 그림을 넣거나 바꿀 때** (파일 이름은 지점 id, 예: `aqua-palace.png`, 16:9)
1. PNG 를 한 폴더에 모은 뒤 `python3 tools/media/illust.py <폴더>` — `assets/illust/<id>-960/640/400.webp`, `og/p-<id>.jpg`, `tools/media/illust.json` 을 만듭니다. 같은 그림은 다시 만들지 않고, 그림이 바뀌면 주소 뒤 `?v=` 판이 바뀌어 방문자에게도 새 그림이 뜹니다.
2. `python3 tools/media/build.py` → `python3 tools/cat/build.py` 순서로 돌립니다.
3. 일러스트를 빼려면 `python3 tools/media/illust.py --remove <id>` 뒤에 2번을 돌립니다. 그 지점은 원래 아이콘으로 돌아갑니다.

## 검색·AI 답변 노출 (tools/seo/) — 2026-11-27부터

검색엔진과 AI 답변(구글 AI 개요, Bing·ChatGPT 검색, Perplexity 등)이 한탕의 글을 그대로 가져다 쓰기 쉽게 다듬는 도구입니다. 여러 번 돌려도 결과는 같습니다.

- **가이드 검색 제목**: 15편 × 7개 언어의 `<title>`·공유 제목을 사람들이 실제로 찾는 말이 앞에 오도록 바꿨습니다(예: "Seshin, explained" → "Korean Body Scrub (Seshin): Price, Process & Tips", 일본어는 アカスリ·チムジルバン, 중국어는 汗蒸幕·搓澡). 본문 제목은 그대로입니다. 문구는 `tools/seo/titles.json`.
- **자주 묻는 질문**: 지점 상세 79곳, 관광지 주변 25곳, 지역 목록 16곳(× 8개 언어) 아래에 '자주 묻는 질문'을 붙이고 FAQPage 구조화 데이터로도 넣었습니다. 답은 그 페이지에 이미 있는 사실(요금·영업시간·문신 규정·가는 길·물, 가까운 곳·거리, 종류별·구별 수)만 옮깁니다. 사실이 2개 미만인 지점 5곳은 넣지 않습니다.
- **용어집**: `/guide/glossary/`(7개 언어). 찜질방·목욕탕·세신·때·한증막·온천 등 24개 낱말을 한글·발음·짧은 정의와 함께 정리하고, DefinedTermSet 구조화 데이터를 넣었습니다. 정의는 가이드에 이미 있는 사실만 옮겼습니다. 원고는 `tools/seo/glossary.json`. 가이드 목록에 카드, 가이드 글 옆 목차에 링크가 들어갑니다.
- **sitemap·llms.txt**: 용어집 주소를 넣고, 바뀐 페이지의 날짜를 오늘로 바꾸고, 지점 상세에 일러스트·공유 그림을 이미지 정보로 붙입니다. 날짜가 바뀐 주소는 기존 IndexNow 작업이 Bing·네이버·Yandex에 알립니다.
- **돌리는 순서**: 사진·일러스트나 테마 페이지를 바꾼 뒤 `python3 tools/media/build.py` → `python3 tools/cat/build.py` → `python3 tools/seo/build.py`. 지점 카드의 요금·시간을 고친 뒤에도 마지막에 한 번 돌리면 질문과 답이 따라 바뀝니다.

## 테마 페이지 (tools/cat/)

온천 페이지와 같은 모양의 테마 페이지 5개를 8개 언어로 만듭니다. `python3 tools/cat/build.py` (저장소 맨 위에서). 여러 번 돌려도 결과는 같습니다.

| 주소 | 내용 |
|---|---|
| `baths/seawater/` | 해수탕·해수찜 |
| `baths/kiln-saunas/` | 한증막·불가마·숯가마 |
| `baths/spa-water-parks/` | 스파 워터파크(수영복 온천) |
| `baths/24-hour/` | 24시간 찜질방 |
| `baths/women-only/` | 여성 전용 사우나·1인 세신샵 |

- 틀은 같은 언어의 온천 페이지(`baths/hot-springs/`)입니다. 온천 페이지의 머리·바닥·스크립트가 바뀌면 이 도구를 다시 돌려 맞춥니다.
- 한탕에 지점 페이지가 있는 곳은 그 언어의 지점 페이지에서 이름·소개·주소·대표 사진을 읽어 옵니다. 지점 페이지 글을 고친 뒤에도 다시 돌립니다.
- 지점 페이지가 없는 곳(38곳)은 `entries.json`(한국관광공사 관광정보 2026-10-31 자료, 행정안전부 목욕장업 인허가 목록과 대조)에서 나옵니다. 사진은 관광공사 공공누리 제1·3유형만 쓰고 카드마다 출처를 적습니다.
- 화면 글은 `i18n/<언어>.json`, 어느 지점이 어느 페이지에 들어가고 어떤 거르기 꼬리표를 받는지는 `pages.json` 에서 고칩니다. 건강 효능 문구는 쓰지 않습니다.
- 목록 첫 화면(`baths/`)의 '테마별로 찾기' 묶음, 온천 페이지와 각 테마 페이지 아래의 테마 타일, sitemap.xml, llms.txt 도 이 도구가 함께 고칩니다.
- `tools/media/build.py` 로 지점 사진을 바꿨다면 그다음에 이 도구를 한 번 더 돌립니다.
- 공유 미리보기 그림은 `og/<언어->baths-<테마>.jpg` 입니다(2026-11-20에 만든 그림).

## 온천 아틀라스·온천 가이드 (tools/onsen/)

2026-11-29에 만든 온천 묶음입니다. `python3 tools/onsen/build.py` (저장소 맨 위에서) 로 8개 언어를 다시 만듭니다. 여러 번 돌려도 결과는 같습니다.

| 주소 | 내용 |
|---|---|
| `baths/hot-spring-atlas/` | 전국 온천 총정리. 행정안전부 「2026 전국 온천 현황」(2025-12-31 기준) 09장의 438곳 전부. 2025년 이용객이 있었던 235곳은 카드(원수 최고 온도·수질·성분 표기·pH·이용객, 지역·수질 거르기, 수온·이용객·pH 정렬, 네이버 지도 링크)로, 나머지 203곳은 접어 둔 표로. 시·도별 이용객 막대, 가장 뜨거운 곳·가장 붐빈 곳 10곳, 수질 분포, Dataset 구조화 데이터 |
| `guide/hot-spring-water/` | 온천수 읽는 법: 원수 온도와 탕 온도, Na-HCO₃ 표기, 수질 종류, pH, 국민보양온천 9곳 |
| `guide/hot-spring-trips/` | 기차·지하철·버스로 가는 온천 여행: 온양·도고·수안보·덕산·서울 근교·유성·동래·해운대·부곡·마금산·속초·울진·경주·포항·제주, 계절 추천과 축제 |

- 원자료는 `raw_a~d.txt`(시도|시군구|이름|소재지|주성분|최고온도|심도|양수량|이용시설|이용인원(천 명)|pH). PDF 표를 옮긴 것이라 시·도별 온천 수(438)와 이용객 합계를 보고서 요약표와 맞춰 확인했습니다(경기만 지구별 합이 요약표보다 약 90만 명 적고, 원문 그대로 두었습니다).
- 화면 이름(한글·로마자)은 `names.txt`, 화면 글은 `i18n/<언어>.json`, 가이드 본문은 `guides/<글>/<언어>.html`(첫 줄 `<!--meta {...}-->`에 제목·설명·FAQ·출처). 본문의 `{{N_USE}}` 같은 자리는 자료에서 계산한 숫자로 바뀝니다.
- 보양온천·온천도시·자연 용출 표시와 한탕 상세 페이지 연결은 `build.py` 위쪽의 `NHS`, `CITY`, `NATURAL`, `LINK`에서 고칩니다.
- 이 도구는 온천 지도(`baths/hot-springs/`) 위쪽에 세 페이지로 가는 묶음(`<!--onsen:hub-->`), 가이드 목록에 카드 3장(`<!--onsen:gcard-->`), sitemap.xml, llms.txt, 공유 그림(`og/…hot-spring-atlas.jpg`, `og/…guide-hot-spring-*.jpg`, 없을 때만 만들고 `--og`로 다시 만듦)도 함께 고칩니다.
- 다음 해 보고서가 나오면 `raw_*.txt`를 새 숫자로 바꾸고, 가이드 본문 표(보양온천·pH 상위)와 `SUMMARY`·`NATIONAL` 값을 함께 고친 뒤 다시 돌립니다.
- 돌리는 순서: `tools/media/build.py` → `tools/cat/build.py` → `tools/onsen/build.py` → `tools/seo/build.py`.
- 태국어·베트남어·러시아어 가이드는 원어민 검수를 거치지 않았습니다.

## 온천 전자책 (tools/ebook/)

무료 전자책 「한국 온천 가이드북」을 8개 언어 PDF·Word로 만들고 다운로드 페이지(`guide/hot-spring-ebook/`)를 생성합니다.

- 원고: `tools/ebook/src/<언어>/1~4.txt` (지시어 문법은 `parse.py` 맨 위 설명 참고). 간체(zh-hans)는 `t2s.py`로 번체 원고에서 변환합니다.
- 그림 글자·표지 문구: `tools/ebook/i18n/<언어>.json`, 그림 생성: `figs.py`
- 빌드: `python3 tools/ebook/t2s.py && python3 tools/ebook/build.py en ja zh-hant zh-hans vi th ru ko` → `ebook/`에 PDF·DOCX 복사
- 사이트 페이지·배너·사이트맵: `python3 tools/ebook/site.py`
- Node 패키지(docx, qrcode, pretendard, @fontsource/hahmlet, @fontsource/noto-sans-thai)는 `EBOOK_NODE_MODULES` 경로에 있어야 합니다.

## 다음 단계 제안

1. 도메인 연결 후 Google Search Console·네이버 서치어드바이저·Bing·다음·Yandex 등록과 sitemap 제출 (위 순서), 그리고 D1 연결로 회원·후기·게시판 켜기
2. 시설 목록의 서울·부산 시설부터 현장 실사 → 온도·타투 정책·영어 안내 여부를 직접 확인하고 `verified` 표시
3. 관광공사 사진은 6개월마다 `tools/kto/`로 다시 수집해 새로 등록된 시설을 반영하고, 실사 때 찍은 사진(또는 시설에서 허락받은 사진)을 차례로 추가
4. 전국 목록은 공공데이터가 갱신될 때(분기 1회 정도) 다시 내려받아 폐업·신규를 반영
5. 요금·영업시간은 6개월마다 다시 확인 (카드에 확인 시점이 표시됨)
6. Formspree 연동으로 웨이트리스트 수집 시작
7. 업주 등록 기능 설정(위 5단계)을 마치고, 인기 업장·세신샵 조사를 한 번 더 돌려 인증 뱃지 대상을 넓히기

## 저널 (journal/) — 매일 올리는 글

가이드 14편이 큰 주제를 다루는 기둥 글이라면, 저널은 여행자가 검색하는 좁은 주제를 하루 한 편씩 다루는 글입니다. 요일마다 갈래가 정해져 있습니다: 월·금 시설 소개, 화 목욕 문화·역사, 수·일 이용 방법·주의사항, 목 외국인이 궁금해하는 한국 문화, 토 여행·체험. 영어와 6개 외국어로 함께 올라가고(`/journal/<글>/`, `/ja/journal/<글>/` …), 메인 화면과 가이드 목록의 '새 글' 칸, 사이트맵, 언어별 RSS, `llms.txt`에 자동으로 실립니다. 주소가 사이트맵에 들어가면 IndexNow 알림(Bing·네이버·Yandex)도 기존 GitHub Actions가 그대로 처리합니다.

- **발행**: 매일 23시(한국 시간)에 Claude 예약 작업이 주제를 고르고, 자료를 확인해 7개 언어로 쓰고, 이 저장소에 올립니다. 그날 글이 이미 있으면 건너뜁니다.
- **원고와 규칙**: 원고는 `tools/journal/posts/<날짜>-<slug>/`에 있고, 쓰는 기준은 `tools/journal/EDITORIAL.md`, 앞으로 쓸 주제는 `tools/journal/calendar.json`에 있습니다. 주제를 넣고 빼거나 순서를 바꾸려면 `calendar.json`만 고치면 됩니다.
- **다시 만들기**: 저장소 맨 위에서 `python3 tools/journal/build.py`. 페이지 틀은 그 언어의 가이드 글(`guide/first-visit/`)에서 가져오므로, 사이트 디자인을 바꾼 뒤 한 번 돌리면 저널 페이지도 따라 바뀝니다.
- **개발용 소스로 사이트 전체를 다시 빌드한 뒤에는** 이 명령을 한 번 돌려 주세요. 전체 빌드가 `sitemap.xml`·`feed.xml`·`llms.txt`·메인 화면을 새로 쓰면서 저널 부분이 빠지는데, 생성기가 다시 채워 넣습니다(다음 날 23시 발행 때도 자동으로 복구됩니다).
- **글 고치기·내리기**: 원고 파일을 고치고 `post.json`에 `"updated": "날짜"`를 넣은 뒤 다시 만들면 됩니다. 글을 내리려면 원고 폴더와 `journal/<slug>/`, 언어별 같은 폴더를 지우고 다시 만듭니다.
- **댓글**: 글 끝의 댓글 칸은 가이드와 같은 기능을 씁니다(대상 이름 `guide:j-<slug>`).

## 한탕 온라인 (play/)

브라우저에서 바로 하는 도트 목욕탕 게임입니다. 미션을 받아 깨고, 미니게임 16종을 하며 레벨을 올리고, 명장면·사진·회원증으로 내 캐릭터 모습을 남깁니다. 홈페이지 메뉴의 **Play the game**과 아래쪽 *Practice the bath before you go.* 섹션에서 연결됩니다.

- 게임 문구·미션·난이도는 원본 소스(`한탕_다국어_개발용소스`, 저장소 밖에 보관)에서 고친 뒤 빌드한 `play/index.html`, `play/lang/`, `play/fonts/`를 덮어쓰면 됩니다.
- `play/config.js`에는 Supabase **공개 키(anon/publishable)만** 넣습니다. service_role·secret 키는 절대 넣지 않습니다. 온라인 설정을 해 둔 뒤에는 새 버전을 올릴 때 `config.js`를 덮어쓰지 않습니다.
- 저장은 플레이어 브라우저(localStorage)에만 됩니다.
- 게임도 8개 언어(한국어 포함)를 지원합니다. 첫 화면과 설정에서 언어를 고를 수 있고, 언어별 홈페이지의 게임 링크는 `play/?lang=ja` 처럼 그 언어로 바로 열립니다.
