# Failed job results

See the [sampling and scoring notes](METHOD.md) before interpreting these numbers. Each link below opens a public job. The local evaluation passed the same normalized step to both classifiers. Neither received the reference answer.

| Metric | Qwen 2.5 3B | Rules |
| --- | ---: | ---: |
| All jobs, including correct abstentions | 45/138 (32.6%) | 65/138 (47.1%) |
| Supported cases, category correct | 31/73 (42.5%) | 19/73 (26.0%) |
| Supported cases, category and reference line correct | 12/73 (16.4%) | 13/73 (17.8%) |
| Supported cases, abstained | 0/73 (0.0%) | 23/73 (31.5%) |
| Unsupported or unclear, correctly abstained | 14/65 (21.5%) | 46/65 (70.8%) |
| Unsupported or unclear, assigned a category | 51/65 (78.5%) | 19/65 (29.2%) |

## Where each classifier helped

Category matches on supported failures, counting abstentions as misses.

| Reference or input group | Qwen 2.5 3B | Rules |
| --- | ---: | ---: |
| assertion | 6/31 (19.4%) | 9/31 (29.0%) |
| compile | 8/13 (61.5%) | 1/13 (7.7%) |
| dependency | 14/16 (87.5%) | 0/16 (0.0%) |
| network | 1/1 (100.0%) | 0/1 (0.0%) |
| permissions | 1/5 (20.0%) | 2/5 (40.0%) |
| timeout | 1/7 (14.3%) | 7/7 (100.0%) |
| Up to 250 lines | 22/39 (56.4%) | 11/39 (28.2%) |
| Over 250 lines | 9/34 (26.5%) | 8/34 (23.5%) |
| Within the API character limit | 29/60 (48.3%) | 17/60 (28.3%) |
| Over the API character limit | 2/13 (15.4%) | 2/13 (15.4%) |
| Ollama truncated the prompt | 15/55 (27.3%) | 13/55 (23.6%) |
| No prompt truncation warning | 16/18 (88.9%) | 6/18 (33.3%) |

Both classifiers got 5 categories right. Only Qwen got 26 right, only rules got 14 right, and both missed 28.

## All jobs

Each number after a category denotes a one-based line in the normalized step. The reference column for an unknown case explains the abstention. Unknown cases have no scored reference line. Some jobs have multiple valid citations, so strict matches can undercount useful evidence.

| Case | Job | Reference | Qwen | Rules | Reason |
| ---: | --- | --- | --- | --- | --- |
| 1 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/51143810462/job/157946541767) | assertion L206 | permissions L130 | unknown | Unexpected pytest collection count |
| 2 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/51093775783/job/157770910068) | timeout L53 | timeout L52 | timeout L53 | Operation aborted at timeout |
| 3 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/51040543754/job/157589623943) | timeout L335 | permissions L12 | timeout L308 | Debugger prompt exceeded pexpect deadline |
| 4 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/51038680893/job/157580983598) | dependency L250 | dependency L253 | unknown | Dependency file could not be resolved |
| 5 | [pytest-dev/pytest](https://github.com/pytest-dev/pytest/actions/runs/51011701092/job/157492880572) | assertion L156 | assertion L295 | dependency L166 | Import diagnostic failed an output matcher |
| 6 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51754567266/job/159995072874) | unknown | permissions L6867 | unknown | Documentation warnings treated as errors |
| 7 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51753773775/job/159992490840) | compile L29 | compile L27 | unknown | Missing indentation in a function body |
| 8 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51719632012/job/159882914762) | compile L63 | compile L63 | unknown | Static checker rejected an argument type |
| 9 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51717329041/job/159888085425) | unknown | permissions L546 | unknown | Deprecation warning promoted to a test error |
| 10 | [pandas-dev/pandas](https://github.com/pandas-dev/pandas/actions/runs/51697478520/job/159810584062) | assertion L993 | permissions L1218 | assertion L993 | DataFrame column attributes differed |
| 11 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/51747627042/job/159974980059) | unknown | unknown | unknown | Coverage below the required threshold |
| 12 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/51609630012/job/159518406864) | unknown | unknown | unknown | Explicit exit with no underlying diagnostic |
| 13 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/51121431353/job/157867979021) | timeout L467 | compile L451 | timeout L85 | Pytest time limit exceeded |
| 14 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/51061103311/job/157660636197) | unknown | compile L1244 | unknown | Incomplete coverage |
| 15 | [fastapi/fastapi](https://github.com/fastapi/fastapi/actions/runs/51056160664/job/157640409479) | assertion L142 | assertion L115 | timeout L1 | Generated OpenAPI schema differed |
| 16 | [pallets/flask](https://github.com/pallets/flask/actions/runs/37632626982/job/112830562987) | unknown | dependency L65 | unknown | Deprecated ImmutableDict triggered a warning on import |
| 17 | [pallets/flask](https://github.com/pallets/flask/actions/runs/37632508911/job/112830134242) | unknown | dependency L74 | unknown | Deprecated ImmutableDict triggered a warning on import |
| 18 | [pallets/flask](https://github.com/pallets/flask/actions/runs/37631414474/job/112826354929) | unknown | dependency L64 | unknown | Deprecated ImmutableDict triggered a warning on import |
| 19 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51841278416/job/160272396311) | unknown | unknown | unknown | No eligible artifact for a workflow |
| 20 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51826436005/job/160224991409) | unknown | permissions L368 | timeout L60 | Segmentation fault without evidence of memory exhaustion |
| 21 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51826161127/job/160224114366) | unknown | unknown | unknown | Missing workflow artifact |
| 22 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51797074399/job/160131453009) | assertion L413 | permissions L46 | timeout L55 | Missing alias in signature parameters |
| 23 | [pydantic/pydantic](https://github.com/pydantic/pydantic/actions/runs/51792452516/job/160116763486) | unknown | unknown | unknown | Missing workflow artifact |
| 24 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51803103747/job/160150735137) | assertion L61 | compile L73 | assertion L61 | Module output differed from expected text |
| 25 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51719987916/job/159884151814) | timeout L32 | compile L11 | timeout L32 | Timed out waiting for an HMR log message |
| 26 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51685108899/job/159769726099) | unknown | permissions L123 | timeout L19 | Runtime TypeError calling Map.groupBy |
| 27 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51684528717/job/159767815202) | assertion L54 | compile L53 | assertion L54 | Source forwarding output was empty |
| 28 | [vitejs/vite](https://github.com/vitejs/vite/actions/runs/51677632428/job/159745145308) | assertion L32 | compile L32 | assertion L32 | Initial attribute value was empty |
| 29 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51874570906/job/160379388742) | unknown | compile L294 | unknown | Missing reports at merge time |
| 30 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51854315957/job/160314234958) | assertion L475 | compile L600 | unknown | Accessibility snapshot did not match |
| 31 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51854287108/job/160314144620) | assertion L475 | compile L666 | unknown | Accessibility snapshot mismatch |
| 32 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51854234724/job/160313986918) | assertion L409 | memory L588 | timeout L477 | Certificate response did not match expectation |
| 33 | [microsoft/playwright](https://github.com/microsoft/playwright/actions/runs/51854047884/job/160313379520) | unknown | network L24 | unknown | No report files to merge |
| 34 | [python/cpython](https://github.com/python/cpython/actions/runs/51871678315/job/160370124766) | unknown | unknown | unknown | Required feature review was absent |
| 35 | [python/cpython](https://github.com/python/cpython/actions/runs/51863151119/job/160361970042) | unknown | compile L44 | unknown | Upstream macOS check failed without diagnostic |
| 36 | [python/cpython](https://github.com/python/cpython/actions/runs/51853498505/job/160311590839) | unknown | unknown | unknown | Required feature review missing |
| 37 | [python/cpython](https://github.com/python/cpython/actions/runs/51845327083/job/160285340919) | unknown | unknown | unknown | Required feature review missing |
| 38 | [python/cpython](https://github.com/python/cpython/actions/runs/51844808005/job/160301069668) | unknown | compile L44 | unknown | Upstream macOS check failed without diagnostic |
| 39 | [django/django](https://github.com/django/django/actions/runs/51835252489/job/160253126525) | unknown | unknown | unknown | Pull request quality check failure without diagnostic |
| 40 | [django/django](https://github.com/django/django/actions/runs/51786641569/job/160098193100) | unknown | compile L15 | unknown | Documentation reference warning during spelling check |
| 41 | [django/django](https://github.com/django/django/actions/runs/51738502352/job/159943685771) | unknown | permissions L98 | unknown | Pull request quality check failure without diagnostic |
| 42 | [django/django](https://github.com/django/django/actions/runs/51737474201/job/159940377678) | unknown | permissions L98 | unknown | Pull request quality check failure without diagnostic |
| 43 | [django/django](https://github.com/django/django/actions/runs/51727926558/job/159909877544) | unknown | dependency L1 | unknown | Pull request quality check failure without diagnostic |
| 44 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51872169540/job/160371721502) | unknown | compile L23 | unknown | Linter rejected changes |
| 45 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51790071494/job/160109137165) | unknown | permissions L325 | unknown | Missing changelog entry |
| 46 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51668099718/job/159713436291) | unknown | permissions L250 | unknown | Missing changelog entry |
| 47 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51581802958/job/159425418335) | unknown | unknown | unknown | Missing changelog entry |
| 48 | [scikit-learn/scikit-learn](https://github.com/scikit-learn/scikit-learn/actions/runs/51578710977/job/159415093312) | unknown | unknown | unknown | Changelog number did not match pull request |
| 49 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51871773166/job/160370427538) | unknown | compile L1704 | timeout L395 | Runtime list index out of range |
| 50 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51871479159/job/160369720550) | dependency L42 | dependency L40 | timeout L9 | Torch could not be imported |
| 51 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51871477041/job/160369685383) | dependency L42 | dependency L40 | timeout L9 | Missing torch module |
| 52 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51867180877/job/160355527415) | unknown | compile L49 | timeout L25 | Linter requires a corresponding test file |
| 53 | [huggingface/transformers](https://github.com/huggingface/transformers/actions/runs/51866772253/job/160354239743) | unknown | compile L60 | timeout L34 | Linter requires corresponding tests |
| 54 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/51767887860/job/160038062308) | timeout L65 | network L65 | timeout L65 | SSH connection timed out |
| 55 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/51755376120/job/159997803797) | dependency L276 | dependency L325 | unknown | No compatible version met the required minimum |
| 56 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/51154271273/job/157982615540) | unknown | memory L2063 | dependency L1915 | Documentation subprocess exited without a specific diagnostic |
| 57 | [spring-projects/spring-boot](https://github.com/spring-projects/spring-boot/actions/runs/50801294782/job/156775792511) | assertion L382 | database L471 | assertion L382 | Native app test assertion failed |
| 58 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/51854358232/job/160314373213) | permissions L891 | dependency L904 | permissions L78 | Private dependency source rejected authentication |
| 59 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/51674634163/job/159735098557) | permissions L890 | dependency L897 | permissions L77 | Authentication failed for private package source |
| 60 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/51614819851/job/159545714394) | unknown | compile L2842 | unknown | Invalid user code exception in a Gradle test |
| 61 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/51589441727/job/159464903742) | unknown | compile L2755 | dependency L2662 | API change ordering check failed |
| 62 | [gradle/gradle](https://github.com/gradle/gradle/actions/runs/51518473825/job/159222278740) | assertion L2721 | compile L3057 | unknown | Spock condition failed in a lockfile test |
| 63 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/51852303542/job/160307772487) | assertion L5451 | compile L5450 | permissions L903 | Shared storage garbage collection values differed |
| 64 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/51832513792/job/160244378343) | assertion L5480 | compile L18 | permissions L896 | Restored storage stderr differed from the fixture |
| 65 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/51611585584/job/159524931617) | unknown | compile L665 | unknown | Crate version bump missing |
| 66 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/51496767032/job/159145430981) | assertion L5404 | compile L48 | permissions L902 | Library scaffolding values differed |
| 67 | [rust-lang/cargo](https://github.com/rust-lang/cargo/actions/runs/51224743759/job/158223154559) | assertion L5464 | compile L23 | permissions L924 | Generated project snapshot differed |
| 68 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51875701873/job/160383074076) | unknown | network L78 | unknown | HTTP 503 without a specific transport cause |
| 69 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51865502987/job/160350169646) | unknown | compile L19 | unknown | Required commit sign-off missing |
| 70 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51852292328/job/160307809519) | unknown | network L74 | unknown | HTTP 503 without evidence of transport failure |
| 71 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51823952611/job/160218257986) | network L1661 | network L1658 | timeout L12 | Listener could not bind an occupied port |
| 72 | [nodejs/node](https://github.com/nodejs/node/actions/runs/51816603889/job/160193667520) | unknown | compile L17 | unknown | Missing commit sign-off |
| 73 | [golang/go](https://github.com/golang/go/actions/runs/50885951668/job/157069507107) | dependency L111 | dependency L110 | unknown | Requested Go toolchain unavailable |
| 74 | [golang/go](https://github.com/golang/go/actions/runs/48849866109/job/150212113451) | dependency L153 | dependency L153 | unknown | Requested Go toolchain unavailable |
| 75 | [golang/go](https://github.com/golang/go/actions/runs/48186738784/job/147903673022) | dependency L114 | dependency L105 | network L97 | Requested Go toolchain unavailable |
| 76 | [golang/go](https://github.com/golang/go/actions/runs/47417011590/job/145335307997) | dependency L154 | dependency L153 | network L137 | Requested Go toolchain unavailable |
| 77 | [golang/go](https://github.com/golang/go/actions/runs/47226561116/job/144682294885) | dependency L115 | dependency L115 | unknown | Requested Go toolchain unavailable |
| 78 | [denoland/deno](https://github.com/denoland/deno/actions/runs/51767556251/job/160037005957) | unknown | memory L2233 | timeout L408 | Runner shutdown interrupted the job |
| 79 | [denoland/deno](https://github.com/denoland/deno/actions/runs/51355623066/job/158723022260) | unknown | compile L4801 | timeout L991 | Test runner reported a single failure without specific cause |
| 80 | [denoland/deno](https://github.com/denoland/deno/actions/runs/51304866816/job/158488875230) | unknown | memory L2236 | timeout L404 | Runner shutdown interrupted the job |
| 81 | [denoland/deno](https://github.com/denoland/deno/actions/runs/51093623815/job/157770924926) | unknown | network L236 | unknown | Missing filesystem path without a specific package diagnostic |
| 82 | [denoland/deno](https://github.com/denoland/deno/actions/runs/51025353789/job/157535473432) | dependency L4496 | dependency L4508 | timeout L1728 | Crate update could not resolve dependencies |
| 83 | [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss/actions/runs/48361696790/job/148509686964) | assertion L88 | assertion L93 | assertion L88 | Upgrade result differed from expected value |
| 84 | [tailwindlabs/tailwindcss](https://github.com/tailwindlabs/tailwindcss/actions/runs/48358815288/job/148500130260) | assertion L168 | assertion L191 | assertion L168 | Generated upgrade output differed |
| 85 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51868933643/job/160361141626) | unknown | network L48 | unknown | Hook prevented an empty commit |
| 86 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51864437683/job/160351983850) | unknown | compile L13 | timeout L27 | Runtime TypeError reading bind |
| 87 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51851821885/job/160306826929) | unknown | memory L10317 | timeout L14 | Scaffolding subprocess returned nonzero status |
| 88 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51836470404/job/160257183188) | compile L944 | compile L6 | timeout L19 | TypeScript rejected a removed compiler option |
| 89 | [vercel/next.js](https://github.com/vercel/next.js/actions/runs/51793395084/job/160120376036) | timeout L506 | compile L11 | timeout L9 | Cache test exceeded its deadline |
| 90 | [react/react](https://github.com/react/react/actions/runs/51868050390/job/160358280784) | unknown | network L18 | timeout L8 | Artifact download blocked by upstream failed build |
| 91 | [react/react](https://github.com/react/react/actions/runs/51758001532/job/160006270191) | assertion L46 | memory L125 | timeout L31 | Console output failed a test expectation |
| 92 | [react/react](https://github.com/react/react/actions/runs/51742081325/job/159955312917) | permissions L60 | permissions L60 | timeout L45 | Java setup received HTTP 403 |
| 93 | [react/react](https://github.com/react/react/actions/runs/51738382196/job/159943448561) | compile L233 | compile L233 | timeout L8 | Static checker found a missing property |
| 94 | [react/react](https://github.com/react/react/actions/runs/51735893527/job/159935502996) | compile L257 | compile L252 | timeout L8 | Static checker rejected a cast |
| 95 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51802597554/job/160149207032) | dependency L110 | permissions L128 | unknown | Lockfile out of date |
| 96 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51802549121/job/160149108109) | unknown | permissions L1098 | unknown | Lockfile rejected by policy |
| 97 | [microsoft/vscode](https://github.com/microsoft/vscode/actions/runs/51802348016/job/160148249450) | unknown | dependency L186 | unknown | All update candidates excluded by configuration |
| 98 | [encode/httpx](https://github.com/encode/httpx/actions/runs/51636232316/job/159607504331) | compile L25 | compile L25 | unknown | Static checker reported missing transport attribute |
| 99 | [encode/httpx](https://github.com/encode/httpx/actions/runs/51457063253/job/159012675467) | unknown | timeout L25 | unknown | Coverage threshold missed |
| 100 | [encode/httpx](https://github.com/encode/httpx/actions/runs/50755603383/job/156622337465) | compile L25 | compile L25 | unknown | Redundant cast rejected by type checker |
| 101 | [encode/httpx](https://github.com/encode/httpx/actions/runs/50753619488/job/156615976258) | unknown | compile L28 | unknown | Line length limit exceeded |
| 102 | [encode/httpx](https://github.com/encode/httpx/actions/runs/50620941518/job/156198211563) | unknown | compile L29 | unknown | Formatter requested changes |
| 103 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/51384552037/job/158762941330) | assertion L6992 | compile L7026 | dependency L4430 | Expected exception was absent |
| 104 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/51279629326/job/158404081687) | assertion L7095 | permissions L12 | assertion L2642 | Solver count exceeded a test bound |
| 105 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/51035162687/job/157569283453) | unknown | permissions L8617 | dependency L181 | Runtime attribute lookup failed |
| 106 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/51002709436/job/157459555165) | assertion L7067 | assertion L7487 | network L782 | Expected package missing from solver result |
| 107 | [python-poetry/poetry](https://github.com/python-poetry/poetry/actions/runs/50585485930/job/156087749936) | unknown | compile L10 | network L1801 | Clone failed without a confirmed cause |
| 108 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51817037595/job/160195038470) | compile L16 | compile L16 | compile L16 | Shell parser rejected XML content |
| 109 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51780539661/job/160078872645) | assertion L71 | assertion L75 | assertion L71 | Shard validation message differed from expectation |
| 110 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51496347443/job/159144352746) | assertion L602 | memory L591 | timeout L53 | Timeout hook snapshot mismatch |
| 111 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51380796284/job/158749972306) | timeout L77 | compile L5 | timeout L77 | Inspector test exceeded five seconds |
| 112 | [vitest-dev/vitest](https://github.com/vitest-dev/vitest/actions/runs/51372523964/job/158721106921) | assertion L122 | compile L124 | unknown | Browser trace snapshot mismatch |
| 113 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/51703254515/job/159829484810) | unknown | compile L7 | unknown | Formatting check failed |
| 114 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/51039235397/job/157582861401) | compile L65 | memory L99 | assertion L65 | Parser rejected assignment target |
| 115 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/51037351825/job/157576456883) | compile L63 | memory L63 | assertion L63 | Parser rejected assignment target |
| 116 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/51035610310/job/157570504348) | compile L63 | memory L63 | assertion L63 | Parser rejected assignment target |
| 117 | [eslint/eslint](https://github.com/eslint/eslint/actions/runs/51035551353/job/157570314516) | compile L63 | memory L76 | assertion L63 | Parser rejected assignment target |
| 118 | [pnpm/pnpm](https://github.com/pnpm/pnpm/actions/runs/51815622508/job/160190549131) | assertion L9104 | permissions L12 | timeout L488 | Test entered a slot required to stay unavailable |
| 119 | [pnpm/pnpm](https://github.com/pnpm/pnpm/actions/runs/51779563706/job/160075591053) | assertion L23630 | compile L10 | timeout L33 | Version tarball count differed |
| 120 | [pnpm/pnpm](https://github.com/pnpm/pnpm/actions/runs/51725327789/job/159901485339) | assertion L613 | permissions L1005 | timeout L254 | Peer provider mismatch |
| 121 | [pnpm/pnpm](https://github.com/pnpm/pnpm/actions/runs/51717800878/job/159876977256) | unknown | compile L42 | compile L1043 | Rust lint file length limit |
| 122 | [pnpm/pnpm](https://github.com/pnpm/pnpm/actions/runs/51694686815/job/159801361643) | unknown | unknown | unknown | No open pull request matched the commit |
| 123 | [tokio-rs/tokio](https://github.com/tokio-rs/tokio/actions/runs/51865067049/job/160349502231) | dependency L133 | dependency L133 | unknown | Version constraint on Rust compiler unmet |
| 124 | [tokio-rs/tokio](https://github.com/tokio-rs/tokio/actions/runs/51863003450/job/160342661629) | dependency L188 | compile L185 | unknown | Version constraint on Rust compiler unmet |
| 125 | [tokio-rs/tokio](https://github.com/tokio-rs/tokio/actions/runs/51861862335/job/160339296609) | dependency L133 | dependency L133 | unknown | Version constraint on Rust compiler unmet |
| 126 | [tokio-rs/tokio](https://github.com/tokio-rs/tokio/actions/runs/51852918703/job/160310584529) | dependency L133 | dependency L133 | unknown | Version constraint on Rust compiler unmet |
| 127 | [tokio-rs/tokio](https://github.com/tokio-rs/tokio/actions/runs/51851695026/job/160307056217) | dependency L133 | dependency L133 | unknown | Version constraint on Rust compiler unmet |
| 128 | [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib/actions/runs/51710258205/job/159852482783) | assertion L197 | compile L3496 | timeout L19 | Image difference exceeded tolerance |
| 129 | [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib/actions/runs/51670616941/job/159721798519) | unknown | compile L95 | unknown | Lint check for blank lines failed |
| 130 | [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib/actions/runs/51633956033/job/159599881802) | unknown | unknown | unknown | Pull request label gate |
| 131 | [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib/actions/runs/51516142573/job/159208796942) | unknown | compile L1878 | timeout L14 | Python subprocess aborted without a supported cause |
| 132 | [matplotlib/matplotlib](https://github.com/matplotlib/matplotlib/actions/runs/51513468186/job/159200176884) | unknown | unknown | unknown | Pull request label gate |
| 133 | [astral-sh/uv](https://github.com/astral-sh/uv/actions/runs/51850318196/job/160301740165) | permissions L220 | compile L198 | unknown | Authentication failed while publishing image |
| 134 | [astral-sh/uv](https://github.com/astral-sh/uv/actions/runs/51769912994/job/160046052929) | unknown | memory L7 | timeout L281 | Rust toolchain selection not configured |
| 135 | [astral-sh/uv](https://github.com/astral-sh/uv/actions/runs/51768682998/job/160042256685) | unknown | memory L5414 | timeout L281 | Rust toolchain selection not configured |
| 136 | [astral-sh/uv](https://github.com/astral-sh/uv/actions/runs/51590446962/job/159454716717) | permissions L219 | compile L218 | unknown | Invalid credential during image publication |
| 137 | [astral-sh/uv](https://github.com/astral-sh/uv/actions/runs/51375141809/job/158731015698) | assertion L3912 | compile L13 | timeout L501 | Error message differed from sync snapshot |
| 138 | [sqlalchemy/sqlalchemy](https://github.com/sqlalchemy/sqlalchemy/actions/runs/49772161812/job/153553594691) | compile L144 | memory L157 | unknown | Type checker rejected unused ignore comment |
