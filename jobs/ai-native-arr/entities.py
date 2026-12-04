# Maps each ENTITY in the ARR claims ledger to a company, scope and AI-native flag.
# scope: company_total (counts toward the company ARR estimate) | product | segment | mix | market
# Unknown entities default to not AI-native and are listed in the run report so they can be added here.

ENTITIES = {
    # entity: (company_key, company_name, scope, is_ai_native, category)
    "Anthropic": ("anthropic", "Anthropic", "company_total", True, "Frontier lab"),
    "Claude Code": ("anthropic", "Anthropic", "product", True, "Frontier lab"),
    "OpenAI": ("openai", "OpenAI", "company_total", True, "Frontier lab"),
    "OpenAI - ads (sub-product)": ("openai", "OpenAI", "product", True, "Frontier lab"),
    "OpenAI revenue mix": ("openai", "OpenAI", "mix", True, "Frontier lab"),
    "xAI": ("xai", "xAI", "company_total", True, "Frontier lab"),
    "Mistral": ("mistral", "Mistral AI", "company_total", True, "Frontier lab"),
    "Cohere": ("cohere", "Cohere", "company_total", True, "Frontier lab"),
    "Thinking Machines": ("thinking_machines", "Thinking Machines Lab", "company_total", True, "Frontier lab"),
    "Sakana AI": ("sakana", "Sakana AI", "company_total", True, "Frontier lab"),
    "DeepSeek": ("deepseek", "DeepSeek", "company_total", True, "China lab"),
    "MiniMax": ("minimax", "MiniMax", "company_total", True, "China lab"),
    "Moonshot (Kimi)": ("moonshot", "Moonshot AI (Kimi)", "company_total", True, "China lab"),
    "StepFun": ("stepfun", "StepFun", "company_total", True, "China lab"),
    "Zhipu (Z.ai)": ("zhipu", "Zhipu AI (Z.ai)", "company_total", True, "China lab"),
    "Cursor": ("cursor", "Cursor (Anysphere)", "company_total", True, "App"),
    "Perplexity": ("perplexity", "Perplexity", "company_total", True, "App"),
    "Baseten": ("baseten", "Baseten", "company_total", True, "Inference / infra"),
    "Cerebras": ("cerebras", "Cerebras", "company_total", True, "Inference / infra"),
    "Fireworks AI": ("fireworks", "Fireworks AI", "company_total", True, "Inference / infra"),
    "Together AI": ("together", "Together AI", "company_total", True, "Inference / infra"),
    "OpenRouter": ("openrouter", "OpenRouter", "company_total", True, "Inference / infra"),
    "Hugging Face": ("hugging_face", "Hugging Face", "company_total", True, "Inference / infra"),
    "Nebius (AI cloud, incl Token Factory)": ("nebius", "Nebius", "company_total", True, "Neocloud"),
    # Not AI-native: AI segments of incumbents, and market sizing
    "Amazon": ("amazon", "Amazon", "segment", False, "Big Tech segment"),
    "Google": ("google", "Google", "segment", False, "Big Tech segment"),
    "Microsoft": ("microsoft", "Microsoft", "segment", False, "Big Tech segment"),
    "Meta": ("meta", "Meta", "segment", False, "Big Tech segment"),
    "Alibaba (Qwen/Bailian MaaS)": ("alibaba", "Alibaba", "segment", False, "China Big Tech segment"),
    "Alibaba Cloud (AI-related products)": ("alibaba", "Alibaba", "segment", False, "China Big Tech segment"),
    "Baidu (AI Cloud Infra)": ("baidu", "Baidu", "segment", False, "China Big Tech segment"),
    "ByteDance (Seedance 2.0)": ("bytedance", "ByteDance", "segment", False, "China Big Tech segment"),
    "ByteDance (Volcano Engine MaaS/Doubao)": ("bytedance", "ByteDance", "segment", False, "China Big Tech segment"),
    "ByteDance (Volcano Engine)": ("bytedance", "ByteDance", "segment", False, "China Big Tech segment"),
    "SenseTime (SenseNova)": ("sensetime", "SenseTime", "segment", False, "China Big Tech segment"),
    "iFlytek (Spark)": ("iflytek", "iFlytek", "segment", False, "China Big Tech segment"),
}


def classify(entity):
    if entity in ENTITIES:
        return ENTITIES[entity]
    low = entity.lower()
    if low.startswith("market:") or low.startswith("segment:"):
        return ("market", "Market sizing", "market", False, "Market sizing")
    return (low.replace(" ", "_")[:40], entity, "company_total", False, "Unmapped")
