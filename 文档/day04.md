# Day 4 · 工具参数校验
2027-01-02 | Agent 开发（60 分钟）+ 英语（10 分钟）

## 1. 代码整体作用与流程（15 分钟）

今天把昨天的工艺时间查询工具升级为：先校验参数，符合规范才执行工具。

输入：模拟模型的调用请求，例如 {"tool": "lookup_time", "args": {"step": "assembly"}}。
输出：统一的成功/失败结果，以及底层工具实际执行次数。

```text
模型提出调用请求（固定字典模拟）
                 ↓
execute_tool：工具名存在吗？
                 ↓
validate_lookup_args：参数合法吗？
        ↓ 合法                    ↓ 不合法
lookup_time：查询时间        返回 invalid_arguments
        ↓                          （不执行工具）
成功结果或 tool_error
```

| 代码部分 | 职责 |
|---|---|
| SCHEMA | 告诉模型有哪些参数、类型、取值要求；描述与执行分开 |
| TOOLS | 工具名称及真实函数的映射 |
| validate_lookup_args | 在执行前校验参数；通过返回 None，否则返回错误原因字符串 |
| execute_tool | 分发工具、根据校验结果决定是否执行、捕获执行异常 |
| lookup_time | 只负责实际查询工序耗时 |
| test_case | 验证结果与实际调用次数，确保被拒绝的请求没有真正执行 |

### 先追踪两个例子

合法输入 {"step": "assembly"}：
执行器确认工具名 → 校验通过 → 将参数通过 **args 解包，调用 lookup_time(step="assembly") → CALL_LOG 增加一次 → 返回 12。

错误输入 {"step": "unknown"}：
昨天它进入工具后触发 KeyError；今天参数检查应该先拒绝 → 返回 invalid_arguments → CALL_LOG 不增加。

重要区别：如果参数是合法的 assembly，但工具内部时间表缺失 assembly，同样可能发生 KeyError。此时不是模型参数错误，应返回 tool_error，并排查工具自身。Day 3 按 KeyError 分类的做法只适用于昨天那个特定模拟场景。

SCHEMA 是给模型看的描述，并非 Python 自动校验器。今天手动实现与该描述匹配的检查。真实系统中也可以采用 JSON Schema 校验库或 Pydantic。

## 2. 动手（35 分钟）

下载 day04.py，放入学习目录，用 VS Code 打开。代码已按职责和执行顺序添加注释。建议先阅读文件结尾的测试，再从 execute_tool 往上追踪。

仅补全 validate_lookup_args 中的 TODO。结构检查（是否字典、必填字段、多余字段）已经提供，你要检查 step 的类型和允许的取值。
- 非字符串：返回错误信息字符串。
- 工序不在 ALLOWED_STEPS：返回错误信息字符串。
- 通过所有检查：返回 None。

提示：isinstance(value, str) 可以判断 Python 值是否为字符串；in 可以判断是否属于给定列表。
把 raise NotImplementedError 占位行替换掉。

运行（在文件所在目录或 VS Code 中直接运行）：

```powershell
python day04.py
```

## 3. 复盘（10 分钟）

验收（七组测试）：
- 合法参数：成功、值 12、actual_calls=1。
- 不存在的工序、错误类型、缺少字段、多余字段：invalid_arguments、actual_calls=0。
- 未知工具：unknown_tool、actual_calls=0。
- 工具内部故障：tool_error、actual_calls=1，exception 为 KeyError。
- 最后看到「全部实验通过」。

提交 TODO 函数及输出即可。

思考：为什么同样是 KeyError，昨天的无效工序与今天的工具内部缺失数据，不能都采用同一种修复策略？通过校验的参数也不代表工具一定能成功。
扩展（可选）：当后续接回 Day 3 的 Agent Loop 时，invalid_arguments 应交给模型修正参数，而不是原样重试。

## 英语（10 分钟）

3 分钟：validate（校验）、argument（参数）、reject（拒绝）、invalid（无效的）、before（在……之前）。

4 分钟：将下面两句翻译成中文。
"The program validates the arguments before calling the tool. It rejects invalid arguments without executing the tool."

3 分钟：用英语表达「我正在学习如何校验工具参数以及何时拒绝调用。」尝试使用昨天的 how to / when to 结构。
