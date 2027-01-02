"""
Day 4：工具参数校验（原生 Python，不需要 API）

总体作用：为工艺时间查询工具添加入口检查。
输入：模拟模型给出的工具名称，以及参数字典。
输出：统一的成功/失败字典，并记录工具实际执行次数。

执行流程（建议先从文件底部的测试读起）：
    模拟模型的调用请求
           ↓
    execute_tool：检查工具名称 → validate_lookup_args：校验参数
           ↓ 通过                         ↓ 不通过
    lookup_time：查询工艺时间       返回 invalid_arguments（不执行工具）
           ↓
    成功结果，或捕获工具内部异常并返回 tool_error

示例：收到 {"tool": "lookup_time", "args": {"step": "assembly"}} 时，
执行器会先检查参数，再把字典解包成 lookup_time(step="assembly")，
返回 {"ok": True, "value": 12}，实际调用次数为 1。
"""

# 工艺时间表：每件产品在不同工序的耗时（分钟）。
TIMES = {"assembly": 12, "inspection": 5}
# 业务允许的工序：独立定义，不能让工具配置缺失改变输入是否合法。
ALLOWED_STEPS = ["assembly", "inspection"]

# 这是提供给模型的工具描述示意，使用 JSON Schema 的对象描述方式。
# 它告诉模型应传什么，但不会自动运行下面的 Python 校验函数。
SCHEMA = {
    "name": "lookup_time",
    "description": "查询每件产品的工序耗时（分钟）",
    "parameters": {
        "type": "object",
        "properties": {
            "step": {"type": "string", "enum": ALLOWED_STEPS}
        },
        "required": ["step"],
        "additionalProperties": False,
    },
}

# 记录真正进入工具函数的次数，而不是重试次数或收到的请求次数。
CALL_LOG = []


def lookup_time(step):
    """输入：工序名称字符串。输出：每件产品的耗时（分钟）。"""
    CALL_LOG.append(step)
    # 如果内部数据表缺失该工序，此处仍可能抛出 KeyError。
    # 即使输入参数完全合法，工具自身也可能发生故障。
    return TIMES[step]


# 工具名到可执行 Python 函数的映射。它与上面的 SCHEMA 职责不同。
TOOLS = {"lookup_time": lookup_time}


def validate_lookup_args(args):
    """输入：模型传来的参数；输出：None 表示通过，否则返回错误信息字符串。"""
    # 先验证参数本身是字典，否则不能安全地进行键检查。
    if not isinstance(args, dict):
        return "args must be a dictionary"

    # 必填字段缺失时提前返回，避免读取 args["step"] 时抛出 KeyError。
    if "step" not in args:
        return "missing required argument: step"

    # 本工具只接收 step 一个参数，多传参数同样会被拒绝。
    if len(args) != 1:
        return "unexpected argument"

    step = args["step"]

    # TODO：补全参数值的校验。
    # 1. step 必须属于字符串类型，否则返回具体错误信息。
    # 2. step 必须是 ALLOWED_STEPS 中允许的工序，否则返回具体错误信息。
    # 3. 上述检查均通过时返回 None（表示没有错误）。
    # 用你的代码替换下面这一行，而不是在 raise 后追加代码。
    if not isinstance(step,str):
        return "step must be a str"
    if step not in ALLOWED_STEPS:
        return "非法工序"
    return None


def execute_tool(name:str, args:dict) -> dict:
    """输入：工具名和参数；输出：包含 ok 的结构化结果字典。"""
    if name not in TOOLS:
        # 程序自定义错误码，不是 Python 异常。
        return {"ok": False, "error": "unknown_tool"}

    # 先校验参数，只有通过检查才允许执行工具。
    error_message = validate_lookup_args(args)
    if error_message is not None:
        return {
            "ok": False,
            "error": "invalid_arguments",
            "message": error_message,
        }

    try:
        # ** 将字典解包成关键字参数；例如 {"step": "assembly"}。
        result = TOOLS[name](**args)
        return {"ok": True, "value": result}
    except Exception as e:
        # 参数已经通过校验，因此不能把任意内部 KeyError 认定为参数错误。
        # 这里保留具体异常类型，供调试使用；错误类别为 tool_error。
        return {
            "ok": False,
            "error": "tool_error",
            "exception": type(e).__name__,
            "message": str(e),
        }


def test_case(label, request, expected_ok, expected_calls, expected_error=None):
    """用一个模拟模型请求测试执行器结果与真正进入工具的次数。"""
    CALL_LOG.clear()  # 每个测试独立计数
    result = execute_tool(request["tool"], request["args"])
    # assert 用于验证实际行为是否符合预期；不符合就抛出 AssertionError。
    assert result["ok"] == expected_ok, result
    assert len(CALL_LOG) == expected_calls, CALL_LOG
    if expected_ok:
        assert result["value"] == 12, result
    else:
        assert result["error"] == expected_error, result
    print(f"{label}: {result}, actual_calls={len(CALL_LOG)}")


if __name__ == "__main__":
    # 固定字典模拟模型输出；今天不需要真实模型，也没有 Agent 循环。
    test_case("合法参数", {"tool": "lookup_time", "args": {"step": "assembly"}},
              True, 1)
    test_case("不存在的工序", {"tool": "lookup_time", "args": {"step": "unknown"}},
              False, 0, "invalid_arguments")
    test_case("参数类型错误", {"tool": "lookup_time", "args": {"step": 123}},
              False, 0, "invalid_arguments")
    test_case("缺少必填参数", {"tool": "lookup_time", "args": {}},
              False, 0, "invalid_arguments")
    test_case("多余参数", {"tool": "lookup_time", "args": {"step": "assembly", "qty": 5}},
              False, 0, "invalid_arguments")
    test_case("未知工具", {"tool": "lookup_minutes", "args": {"step": "assembly"}},
              False, 0, "unknown_tool")

    # 最后一组：故意让工具自身的数据表出错（不是参数问题）。
    old_value = TIMES.pop("assembly")
    try:
        test_case("工具内部故障", {"tool": "lookup_time", "args": {"step": "assembly"}},
                  False, 1, "tool_error")
    finally:
        TIMES["assembly"] = old_value  # 测试结束后一定恢复模拟数据

    print("全部实验通过")
