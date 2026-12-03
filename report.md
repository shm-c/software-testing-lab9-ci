# 实验九 自动化接进流水线 实验报告

状态：待GitHub Actions真实运行与仓库必需状态检查配置。此稿不可作为已完成的CI证据提交。

Technical CI evidence draft. Updated: 2026-12-03.

## 1. 目的与依据

本次采用平台“自动化接进流水线”题面及五项评分点；原独立“审AI”任务包对应另一版本，旧五附件保留在原位置，不计为本题交付。CI仓库从lab1–5测试复制，另保留lab8六例供分层与夜间回归；原实验1–8被测源码及其历史结果不修改。

## 2. 测试金字塔

实际收集单测51、接口22、UI6，共79，比例51:22:6；计算与排除项见pyramid.md。主干必需门禁73项，UI定时或手动触发。不是套用70/20/10经验比例。

## 3. workflow触发与合并阻断

.github/workflows/test.yml同时声明push、pull_request，另有定时与手动触发。unit矩阵分lab1/3/4，API独立job；测试返回码直接作为步骤结果，没有|| true或continue-on-error。API启动前检查端口空闲，只管理自己的进程，等待5050就绪后执行，退出时清理。

test-gate使用if: always()并needs unit/api，任一不是success都会非零退出。仓库还必须将test-gate加入main分支的required status checks，禁止绕过；仅有失败的YAML不能等同于已配置禁止合并。当前没有远端仓库，因此这一设置及PR实际被阻断仍待完成。

## 4. 失败与修复：已完成本地预检，待CI复现

本地预检完整输出在run.log，明确标LOCAL PREFLIGHT；不能当GitHub/act运行日志。

| 阶段 | lab1 | lab3 | lab4 | lab5 |
|---|---|---|---|---|
| 原始副本 | 20通过 | 19通过 | 11通过1失败 | 21通过1失败 |
| 仅修CI副本后 | 20通过 | 19通过 | 12通过 | 22通过 |

lab4失败于test_total_is_float_for_integer_price的type(total) is float：整数2×10原返回20(int)，R6要求float。CI副本改为float(qty*unit_price)。
lab5失败于test_half_up的amount==expected：0.125按HALF_UP应0.13，原round得到0.12。CI副本使用Decimal(str(price))*qty后quantize(0.01,ROUND_HALF_UP)。没有改断言迎合错误，没有xfail。

两个本地提交分别保留未修复版与修复版；下一步须将未修复提交触发真实红构建，再推修复触发绿构建，记录run URL、提交SHA、失败栈、结果与必需检查。尚无CI run URL或云端结果。

## 5. 缓存和耗时测量

pip缓存键为runner.os + Python3.12 + hashFiles(ci/requirements.lock)，缓存~/.cache/pip下载内容，不缓存已安装虚拟环境，锁文件改变即换键。unit与api使用相同锁和键；即便恢复缓存也运行pip install确保安装完成。

ci/install_deps.py用perf_counter测实际依赖安装阶段并记录cache_hit、秒数与返回码，写入artifact和Step Summary。用同一提交、同种Runner至少跑首次miss与后续hit两次，引用这两次install.json；整体workflow耗时另按Actions实际时间记录，不能将依赖阶段节省直接称整个CI节省。

当前未接入GitHub，所以冷/热缓存秒数均未测，不能填写示例4m10s→1m35s。本地测试时长也不能代替CI缓存数字。

## 6. 结果查看与验收清单

每个job在always条件下上传pytest.log、JUnit、服务日志、result.json及install.json；失败也能下载。主干准入看test-gate；UI失败不进入主干gate，但须发布前核读并处理。

| 评分点 | 已准备/已验证 | 仍待真实平台证据 |
|---|---|---|
| 分层实际比例 | 79项已收集，51:22:6已核算 | 新Runner的收集与执行结果复核 |
| push/PR与阻断 | workflow和非零传播代码已完成 | GitHub真实触发、required check配置及失败PR阻断 |
| 真实失败修复转绿 | 本地原码两红、CI副本修复后73绿，原文保留 | 相同两提交的真实CI红/绿run链接和摘录 |
| 缓存前后数字/键 | 锁文件、缓存键、测时脚本已完成 | 同提交miss/hit两次真实数字 |
| 主干取舍 | pyramid明确UI/性能/真机及替代时机 | 定时/手动UI运行记录与发布接收 |

## 7. 参考

GitHub状态检查：https://docs.github.com/en/pull-requests/reference/status-checks
GitHub缓存实现：https://github.com/actions/cache

本稿按实际进度填写。GitHub登录、仓库创建和真实运行完成后，再替换此状态与待填项并整理正式附件；不把当前准备稿说成已达标。
