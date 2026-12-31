"""Day 2: Agent 工具调用失败后的恢复。无需第三方包或 API。"""


def lookup_time(step):
    times = {"assembly": 12, "inspection": 5}
    return times[step]


def calculate_total(minutes, quantity):
    return minutes * quantity


TOOLS = {
    "lookup_time": lookup_time,
    "calculate_total": calculate_total,
}


def execute_tool(tool_name, args):
    # TODO 1：判断 tool_name 是否存在于 TOOLS。
    # 不存在时，返回 {"ok": False, "error": "unknown_tool"}。
    # 存在时，调用对应函数，返回 {"ok": True, "value": 实际结果}。
    if tool_name not in TOOLS:
        return {"ok": False, "error": "unknown_tool"}
    else:
        return {"ok": True,"value":TOOLS[tool_name](**args)}


def mock_model(trace, recover):
    # 首次故意调用一个不存在的工具。
    if not trace:
        return {"tool": "lookup_minutes", "args": {"step": "assembly"}}

    last = trace[-1]
    result = last["result"]

    if not result["ok"]:
        # 对照实验：修正错误，或者继续犯同一个错误。
        name = "lookup_time" if recover else last["tool"]
        return {"tool": name, "args": {"step": "assembly"}}

    if last["tool"] == "lookup_time":
        return {
            "tool": "calculate_total",
            "args": {"minutes": result["value"], "quantity": 5},
        }

    return {"final": result["value"]}


def run_agent(recover, max_steps=4):
    trace = []

    for _ in range(max_steps):
        decision = mock_model(trace, recover)

        if "final" in decision:
            return decision["final"], trace

        name = decision["tool"]
        result = execute_tool(name, decision["args"])

        # TODO 2：把 {"tool": 工具名, "result": 执行结果} 追加到 trace。
        # 无论成功还是失败，都需要写入，不能在失败时直接退出循环。
        trace.append({"tool":name,"result":result})

    return "step_limit", trace


if __name__ == "__main__":
    answer, trace = run_agent(recover=True)
    assert answer == 60
    assert [record["tool"] for record in trace] == [
        "lookup_minutes", "lookup_time", "calculate_total"
    ]
    print("恢复成功：", answer, "分钟")
    print("调用记录：", trace)

    answer, trace = run_agent(recover=False)
    assert answer == "step_limit" and len(trace) == 4
    print("持续失败：", answer)
    print("调用记录：", trace)
