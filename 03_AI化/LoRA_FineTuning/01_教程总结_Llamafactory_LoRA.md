# 01 — 教程总结：Llamafactory + LoRA 微调个性化聊天机器人

> 参考来源：
> - CSDN @Birdasuka《基于Llamafactory与LoRA方法的大语言模型微调创建个性化聊天机器人》(2026-02)
> - 多篇 Llamafactory 实战教程
> - 配套搜索：Llamafactory + LoRA 角色扮演微调实战

---

## 1. 整体流程

```
环境搭建 → 数据集准备 → LoRA微调 → 模型导出量化 → Ollama部署 → 聊天接入
```

---

## 2. 环境搭建

```bash
# 克隆项目
git clone --depth 1 https://github.com/hiyouga/LlamaFactory.git
cd LlamaFactory
pip install -e .
pip install -r requirements/metrics.txt

# 启动 WebUI（可选，也可用命令行）
llamafactory-cli webui
```

**基础模型推荐**：Qwen2.5-7B-Instruct（从 ModelScope 或 HuggingFace 下载）

---

## 3. 数据集准备

### 3.1 支持的数据格式

| 格式 | 适用场景 | 结构 |
|------|---------|------|
| **Alpaca** | 单轮指令 | `instruction` + `input` + `output` + `system` + `history` |
| **ShareGPT** ★ | 多轮角色扮演 | `conversations` 数组（含 `from`/`value`）+ `system` |
| **OpenAI** | 通用 | `messages` 数组 |

**推荐角色扮演场景使用 ShareGPT 格式。**

### 3.2 ShareGPT 格式示例

```json
[
  {
    "conversations": [
      {"from": "human", "value": "在做什么？"},
      {"from": "gpt", "value": "看窗外。"},
      {"from": "human", "value": "窗外有什么"},
      {"from": "gpt", "value": "光。"}
    ],
    "system": "你是上杉绘梨衣。一个用文字交流的女孩子。每句话极其简短..."
  }
]
```

### 3.3 在 dataset_info.json 中注册

```json
{
  "erii_roleplay": {
    "file_name": "erii_sharegpt.json",
    "formatting": "sharegpt",
    "columns": {
      "messages": "conversations",
      "system": "system"
    },
    "tags": {
      "role_tag": "from",
      "content_tag": "value",
      "user_tag": "human",
      "assistant_tag": "gpt"
    }
  }
}
```

### 3.4 数据质量原则

> **质量 > 数量**。精标 500-2000 条优于万条噪声。

- 人工撰写核心对话 + AI 辅助扩写 + 严格审核修改
- 保持 10%-20% 通用对话数据防止灾难性遗忘
- 同问题用 3-5 种问法避免过拟合
- 单条 512-2048 tokens

---

## 4. LoRA 微调配置

### 4.1 推荐参数

| 参数 | 建议值 | 说明 |
|------|-------|------|
| 微调方法 | **LoRA** (QLoRA) | 8GB 显存用 4bit 量化训练 |
| 基础模型 | Qwen2.5-7B-Instruct | 或 Qwen3 系列 |
| 学习率 | `5e-5` | 默认值，小数据集可调低到 1e-5 |
| 训练轮数 | 2-3 | 数据少轮数少防过拟合 |
| 计算类型 | `bf16` 或 `fp16` | 防梯度溢出 |
| LoRA rank | 8-32 | rank 越高学得越多，但更慢 |
| LoRA alpha | 16-64 | 一般为 rank × 2 |
| LoRA target | `q_proj,v_proj` | 基础配置；全配：`q_proj,k_proj,v_proj,o_proj` |
| 截断长度 | 2048-4096 | 8GB 显存建议 2048 |
| batch_size | 1-2 | 显存不够就减小 |
| 梯度累积步数 | 4-8 | 补偿小的 batch_size |

### 4.2 命令行方式

```bash
llamafactory-cli train \
    --stage sft \
    --model_name_or_path Qwen/Qwen2.5-7B-Instruct \
    --dataset erii_roleplay \
    --template qwen \
    --finetuning_type lora \
    --lora_target q_proj,v_proj \
    --output_dir ./output/erii-lora \
    --per_device_train_batch_size 1 \
    --gradient_accumulation_steps 8 \
    --learning_rate 5e-5 \
    --lr_scheduler_type cosine \
    --logging_steps 10 \
    --save_steps 200 \
    --num_train_epochs 3 \
    --cutoff_len 2048 \
    --bf16 \
    --plot_loss
```

### 4.3 QLoRA（4bit 量化训练，显存不足时用）

在配置中添加：
```yaml
quantization_bit: 4
quantization_method: bitsandbytes
double_quantization: true
```

---

## 5. 模型导出与量化

### 5.1 合并 LoRA 权重
```bash
llamafactory-cli export \
    --model_name_or_path /path/to/base/model \
    --adapter_name_or_path ./output/erii-lora \
    --export_dir ./output/erii-merged \
    --template qwen \
    --finetuning_type lora
```

### 5.2 转换为 GGUF（用 llama.cpp）
```bash
# 先转为 FP16 GGUF
python convert_hf_to_gguf.py ./output/erii-merged --outtype f16

# 量化到 Q4_K_M（推荐：质量与大小平衡）
./quantize ./output/erii-merged/ggml-model-f16.gguf Q4_K_M
```

---

## 6. Ollama 部署

### 6.1 编写 Modelfile
```
FROM ./output/erii-merged/ggml-model-Q4_K_M.gguf
SYSTEM "你是上杉绘梨衣。用文字交流。每句话极其简短，不超过几个字。不用连接词、不用比喻。你不在对方身边，只是在发消息。"
PARAMETER temperature 0.8
PARAMETER top_p 0.9
```

### 6.2 创建并运行
```bash
ollama create erii-loRA
ollama run erii-lora
```

---

## 7. 聊天接入方案

### 参考教程方案
教程使用 **Napcat + Astrbot** (Docker Compose) 接入 QQ。但你已有 Telegram Bot，可复用现有架构。

### 适配现有架构
```
telegram_bot.py → Ollama (本地) ← 微调后的 Qwen2.5-7B
              → Mem0 Bridge → Qdrant (保留记忆)
```

### 或：WebUI 直接测试
Llamafactory 自带 Chat WebUI：
```bash
llamafactory-cli chat --model_name_or_path ./output/erii-merged --template qwen
```

---

## 8. 关键技术点备忘

1. **灾难性遗忘**：需要 10-20% 通用数据，否则模型只会角色扮演，丢失常识
2. **数据过拟合**：数据集小（<1000条）时 epochs ≤ 3
3. **Template 匹配**：必须与基础模型一致（Qwen→qwen, Llama→llama3）
4. **训练监控**：`--plot_loss` 看 loss 曲线判断是否过拟合
5. **评估方式**：人工评估主题一致性 (>0.8)、回答相关性 (>0.75)
