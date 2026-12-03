# 实验九 自动化接进流水线（选修）

执行与修订日期：2026-12-03。平台任务：将lab1–lab5接进CI，要求能触发、能阻断、能看结果。

仓库：[shm-c/software-testing-lab9-ci](https://github.com/shm-c/software-testing-lab9-ci)。采用GitHub Actions；源码、断言、锁文件和runner均可查看，公开副本已脱敏。

## 1. 五项评分要求与本次证据

| 评分点 | 实际完成与证据 |
|---|---|
| ①金字塔与实际比例 | 单测51、接口22、UI6，共79，比例51:22:6；lab2为设计文档0执行项；分类依据、分母和课程结构取舍见[pyramid.md](pyramid.md) |
| ②push/PR及失败阻断 | 两种事件均真实触发；test-gate必需检查+main保护，管理员也受约束；红PR合并返回405，见第3节 |
| ③真实失败与修复转绿 | 原码CI为71通过2失败；两条失败断言、源码修复diff与同一PR转绿均保留，见第4节 |
| ④耗时前后数字与缓存键 | 同Runner三组成对测试，中位数1.085088s→0.554486s；同SHA API安装4.578323s miss→4.493628s hit；见第5节 |
| ⑤不进主干的测试与时机 | UI夜间/手动；性能独占环境专项，真机授权设备发布前；手动UI已6通过，见pyramid.md |

正式附件为`test.yml`、`pyramid.md`、`run.log`、`report.md`四份。仓库中workflow的真实位置为[.github/workflows/test.yml](https://github.com/shm-c/software-testing-lab9-ci/blob/main/.github/workflows/test.yml)，上传入口的平铺附件test.yml是该文件原文副本。run.log离线保留真实输出，Actions链接用于在线核查。

## 2. 环境、分层与运行方法

GitHub托管ubuntu-latest，actions/setup-python指定Python3.12，依赖版本固定在ci/requirements.lock（pytest、Flask、requests等）；浏览器依赖另在requirements-ui.lock。各作业的实际Runner、解释器与安装输出留在Actions完整日志；本机Windows预检不冒充云端构建。

主干执行lab1=20、lab3=19、lab4=12、lab5=22，共73；UI额外6项，合计79。lab1–5范围没有遗漏可执行测试，lab2是纯设计。单测与接口可并行运行；lab4的Stub/Mock不请求第三方服务，lab5为真实本机HTTP。计数来自收集与云端JUnit核对，完整解释见pyramid.md。

`ci/run_suite.py`为每套件使用独立cwd并清除pytest.ini的隐含addopts。API运行先检查5050空闲，启动自己的Flask进程，轮询就绪，再执行pytest，finally关闭自己的进程。pytest非零返回码直接传给步骤，不使用`continue-on-error`、`|| true`、删除失败断言或xfail。

## 3. 触发、结果查看与合并门禁

[test.yml](.github/workflows/test.yml)声明push、pull_request、workflow_dispatch以及schedule。unit矩阵为lab1/3/4；api为独立job。`test-gate`使用`if: always()`和`needs: [unit, api]`，仅当两者均success才退出0；任何依赖失败、取消或被跳过都会阻断。

main保护实际设置：required status check=`test-gate`、strict=true、enforce_admins=true；要求通过PR合并，required approving reviews=0（个人仓库无需自我审批），强推与删除关闭。保护设置在首轮红构建后建立，后续均经受保护PR合并。

真实验证：[PR #1](https://github.com/shm-c/software-testing-lab9-ci/pull/1)，红版本`911deadf364e27a91d5537be9b802017c3f2ed57`，mergeable_state=`blocked`。在必需检查实际失败后提交合并请求，GitHub返回：

```text
HTTP 405
Required status check "test-gate" is failing.
```

这证明失败产生了合并限制。修复后同一PR状态为clean、mergeable=true，push与pull_request的test-gate均通过，之后正常合并为`304e9e72eac3c20f6913f353c964185d0a50f5c6`，没有关闭保护或管理员绕过。

在Actions页面查看job红绿与步骤日志；每套件always上传pytest.log、JUnit、result.json及安装计时，API/UI另有服务日志，失败时也有证据可下载。artifacts有平台保留期限，关键原文另存本次run.log。

## 4. 一次真实失败构建及修复闭环

| 阶段 | 事件、提交和链接 | 测试结果 |
|---|---|---|
| 首次原码构建 | push，4ba150ee；[run 47016380633](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47016380633) | lab1 20通过、lab3 19通过、lab4 11通过1失败、lab5 21通过1失败；test-gate失败 |
| 失败PR | pull_request，911deadf；[run 47016621134](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47016621134) | 相同两条断言失败，合并被405拒绝 |
| 实现修复 | `21b066fc29e6a42c66324dc74881396365c9a5f6`；[PR构建attempt 1](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47016823709/attempts/1) | 20+19+12+22=73通过，0失败/错误/跳过，test-gate通过 |
| 同SHA复跑 | [attempt 2](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47016823709/attempts/2) | 同样73通过；用于缓存对比，不增加用例库存数 |
| 非主干UI入口 | workflow_dispatch，include_ui=true；[run 47017099189](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47017099189) | 主干73通过+UI6通过，五份JUnit均0失败/错误/跳过 |

### 4.1 lab4：值相等掩盖类型不合规格

输入qty=2、unit_price=10，原实现`total = qty * unit_price`返回整数20。SPEC R6要求total为float；仅`20 == 20.0`无法识别类型差异。真实日志：

```text
tests/test_contract_types.py::test_total_is_float_for_integer_price FAILED
> assert type(order['total']) is float, 'SPEC R6 requires total: float'
E AssertionError: SPEC R6 requires total: float
E assert <class 'int'> is float
E  + where <class 'int'> = type(20)
```

修复`lab4/app/order/service.py`第24行，将乘积显式转为float。原断言保留，修复后12通过。

### 4.2 lab5：0.125的HALF_UP金额规则

商品4单价0.125、数量1，OpenAPI金额规则要求ROUND_HALF_UP到两位，应0.13。原Python `round(..., 2)`得到0.12。真实日志：

```text
tests/test_api.py::test_half_up FAILED
> assert r.json()['amount'] == expected
E assert 0.12 == 0.13
tests/test_api.py:87: AssertionError
```

修复`lab5/app/api.py`，引入Decimal与ROUND_HALF_UP；从字符串价格构造十进制再量化：

```python
total = float(qty * unit_price)  # lab4 total的类型合同
amount = float((Decimal(str(p["price"])) * qty).quantize(
    Decimal("0.01"), rounding=ROUND_HALF_UP))  # lab5金额规则
```

[修复commit](https://github.com/shm-c/software-testing-lab9-ci/commit/21b066fc29e6a42c66324dc74881396365c9a5f6)仅两份实现文件改变（3行新增、2行删除），测试文件与失败前逐字一致。这两条红是原教学实现被断言抓出的规格缺陷；为验证CI门禁，先保留原码复现失败再修复，不能把预期失败当成最终完成。修复只发生于独立CI副本，原实验4/5历史失败记录及课程源码不改写。

## 5. 缓存与并行耗时：真实前后数字

### 5.1 缓存键、同提交冷/热记录

键为`${{ runner.os }}-pip-py3.12-${{ hashFiles('ci/requirements.lock') }}`，缓存路径`~/.cache/pip`，无宽泛restore-keys。OS/Python版本/依赖锁内容共同决定命中；锁文件变化使键变化，避免旧依赖混用。恢复的是下载缓存，每次仍执行pip install，不缓存已安装虚拟环境。

修复前清理了本教学仓库可重建的缓存，随后对同一个修复SHA `21b066fc29e6a42c66324dc74881396365c9a5f6` 的PR构建复跑。存在push与PR并行写缓存，因此第一次PR部分单测已命中，不能把整轮叫作全冷缓存；以下只比较具有明确miss→hit的同名api job依赖安装阶段：

| 观测 | 同一run的attempt | cache_hit原值 | install.json秒数 |
|---|---:|---|---:|
| API冷缓存 | 1 | 空字符串，cache action日志明确not found | 4.578323 |
| API热缓存 | 2 | true | 4.493628 |

安装阶段约4.58s→4.49s，差约0.085s，收益很小，不据此宣称显著加速。两个attempt的活跃job起止跨度分别30s与26s（含job启动/收尾，排除最初排队），也受Runner分配波动影响，不能全部归因于缓存。

### 5.2 并行的同环境成对测量

为避免只靠缓存小幅波动得出结论，另用[benchmark workflow](https://github.com/shm-c/software-testing-lab9-ci/blob/main/.github/workflows/benchmark.yml)在**同一个Runner、同一次依赖安装、同一提交**运行四套件。先串行逐个子进程，再四个子进程并行；做3组，第2组反转先后顺序。每次均执行相同73项，API只有一个服务实例且每组结束即清理，24个套件进程退出码均0。[真实run 47017550749](https://github.com/shm-c/software-testing-lab9-ci/actions/runs/47017550749)，SHA `304e9e72eac3c20f6913f353c964185d0a50f5c6`。

| 组 | 串行秒数 | 并行秒数 | 完成情况 |
|---|---:|---:|---|
| 1 | 1.406925 | 0.573579 | 四套件退出码均0 |
| 2 | 1.085088 | 0.554486 | 四套件退出码均0 |
| 3 | 1.063159 | 0.540166 | 四套件退出码均0 |
| 中位数 | 1.085088 | 0.554486 | 3组成对原始计时见run.log |

测试执行段中位数 **1.085s→0.554s，减少48.90%**。计时从启动套件子进程前到全部结束后，含API服务启动/清理与pytest，不含依赖安装、Actions排队、Runner启动、artifact上传。这是执行段的受控对比，不能写成整个云端流水线只需0.55秒，也不是对未来耗时的保证。主workflow采用四个独立job，实际完整构建仍以Actions页面及日志时间为准。

## 6. 主干取舍、结论与人工责任

详见pyramid.md：UI每日定时或手动；性能在独占环境夜间/发布前专项；真机和真实第三方服务在授权环境发布前执行；故障注入对照另作审计，不混入正常通过率。本次手动UI已经真实通过，定时设置存在，不虚构尚未发生的定时运行。

已实现两种事件触发、失败返回码传播、必需状态检查、真实红→绿和离线可读证据。主干73绿只说明本仓库当前功能合同通过；不能证明真实短信、设备、生产容量或全站UI均已验收。人工负责测试分层与关键场景取舍、规格预期是否正确、失败根因是否解释充分、发布前UI/性能/真机结果接收。自动门禁不会替代这些判断。

## 7. AI辅助与任务版本说明

ChatGPT于2026-12-03辅助整理CI副本、workflow、执行脚本、日志核对和报告；本次数字来自GitHub实际运行与下载的原始artifact，未编造CI、手工操作或本人签名。此前提交的audit_table等五份文件属于另一版“审AI”任务，不能回答本入口的五个评分点，已移出正式实验9提交目录并另存内部备份。本次以用户从实际作业入口提供的“自动化接进流水线”题面为准。

公开仓库只含脱敏教学代码、测试、技术说明与CI输出；姓名学号只填写在本地课程报告，不上传录像、成绩截图、聊天记录或Git凭据。

## 8. 交付与核查入口

- [test.yml](.github/workflows/test.yml)：正式工作流原文；仓库实际位置见第1节。
- [pyramid.md](pyramid.md)：三层比例、分类、主干排除范围和替代时机。
- [run.log](run.log)：带run URL/SHA/attempt的真实失败与通过原文、JUnit、缓存与并行计时、合并阻断响应。
- [PR #1](https://github.com/shm-c/software-testing-lab9-ci/pull/1)：保留失败、修复和受保护合并全过程。

最终评分仍由教师依据题面与证据判断。本报告不把文件存在或脚本结构检查写成评分已达标。
