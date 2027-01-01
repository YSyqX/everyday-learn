"""Day 3: 故障分类与有限重试，纯 Python。"""

# 模拟只读查询，不访问真实系统。每个实验前重置故障状态。
SIM = {"timeouts": 0, "denied": False}


def lookup_time(step):
    if SIM["denied"]:
        raise PermissionError("access denied")
    times = {"assembly": 12, "inspection": 5}
    value = times[step]
    if SIM["timeouts"] > 0:
        SIM["timeouts"] -= 1
        raise TimeoutError("temporary timeout")
    return value


TOOLS = {"lookup_time": lookup_time}


def execute_tool(name, args):
    if name not in TOOLS:
        return {"ok": False, "error": "unknown_tool"}
    try:
        return {"ok": True, "value": TOOLS[name](**args)}
    except Exception as e:
        return {"ok": False, "error": type(e).__name__, "message": str(e)}


def classify_error(result):
    # TODO 1: 对失败结果返回三种策略之一：
    # TimeoutError -> "retry"
    # KeyError / unknown_tool -> "repair"
    # 其他错误 -> "stop"
    # 用 if/elif/else 即可。
    if result["error"] == "TimeoutError":
        return "retry"
    elif result["error"] in ["KeyError","unknown_tool"]:
        return "repair"
    else:
        return "stop"



def execute_with_retry(name, args, max_retries=2):
    """首次调用 + 最多 max_retries 次额外重试。"""
    trace = []
    for attempt in range(max_retries + 1):
        result = execute_tool(name, args)
        trace.append({"tool": name, "args": dict(args), "result": result})
        # TODO 2: 成功就 return result, trace；
        # 失败且策略不是 retry，也立即 return result, trace。
        # 其余情况让循环自然进入下一次，直到次数用完。
        if result["ok"]:
            return result, trace
        elif  classify_error(result) != "retry":
            return result, trace
    return result, trace


def run_agent(step, max_steps=3):
    """模拟模型先判断错误，再决定是否修正参数。"""
    trace = []
    args = {"step": step}
    for _ in range(max_steps):
        result, calls = execute_with_retry("lookup_time", args)
        trace.extend(calls)
        if result["ok"]:
            return result, trace
        # 这里是固定的模拟决策，并非真实 LLM 推理。
        if classify_error(result) == "repair" and args["step"] != "assembly":
            args = {"step": "assembly"}
            continue
        return result, trace
    return {"ok": False, "error": "step_limit"}, trace


def test_case(label, step, timeouts, denied, expected_ok, expected_count):
    SIM.update(timeouts=timeouts, denied=denied)
    result, trace = run_agent(step)
    assert result["ok"] == expected_ok, result
    assert len(trace) == expected_count, trace
    if expected_ok:
        assert result["value"] == 12, result
    print(f"{label}: result={result}, calls={len(trace)}")
    for record in trace:
        print("  ", record)


if __name__ == "__main__":
    test_case("参数纠错", "unknown", 0, False, True, 2)
    test_case("临时故障", "assembly", 2, False, True, 3)
    test_case("权限错误", "assembly", 0, True, False, 1)
    test_case("耗尽重试", "assembly", 3, False, False, 3)
    print("全部实验通过")
