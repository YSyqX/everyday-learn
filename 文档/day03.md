# Day 3 · 故障分类与有限重试
2027-01-01 | 原生 Python | 无需 API 密钥

## Agent（60 分钟）

### 1. 原理（15 分钟）
昨天已经能把错误返回给模型，但并非所有错误都适合重试。
今天使用只读工艺时间查询作为练习，模拟三种典型情况。

| 错误 | 本练习的策略 | 意义 |
|---|---|---|
| TimeoutError | retry | 临时故障，原参数不变，有限重试 |
| KeyError / unknown_tool | repair | 参数或工具名错误，需要修正 |
| PermissionError、其他未知异常 | stop | 停止当前调用，避免无意义重试 |

这张表仅适用于我们的模拟工具；真实系统要根据错误来源、业务约束和操作是否可以安全重复决定策略。例如支付、发邮件等有副作用的操作不能因超时就盲目重试。

复习：e 是异常对象，type(e).__name__ 返回异常类型的名称字符串，str(e) 返回异常的文字信息。

两个不同的限制：
- max_retries=2：1 次初始调用 + 2 次额外重试，合计最多 3 次工具调用。
- max_steps=3：外部 Agent 最多进行三轮模拟决策，每轮可以执行自己的有限重试。

### 2. 动手（35 分钟）
将 day03.py 放入 E:/Python/每日学习/文档，打开并阅读。
第一步：阅读 lookup_time。SIM 字典用来模拟临时故障与权限错误，不涉及真实网络。
第二步：完成 TODO 1，使用 result["error"] 判定策略。
第三步：完成 TODO 2，在 execute_with_retry 中决定何时返回，何时让循环继续。
将对应的 raise NotImplementedError 占位行替换掉，不要仅在它后面追加代码。

运行（PowerShell，在文件所在目录）：

```powershell
python day03.py
```

四组内置测试的验收标准：
1. 参数纠错：2 次调用，返回 12。
2. 临时故障：2 次超时，再成功，共 3 次调用。
3. 权限错误：1 次调用即停止。
4. 耗尽重试：3 次调用均失败后停止。
看到「全部实验通过」后，提交两处 TODO 代码和终端结果。

### 3. 复盘（10 分钟）
思考：max_retries=2 时，如果第三次仍然超时，为什么不能继续调用？参数错误为什么不宜原样重试？
实际使用中还会加入等待时间、指数退避、超时预算等；今天先理解最核心的次数边界。

## 英语（10 分钟）
3 分钟词汇：
- temporary 临时的
- retry 重试
- recover 恢复
- permission 权限
- failure 故障（名词），fail 失败（动词）

4 分钟阅读：翻译下面这句话。
"If the failure is temporary, the agent retries the request. If access is denied, it stops."

3 分钟表达：用英文描述「我正在学习如何处理工具调用失败，以及何时重试。」尽量使用 handle、tool call failures 和 retry。
提交中文翻译与英文表达，不需要查答案。
