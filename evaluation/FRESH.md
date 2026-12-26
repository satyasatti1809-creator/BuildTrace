# Fresh CI results

[Method, sampling and limitations](FRESH-METHOD.md) · [Inputs and references](fresh-jobs.json) · [Saved predictions](fresh-predictions.json)

## All failed jobs

| Metric | Previous rules | Previous Qwen | Ranked | Ranked + Qwen tie-break |
| --- | ---: | ---: | ---: | ---: |
| Overall agreement | 70/120 (58.3%) | 37/120 (30.8%) | 97/120 (80.8%) | 95/120 (79.2%) |
| Supported category correct | 26/66 (39.4%) | 27/66 (40.9%) | 45/66 (68.2%) | 45/66 (68.2%) |
| Supported category and line correct | 17/66 (25.8%) | 8/66 (12.1%) | 33/66 (50.0%) | 33/66 (50.0%) |
| Supported but declined | 17/66 (25.8%) | 2/66 (3.0%) | 15/66 (22.7%) | 15/66 (22.7%) |
| Correctly declined | 44/54 (81.5%) | 10/54 (18.5%) | 52/54 (96.3%) | 50/54 (92.6%) |
| Unsupported but classified | 10/54 (18.5%) | 44/54 (81.5%) | 2/54 (3.7%) | 4/54 (7.4%) |

## Inputs within the web API limit

| Metric | Previous rules | Previous Qwen | Ranked | Ranked + Qwen tie-break |
| --- | ---: | ---: | ---: | ---: |
| Overall agreement | 66/111 (59.5%) | 37/111 (33.3%) | 90/111 (81.1%) | 88/111 (79.3%) |
| Supported category correct | 23/59 (39.0%) | 27/59 (45.8%) | 39/59 (66.1%) | 39/59 (66.1%) |
| Supported category and line correct | 17/59 (28.8%) | 8/59 (13.6%) | 31/59 (52.5%) | 31/59 (52.5%) |
| Supported but declined | 17/59 (28.8%) | 2/59 (3.4%) | 14/59 (23.7%) | 14/59 (23.7%) |
| Correctly declined | 43/52 (82.7%) | 10/52 (19.2%) | 51/52 (98.1%) | 49/52 (94.2%) |
| Unsupported but classified | 9/52 (17.3%) | 42/52 (80.8%) | 1/52 (1.9%) | 3/52 (5.8%) |

## Category accuracy on supported jobs

| Group | Previous rules | Previous Qwen | Ranked | Ranked + Qwen tie-break |
| --- | ---: | ---: | ---: | ---: |
| assertion | 10/29 (34.5%) | 5/29 (17.2%) | 27/29 (93.1%) | 27/29 (93.1%) |
| compile | 0/7 (0.0%) | 7/7 (100.0%) | 1/7 (14.3%) | 1/7 (14.3%) |
| dependency | 2/11 (18.2%) | 7/11 (63.6%) | 5/11 (45.5%) | 5/11 (45.5%) |
| network | 2/4 (50.0%) | 4/4 (100.0%) | 2/4 (50.0%) | 2/4 (50.0%) |
| permissions | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) | 1/1 (100.0%) |
| timeout | 11/14 (78.6%) | 3/14 (21.4%) | 9/14 (64.3%) | 9/14 (64.3%) |

## Job audit

L denotes a normalized line number. Unknown means abstention. Click a project name to inspect the source job.

| Case | Job | Reference | Previous rules | Previous Qwen | Ranked | Ranked + Qwen | Reason |
| ---: | --- | --- | --- | --- | --- | --- | --- |
| 1 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/49911241510/job/153825319328) | unknown | unknown | unknown | unknown | unknown | Unicode warning |
| 2 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/49227604927/job/151443932839) | unknown | unknown | assertion L182 | unknown | unknown | Encoding warning |
| 3 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/49045840750/job/150862931276) | unknown | permissions L50 | dependency L22 | unknown | unknown | Documentation link check |
| 4 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/49013593148/job/150758542723) | unknown | unknown | assertion L181 | unknown | unknown | Numeric overflow |
| 5 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/48980595281/job/150653005904) | assertion L131 | unknown | unknown | assertion L131 | assertion L131 | Test output mismatch |
| 6 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/48813704068/job/150083972282) | unknown | unknown | permissions L12 | unknown | unknown | Explicit test failure |
| 7 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51589980431/job/159452699508) | unknown | unknown | permissions L327 | unknown | unknown | Wheel installation path mapping |
| 8 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51500793560/job/159181892833) | unknown | unknown | permissions L547 | unknown | unknown | Deprecation warning |
| 9 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51484071078/job/159103488477) | dependency L45 | unknown | unknown | unknown | unknown | Missing lockfile pin |
| 10 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51478397998/job/159084664123) | unknown | unknown | unknown | unknown | unknown | Missing action manifest |
| 11 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51478030927/job/159083467185) | network L80 | network L76 | network L72 | network L76 | network L76 | Checkout DNS failure |
| 12 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51473402805/job/159068011520) | unknown | unknown | permissions L1016 | unknown | unknown | Decimal runtime error |
| 13 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/50277019177/job/155076216466) | unknown | unknown | compile L1243 | unknown | unknown | Coverage gate |
| 14 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/50073843219/job/154376138834) | unknown | unknown | unknown | unknown | unknown | Explicit failure gate |
| 15 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/50028825186/job/154220957016) | unknown | unknown | compile L8 | unknown | unknown | Failed precommit gate |
| 16 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/49737296934/job/153217355845) | unknown | unknown | unknown | unknown | unknown | Workflow coverage configuration |
| 17 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51401830807/job/158822898530) | compile L345 | unknown | compile L449 | unknown | unknown | Unsupported Python syntax |
| 18 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51400504105/job/158818309096) | unknown | unknown | unknown | unknown | unknown | Missing workflow artifact |
| 19 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51379429764/job/158744987251) | timeout L411 | timeout L30 | compile L7 | timeout L411 | timeout L411 | Pytest deadline |
| 20 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51292550675/job/158447229208) | compile L443 | permissions L444 | compile L443 | permissions L444 | permissions L444 | Static attribute access error |
| 21 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51112408636/job/157835971681) | unknown | unknown | network L46 | unknown | unknown | Service unavailable |
| 22 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51107781678/job/157819884611) | unknown | unknown | dependency L30 | unknown | unknown | Empty cherry pick |
| 23 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51556133903/job/159339825162) | timeout L27 | timeout L27 | permissions L12 | timeout L27 | timeout L27 | Log wait timeout |
| 24 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51554260201/job/159333598664) | timeout L42 | assertion L32 | memory L38 | assertion L32 | assertion L32 | Matcher deadline |
| 25 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51553846133/job/159332112487) | unknown | unknown | compile L2 | unknown | unknown | Lint recommendation |
| 26 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51545285499/job/159303893446) | timeout L33 | timeout L33 | compile L11 | timeout L33 | timeout L33 | Log wait timeout |
| 27 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51543253313/job/159297186302) | timeout L33 | timeout L33 | permissions L12 | timeout L33 | timeout L33 | Log wait timeout |
| 28 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51541810758/job/159292404021) | timeout L25 | timeout L25 | permissions L12 | timeout L25 | timeout L25 | Log wait timeout |
| 29 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51850706473/job/160309861846) | assertion L363 | timeout L366 | compile L10 | assertion L363 | assertion L363 | Page title mismatch |
| 30 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51703797496/job/159831256022) | assertion L369 | timeout L372 | compile L10 | assertion L369 | assertion L369 | Page title mismatch |
| 31 | [python/cpython](https://github.com/python/cpython/actions/runs/51826017884/job/160223658067) | unknown | unknown | unknown | unknown | unknown | Feature review gate |
| 32 | [python/cpython](https://github.com/python/cpython/actions/runs/51821836995/job/160210358602) | unknown | unknown | unknown | unknown | unknown | Feature review gate |
| 33 | [python/cpython](https://github.com/python/cpython/actions/runs/51819164121/job/160201802766) | unknown | unknown | unknown | unknown | unknown | Pull request label gate |
| 34 | [django/django](https://github.com/django/django/actions/runs/51632373609/job/159594591815) | unknown | unknown | permissions L88 | unknown | unknown | Quality gate |
| 35 | [django/django](https://github.com/django/django/actions/runs/51598042309/job/159479581249) | unknown | unknown | compile L40 | unknown | unknown | Quality gate |
| 36 | [django/django](https://github.com/django/django/actions/runs/51574817787/job/159402090381) | unknown | unknown | compile L14 | unknown | unknown | Commit punctuation |
| 37 | [django/django](https://github.com/django/django/actions/runs/51571190487/job/159390051063) | unknown | unknown | compile L32 | unknown | unknown | Quality gate |
| 38 | [django/django](https://github.com/django/django/actions/runs/51548717938/job/159315164494) | unknown | unknown | compile L28 | unknown | unknown | Commit punctuation |
| 39 | [django/django](https://github.com/django/django/actions/runs/51435310073/job/158938442595) | unknown | unknown | permissions L95 | unknown | unknown | Quality gate |
| 40 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51255612199/job/158325579893) | assertion L1068 | assertion L1068 | assertion L1225 | assertion L1068 | assertion L1068 | Plot label mismatch |
| 41 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51240678582/job/158292943280) | permissions L252 | permissions L252 | permissions L254 | permissions L252 | permissions L252 | Unauthorized upload |
| 42 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51232672866/job/158249629463) | unknown | unknown | compile L303 | unknown | unknown | Changelog gate |
| 43 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51082420019/job/157730766613) | unknown | unknown | compile L305 | unknown | unknown | Changelog gate |
| 44 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51079995126/job/157722312206) | unknown | unknown | compile L323 | unknown | unknown | Changelog gate |
| 45 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51066701002/job/157677002880) | unknown | unknown | permissions L1148 | unknown | unknown | Worker segmentation fault |
| 46 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51701011829/job/159822361877) | unknown | timeout L25 | permissions L107 | unknown | unknown | Configuration validation |
| 47 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51700111890/job/159819297492) | unknown | unknown | compile L68 | unknown | unknown | Runtime type error |
| 48 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51697285784/job/159809958832) | unknown | timeout L22 | dependency L111 | unknown | unknown | Public API consistency |
| 49 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51696786763/job/159808327962) | unknown | timeout L25 | compile L50 | unknown | unknown | Code quality gate |
| 50 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51696112984/job/159806276659) | unknown | timeout L25 | dependency L115 | unknown | unknown | Public API consistency |
| 51 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50781632152/job/156709213385) | assertion L431 | assertion L431 | compile L12 | assertion L431 | assertion L431 | Builder assertion |
| 52 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50781631970/job/156709210470) | assertion L431 | assertion L431 | compile L10 | assertion L431 | assertion L431 | Builder assertion |
| 53 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50781631177/job/156709208410) | assertion L429 | assertion L429 | compile L694 | assertion L429 | assertion L429 | Builder assertion |
| 54 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50780116614/job/156704043968) | assertion L430 | assertion L430 | memory L514 | assertion L430 | assertion L430 | Builder assertion |
| 55 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50780116804/job/156704043260) | assertion L430 | assertion L430 | permissions L712 | assertion L430 | assertion L430 | Builder assertion |
| 56 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50780116729/job/156704043714) | assertion L431 | assertion L431 | compile L10 | assertion L431 | assertion L431 | Builder assertion |
| 57 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/50835644600/job/156910658483) | assertion L2525 | unknown | memory L2687 | assertion L2525 | assertion L2525 | Spock condition failed |
| 58 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/50756755386/job/156626122571) | dependency L270 | unknown | dependency L265 | unknown | unknown | Missing dependency |
| 59 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/50755724837/job/156622748785) | dependency L270 | unknown | dependency L265 | unknown | unknown | Missing dependency |
| 60 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/50725378193/job/156526886263) | network L84 | unknown | network L84 | unknown | unknown | MySQL connection failure |
| 61 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49670047860/job/152991429450) | assertion L5312 | permissions L874 | compile L6 | assertion L5312 | assertion L5312 | Stderr mismatch |
| 62 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49665461619/job/152975204725) | assertion L65 | unknown | compile L65 | assertion L65 | assertion L65 | Unexpected example success |
| 63 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49621089501/job/152816254024) | assertion L5382 | permissions L899 | compile L43 | unknown | unknown | Unexpected process status |
| 64 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49527503477/job/152482790917) | assertion L5374 | permissions L899 | compile L14 | assertion L5374 | assertion L5374 | Cleanup output mismatch |
| 65 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49450639802/job/152223082265) | assertion L5410 | permissions L874 | compile L25 | assertion L5386 | assertion L5386 | Installer output mismatch |
| 66 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/49227196389/job/151442325454) | compile L15 | unknown | compile L20 | unknown | unknown | Delimiter syntax error |
| 67 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51798736738/job/160137339106) | assertion L1573 | timeout L12 | compile L1575 | assertion L1573 | assertion L1573 | Equality assertion |
| 68 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51797619886/job/160133230426) | unknown | unknown | network L74 | unknown | unknown | HTTP 503 |
| 69 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51797536170/job/160132913441) | unknown | unknown | compile L48 | unknown | unknown | Formatting gate |
| 70 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51771733271/job/160050514473) | unknown | unknown | network L78 | unknown | unknown | HTTP 503 |
| 71 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51758542564/job/160008064988) | unknown | unknown | network L74 | unknown | unknown | HTTP 503 |
| 72 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51678608094/job/159748331682) | unknown | unknown | network L74 | unknown | unknown | HTTP 503 |
| 73 | [golang/go](https://github.com/golang/go/actions/runs/42141994473/job/127644300559) | dependency L112 | unknown | dependency L111 | dependency L98 | dependency L98 | Missing Go toolchain |
| 74 | [golang/go](https://github.com/golang/go/actions/runs/41121315693/job/124287909876) | dependency L144 | permissions L93 | dependency L143 | permissions L93 | permissions L93 | Missing Go toolchain |
| 75 | [golang/go](https://github.com/golang/go/actions/runs/40390074730/job/121808458730) | dependency L146 | permissions L95 | dependency L145 | permissions L95 | permissions L95 | Missing Go toolchain |
| 76 | [golang/go](https://github.com/golang/go/actions/runs/38252056381/job/114821036322) | unknown | unknown | dependency L16 | unknown | unknown | Pinning policy |
| 77 | [golang/go](https://github.com/golang/go/actions/runs/36911793844/job/110535971290) | dependency L148 | permissions L97 | dependency L147 | permissions L97 | permissions L97 | Missing Go toolchain |
| 78 | [denoland/deno](https://github.com/denoland/deno/actions/runs/50474031303/job/155741296363) | unknown | timeout L404 | memory L2283 | unknown | assertion L510 | Runner shutdown |
| 79 | [denoland/deno](https://github.com/denoland/deno/actions/runs/49378289979/job/151974647065) | network L19 | network L19 | network L21 | network L19 | network L19 | DNS resolution failure |
| 80 | [denoland/deno](https://github.com/denoland/deno/actions/runs/49261227906/job/151555429191) | unknown | timeout L393 | memory L14 | unknown | assertion L467 | Runner shutdown |
| 81 | [denoland/deno](https://github.com/denoland/deno/actions/runs/48584239354/job/149286197088) | timeout L440 | timeout L424 | compile L544 | unknown | unknown | Gateway timeout fetching V8 |
| 82 | [denoland/deno](https://github.com/denoland/deno/actions/runs/48567921550/job/149231566436) | timeout L162 | unknown | compile L224 | unknown | unknown | Output wait deadline |
| 83 | [denoland/deno](https://github.com/denoland/deno/actions/runs/48549797546/job/149167961506) | timeout L135 | timeout L139 | compile L259 | unknown | unknown | Artifact request deadline |
| 84 | [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss/actions/runs/48218535978/job/148478605314) | assertion L167 | assertion L167 | assertion L203 | assertion L167 | assertion L167 | Array mismatch |
| 85 | [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss/actions/runs/47223027715/job/145012787581) | unknown | compile L11 | permissions L245 | compile L11 | compile L11 | Lint gate |
| 86 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51661884388/job/159699447135) | assertion L260 | timeout L17 | compile L9 | unknown | unknown | Expected failure unexpectedly passed |
| 87 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51645195504/job/159637295824) | network L63 | timeout L75 | network L63 | unknown | unknown | Socket closed |
| 88 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51641326453/job/159624589204) | dependency L667 | timeout L26 | permissions L737 | dependency L667 | dependency L667 | Missing TypeScript module |
| 89 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51531755661/job/159259522002) | unknown | unknown | network L48 | unknown | unknown | Unexpected task status |
| 90 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51478360993/job/159084852806) | unknown | unknown | compile L9 | unknown | unknown | Documentation link gate |
| 91 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51471918414/job/159071902739) | unknown | timeout L25 | compile L1295 | unknown | unknown | Runtime reference error |
| 92 | [react/react](https://github.com/react/react/actions/runs/51516302117/job/159209321321) | timeout L47 | timeout L31 | compile L383 | timeout L47 | timeout L47 | Jest deadline |
| 93 | [react/react](https://github.com/react/react/actions/runs/51513531440/job/159200382995) | assertion L42 | timeout L32 | compile L257 | assertion L72 | assertion L72 | Unexpected console output |
| 94 | [react/react](https://github.com/react/react/actions/runs/51502121615/job/159162986820) | assertion L16 | timeout L6 | compile L257 | assertion L46 | assertion L46 | Unexpected console output |
| 95 | [react/react](https://github.com/react/react/actions/runs/51469186903/job/159054936328) | dependency L11 | timeout L6 | dependency L9 | dependency L11 | dependency L11 | Missing node module |
| 96 | [react/react](https://github.com/react/react/actions/runs/51467978710/job/159049639478) | assertion L41 | timeout L31 | compile L257 | assertion L71 | assertion L71 | Unexpected console output |
| 97 | [react/react](https://github.com/react/react/actions/runs/51455676019/job/159008285970) | assertion L30 | timeout L8 | assertion L12 | assertion L30 | assertion L30 | Input name mismatch |
| 98 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51800538349/job/160142695306) | timeout L332 | timeout L332 | timeout L332 | timeout L332 | timeout L332 | Install deadline |
| 99 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51800535783/job/160142666472) | timeout L261 | timeout L261 | timeout L262 | timeout L261 | timeout L261 | WebKit installation deadline |
| 100 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51716099700/job/159871637533) | assertion L1643 | timeout L243 | assertion L13 | assertion L1547 | assertion L1547 | Deep equality mismatch |
| 101 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51693938691/job/159799139434) | timeout L381 | timeout L381 | timeout L381 | timeout L381 | timeout L381 | WebKit install deadline |
| 102 | [encode/httpx](https://github.com/encode/httpx/actions/runs/49112753607/job/151076074875) | unknown | unknown | unknown | unknown | unknown | Coverage threshold |
| 103 | [encode/httpx](https://github.com/encode/httpx/actions/runs/48928166280/job/150483651059) | unknown | unknown | compile L38 | unknown | unknown | Line length |
| 104 | [encode/httpx](https://github.com/encode/httpx/actions/runs/48870125679/job/150284039278) | unknown | unknown | unknown | unknown | unknown | Coverage threshold |
| 105 | [encode/httpx](https://github.com/encode/httpx/actions/runs/48696338748/job/149684358968) | compile L25 | unknown | compile L25 | unknown | unknown | Static type error |
| 106 | [encode/httpx](https://github.com/encode/httpx/actions/runs/48663363596/job/149569878826) | unknown | unknown | timeout L25 | unknown | unknown | Coverage threshold |
| 107 | [encode/httpx](https://github.com/encode/httpx/actions/runs/48622231491/job/149423329029) | compile L25 | unknown | compile L25 | unknown | unknown | Static type error |
| 108 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/47338650155/job/145060526206) | dependency L7093 | dependency L126 | compile L7058 | dependency L126 | dependency L126 | Missing Python import |
| 109 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/47220503349/job/144661244863) | assertion L7151 | assertion L841 | compile L7132 | assertion L841 | assertion L841 | Environment test assertion |
| 110 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/47208862194/job/144620626583) | assertion L7152 | assertion L1622 | permissions L7127 | assertion L1622 | assertion L1622 | Environment test assertion |
| 111 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/45777743256/job/139765485502) | compile L11 | unknown | compile L9 | unknown | unknown | Static name error |
| 112 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/45679772085/job/139436981713) | compile L11 | unknown | compile L11 | compile L11 | compile L11 | Type checker diagnostic |
| 113 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/45475068581/job/138733118915) | unknown | network L1588 | permissions L7055 | network L1588 | network L1588 | Filesystem copy failure |
| 114 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51108601191/job/157822856430) | assertion L941 | unknown | compile L947 | assertion L76 | assertion L76 | Snapshot mismatch |
| 115 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51089216853/job/157756649731) | dependency L190 | dependency L42 | compile L198 | dependency L42 | dependency L42 | Missing module |
| 116 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51081323292/job/157728035582) | assertion L39 | timeout L31 | assertion L40 | assertion L39 | assertion L39 | User event assertion |
| 117 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51080373602/job/157723857794) | timeout L51 | unknown | compile L149 | compile L50 | compile L50 | Watcher deadline |
| 118 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51078067105/job/157715628494) | unknown | unknown | network L46 | unknown | unknown | Knip check failed |
| 119 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51072561566/job/157696847119) | assertion L77 | timeout L84 | memory L43 | assertion L77 | assertion L77 | Snapshot mismatch |
| 120 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/50393707933/job/155478074003) | unknown | unknown | compile L30 | unknown | unknown | Ecosystem check failure |
