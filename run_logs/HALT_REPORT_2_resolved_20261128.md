# HALT_REPORT —— 硬停止（第 2 次）

- 时间（UTC）：2026-11-27T21:01Z
- 停在：**阶段 2（开跑前检查）**。阶段 1 已全部完成。
- 依据：MASTER 第 5 节第 1 条（开跑前检查不通过）和第 4 条（密钥失效，HTTP 401）
- 评分 API 调用：**0 次**。只调用了两个不计费的检查接口：DeepSeek `/user/balance`、百炼 `/compatible-mode/v1/models`。

## 检查结果

| 检查项 | 结果 |
|---|---|
| `LLM_API_KEY` 存在 | 是，但 **DeepSeek 余额接口返回 HTTP 401** |
| `DASHSCOPE_API_KEY` 存在 | 是，但 **百炼 models 接口返回 HTTP 401** |
| HuggingFace 登录 | 通过 |
| 磁盘 ≥ 10 GB | 通过（639.7 GB） |
| 接电源 | 是（AC Power） |

## 很可能的原因（只检查了字符类别，没有打印密钥）

- `LLM_API_KEY`：长度 163，里面有空格、引号、`?`、`:`，出现 3 次 `sk-`。看起来是把一整段文字（不只是密钥）粘进了 `~/.zshrc` 的 `export LLM_API_KEY=` 这一行。正常的 DeepSeek 密钥是 `sk-` 加 32 位字母数字，没有空格。
- `DASHSCOPE_API_KEY`：长度 230，含 6 个 `.`，出现 2 次 `sk-`。可能是两个密钥连在一起，或粘进了别的内容。正常的百炼密钥是 `sk-` 加一串字母数字。

## 恢复方法

1. 打开 `~/.zshrc`，把这两行改成只含密钥本身（等号两边没有空格，不加引号也不加注释）：
   ```
   export LLM_API_KEY=sk-xxxxxxxx
   export DASHSCOPE_API_KEY=sk-xxxxxxxx
   export SECOND_MODEL_API_KEY=sk-xxxxxxxx   # 与 DASHSCOPE 相同
   ```
   百炼密钥要用**北京地域**的（控制台 → API-KEY）。
2. 自己先验证一下（只显示状态码）：
   ```
   source ~/.zshrc
   curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $LLM_API_KEY" https://api.deepseek.com/user/balance
   curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer $DASHSCOPE_API_KEY" https://dashscope.aliyuncs.com/compatible-mode/v1/models
   ```
   两个都应该是 200。
3. 重新执行 MASTER_RUN_PROMPT，从阶段 2 继续（precheck → verify → pilot → …）。
