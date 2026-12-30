import json


def lookup_time(step):
    return {"assembly": 12, "inspection": 5}[step]


def calculate_total(minutes, quantity):
    return minutes * quantity


TOOLS = {
    "lookup_time": lookup_time,
    "calculate_total": calculate_total,
}

SCHEMAS = [
    {"name": "lookup_time", "description": "Look up minutes per unit", "parameters": {"step": "string"}},
    {"name": "calculate_total", "description": "Calculate total minutes", "parameters": {"minutes": "number", "quantity": "integer"}},
]


def mock_model(messages, schemas):
    # 用固定决策代替真实 LLM，仅用于测试循环
    last = messages[-1]
    if last["role"] == "user":
        return {"tool": "lookup_time", "args": {"step": "assembly"}}
    if last["name"] == "lookup_time":
        return {"tool": "calculate_total", "args": {
            "minutes": last["content"], "quantity": 5}}
    return {"final": f"总耗时：{last['content']} 分钟"}


def run_agent(task):
    messages = [{"role": "user", "content": task}]
    for _ in range(5):
        decision = mock_model(messages, SCHEMAS)
        print(json.dumps(decision, ensure_ascii=False))
        # TODO 1: 如果包含 final，返回最终回答
        # TODO 2: 根据 tool 名称执行函数，传入 args
        # TODO 3: 将结果追加到 messages
        # 格式如：role=tool, name=工具名, content=结果
        ...
        if "final" in decision:
            return decision["final"]
        else:
            tool_name = decision["tool"]
            args = decision["args"]
            try:
                result = TOOLS[decision["tool"]](**args)
            except Exception as e:
                result = {
                    "error": type(e).__name__,
                    "message": str(e)
                }
            messages.append({"role": "tool", "name": tool_name, "content": result})
    return "达到最大步数"


print(run_agent("查询装配5件产品的耗时"))